"""Ratgeber-Artikel und Textseiten. Zahlen werden aus den PVGIS-Daten und der Stundensimulation berechnet,
damit sie zu den Stadtseiten und zum Rechner passen. Rechtliche Angaben: Stand Oktober 2026, geprüft gegen
gesetze-im-internet.de, Bundesnetzagentur und Verbraucherzentrale."""

DATENSCHUTZ = """<h1>Datenschutzerklärung</h1>
<h2>Verantwortlicher</h2>
<p>Verantwortlich für diese Website ist die im <a href="../impressum/">Impressum</a> genannte Person.</p>
<h2>Hosting</h2>
<p>Diese Website ist eine statische Seite und wird über GitHub Pages (GitHub Inc., 88 Colin P. Kelly Jr. Street, San Francisco, USA) ausgeliefert. Beim Aufruf verarbeitet GitHub technisch notwendige Daten wie IP-Adresse, Zeitpunkt und abgerufene Seite, um die Seite auszuliefern und vor Missbrauch zu schützen. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren und stabilen Bereitstellung (Art. 6 Abs. 1 lit. f DSGVO). GitHub ist unter dem EU-US Data Privacy Framework zertifiziert. Details: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<h2>Keine Cookies, kein Tracking</h2>
<p>Wir setzen keine Cookies, kein Tracking und keine Analyse-Tools ein. Rechner und Antrags-Generator laufen vollständig in deinem Browser; deine Eingaben werden nicht übertragen. Die Standort-Funktion fragt deinen Browser nach der Position, um die nächste Stadt zu finden. Die Position verlässt dabei dein Gerät nicht.</p>
<h2>Partnerlinks</h2>
<p>Links zu Amazon sind als Anzeige gekennzeichnet. Erst wenn du einen solchen Link anklickst, verarbeitet Amazon Daten nach seinen eigenen Datenschutzbestimmungen.</p>
<h2>Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Widerspruch (Art. 15–21 DSGVO) sowie auf Beschwerde bei einer Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO).</p>"""

NAMES = {"S": "Süd", "SO": "Südost", "SW": "Südwest", "O": "Ost", "W": "West"}


def articles(x):
    fmt, euro, url, slug, C, KWP, model, bars, more = (x[k] for k in ("fmt", "euro", "url", "slug", "C", "KWP", "model", "bars", "more"))
    n, nm, cy = x["nat_y"], x["nat_m"], x["cities"]
    V, P = C.VERBRAUCH_KWH, C.STROMPREIS_CT

    def rel(k):
        return n[k] / n["S35"] * 100

    def run(key, wp, batt=0, annual=V):
        if key.startswith("OW"):
            return ow_run(key[2:], wp, batt, annual)
        return model.run(nm[key], key, wp, annual, batt)

    def ow_run(angle, wp, batt, annual):
        mo, mw = nm["O" + angle], nm["W" + angle]
        fo, fw = model.hourly("O" + angle), model.hourly("W" + angle)
        mix_m = [(a + b) / 2 for a, b in zip(mo, mw)]
        mix, h = [], 0
        for mi, days in enumerate((31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)):
            for _ in range(days * 24):
                mix.append((mo[mi] * fo[h] + mw[mi] * fw[h]) / 2 / mix_m[mi] if mix_m[mi] else 0)
                h += 1
        model.frac["OW" + angle] = mix
        return model.run(mix_m, "OW" + angle, wp, annual, batt)

    rows = "".join(
        f"<tr><th scope=row>{NAMES[a]}</th>" + "".join(f"<td class=num>{fmt(n[a + str(g)] * KWP)} kWh <small>({fmt(rel(a + str(g)))} %)</small></td>" for g in (35, 60, 90)) + "</tr>"
        for a in NAMES)

    sr = x["state_rank"]
    state_rows = "".join(
        f'<tr><td class=num>{i + 1}.</td><td><a href="{url("bundesland/" + slug(s) + "/")}">{s}</a></td><td class=num>{fmt(x["state_avg"][s] * KWP)} kWh</td></tr>'
        for i, s in enumerate(sr))
    best, worst = x["by_yield"][0], x["by_yield"][-1]

    # Simulationen für die Artikel
    s90 = run("S90", C.SET_WP)
    s90b = run("S90", C.SET_WP, 2)
    big = {wp: {k: run(k, wp) for k in ("S35", "S90", "OW35")} for wp in (900, 1200, 1600, 2000)}
    big_b = run("S35", 2000, 2)
    ow35, s35 = big[900]["OW35"], big[900]["S35"]
    win = [10, 11, 0, 1]
    w90, w35 = sum(nm["S90"][i] for i in win) * KWP, sum(nm["S35"][i] for i in win) * KWP
    month_rows = "".join(f"<tr><th scope=row>{m}</th><td class=num>{fmt(nm['S90'][i] * KWP)}</td><td class=num>{fmt(nm['S35'][i] * KWP)}</td><td class=num>{fmt(nm['S90'][i] / nm['S35'][i] * 100)} %</td></tr>"
                         for i, m in enumerate(["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]))
    dez_rank = sorted(cy, key=lambda c: -cy[c]["m"]["S90"][11])

    # Verschattung: pauschaler Ertragsverlust über das ganze Jahr
    shade = {f: model.run([v * (1 - f) for v in nm["S35"]], "S35", C.SET_WP, V) for f in (0, 0.1, 0.2, 0.3, 0.5)}
    shade_rows = "".join(
        f"<tr><th scope=row>{'unverschattet' if f == 0 else fmt(f * 100) + ' % weniger Ertrag'}</th><td class=num>{fmt(r['pv'])} kWh</td><td class=num>{euro(r['eur'])}</td><td class=num>{fmt(C.SET_PREIS_EUR / r['eur'], 1)} Jahre</td></tr>"
        for f, r in shade.items())

    mount_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{g}°</td><td class=num>{fmt(n['S' + str(g)] * KWP)} kWh</td><td class=num>{fmt(rel('S' + str(g)))} %</td><td class=num>{euro(run('S' + str(g), C.SET_WP)['eur'])}</td></tr>"
        for lbl, g in (("Geländer senkrecht", 90), ("Geländer, oben angekippt", 60), ("Aufgeständert / Flachdach", 35)))

    # Lohnt-sich-Artikel: Amortisation nach Verbrauch, Ausrichtung, Strompreis, Standort
    def amort(r, price=C.SET_PREIS_EUR):
        return price / r["eur"]

    ls_orient = (("Süd, aufgeständert 35°", "S35"), ("Süd, senkrecht am Geländer", "S90"), ("Ost-West, 35°", "OW35"))
    ls_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(
            f"<td class=num>{euro(r['eur'])} <small>({fmt(amort(r), 1)} J.)</small></td>"
            for r in (run(k, C.SET_WP, 0, v) for v in (1500, 2500, 4000))) + "</tr>"
        for lbl, k in ls_orient)
    ls_price = [(p_, model.run(nm["S35"], "S35", C.SET_WP, V, 0, p_)) for p_ in (25, 30, 35, 40, 45)]
    ls_price_rows = "".join(
        f"<tr><th scope=row>{p_} ct/kWh</th><td class=num>{euro(r['eur'])}</td><td class=num>{fmt(amort(r), 1)} Jahre</td></tr>" for p_, r in ls_price)
    ls_best = model.run(cy[best]["m"]["S35"], "S35", C.SET_WP, V)
    ls_worst = model.run(cy[worst]["m"]["S35"], "S35", C.SET_WP, V)
    ls_base = run("S35", C.SET_WP)
    ls_bad = run("S90", C.SET_WP, 0, 1500)
    ls_20 = ls_base["eur"] * 20 - C.SET_PREIS_EUR
    ls_share = ls_base["used"] / ls_base["pv"] * 100

    # Ohne Südbalkon: jede Himmelsrichtung, senkrecht und aufgeständert
    nos = (("Süd", "S"), ("Südost", "SO"), ("Südwest", "SW"), ("Ost", "O"), ("West", "W"))
    os_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(
            f"<td class=num>{euro(run(k + str(g), C.SET_WP)['eur'])} <small>({fmt(amort(run(k + str(g), C.SET_WP)), 1)} J.)</small></td>" for g in (35, 90)) + "</tr>"
        for lbl, k in nos)
    os_w90, os_o90, os_s90 = run("W90", C.SET_WP), run("O90", C.SET_WP), run("S90", C.SET_WP)
    os_ow90 = run("OW90", C.SET_WP)
    os_sw35 = run("SW35", C.SET_WP)
    os_w15 = run("W15", C.SET_WP)
    os_big_w = run("W35", 1600)
    os_big_s = run("S35", 1600)

    # Wie viel Strom erzeugt ein Balkonkraftwerk: Tag/Monat/Jahr, nach Leistung
    MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    DAYS_ = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    st_rows = "".join(
        f"<tr><th scope=row>{MON[i]}</th><td class=num>{fmt(nm['S35'][i] * KWP)}</td><td class=num>{fmt(nm['S35'][i] * KWP / DAYS_[i], 1)}</td>"
        f"<td class=num>{fmt(nm['S90'][i] * KWP)}</td><td class=num>{fmt(nm['S90'][i] * KWP / DAYS_[i], 1)}</td></tr>"
        for i in range(12))
    st_wp = {wp: {k: run(k, wp) for k in ("S35", "S90")} for wp in (600, 900, 1200, 2000)}
    st_wp_rows = "".join(
        f"<tr><th scope=row>{wp} Wp</th><td class=num>{fmt(n['S35'] * wp / 1000)} kWh</td><td class=num>{fmt(st_wp[wp]['S35']['pv'])} kWh</td>"
        f"<td class=num>{fmt(n['S90'] * wp / 1000)} kWh</td><td class=num>{fmt(st_wp[wp]['S90']['pv'])} kWh</td></tr>"
        for wp in (600, 900, 1200, 2000))
    st_sum = sum(nm["S35"][i] * KWP for i in (4, 5, 6, 7))
    st_day_jun = nm["S35"][5] * KWP / 30
    st_day_dec = nm["S35"][11] * KWP / 31
    st_day_dec90 = nm["S90"][11] * KWP / 31
    st_fridge = 300  # kWh/Jahr, grober Richtwert
    st_s35 = run("S35", C.SET_WP)

    # Eigenverbrauch erhöhen: Teil des Abendverbrauchs (18-22 Uhr) in die Mittagsstunden (11-14 Uhr) verlegen
    def run_shift(kwh, key="S35", wp=C.SET_WP, annual=V):
        orig = model.load
        eve = [h for h in range(8760) if 18 <= h % 24 <= 22]
        mid = [h for h in range(8760) if 11 <= h % 24 <= 14]
        move = kwh / annual * 1e6
        sub = move / sum(orig[h] for h in eve)
        new = list(orig)
        for h in eve:
            new[h] = orig[h] * (1 - sub)
        for h in mid:
            new[h] = orig[h] + move / len(mid)
        model.load = new
        try:
            return run(key, wp, 0, annual)
        finally:
            model.load = orig

    ev_shifts = (0, 200, 400, 700)
    ev_runs = {k: run_shift(k) for k in ev_shifts}
    ev_rows = "".join(
        f"<tr><th scope=row>{'Ohne Verschiebung' if k == 0 else fmt(k) + ' kWh verlegt'}</th><td class=num>{fmt(r['used'])} kWh</td>"
        f"<td class=num>{fmt(r['used'] / r['pv'] * 100)} %</td><td class=num>{euro(r['eur'])}</td><td class=num>{('+' + euro(r['eur'] - ev_runs[0]['eur'])) if k else '–'}</td></tr>"
        for k, r in ev_runs.items())
    ev_cons = {v: run("S35", C.SET_WP, 0, v) for v in (1500, 2500, 4000)}
    ev_cons_rows = "".join(
        f"<tr><th scope=row>{fmt(v)} kWh</th><td class=num>{fmt(r['used'] / r['pv'] * 100)} %</td><td class=num>{fmt(r['used'])} kWh</td></tr>" for v, r in ev_cons.items())
    ev_sp = run("S35", C.SET_WP, 2)
    ev_sp_extra = ev_sp["eur"] - ev_runs[0]["eur"]

    speicher_extra = s90b["eur"] - s90["eur"]
    big_extra = big_b["eur"] - big[2000]["S35"]["eur"]

    # Leistungsvergleich: Modul-Wp bei 800-VA-Wechselrichter, Süd 35° und senkrecht
    pw_wps = (400, 600, 800, 900, 1200, 1600)
    pw_cons = (1500, 2500, 4000)
    pw = {(k, wp, v): run(k, wp, 0, v) for k in ("S35", "S90") for wp in pw_wps for v in pw_cons}
    pw_rows = "".join(
        f"<tr><th scope=row>{wp} Wp</th>" + "".join(
            f"<td class=num>{fmt(pw[('S35', wp, v)]['used'])} kWh<br><small>{euro(pw[('S35', wp, v)]['eur'])}</small></td>" for v in pw_cons) + "</tr>"
        for wp in pw_wps)
    pw_rows90 = "".join(
        f"<tr><th scope=row>{wp} Wp</th>" + "".join(
            f"<td class=num>{fmt(pw[('S90', wp, v)]['used'])} kWh<br><small>{euro(pw[('S90', wp, v)]['eur'])}</small></td>" for v in pw_cons) + "</tr>"
        for wp in pw_wps)
    pw_clip = {wp: run("S35", wp, 0, V) for wp in pw_wps}
    pw_clip_rows = "".join(
        f"<tr><th scope=row>{wp} Wp</th><td class=num>{fmt(pw_clip[wp]['pv'])} kWh</td><td class=num>{fmt(pw_clip[wp]['clipped'])} kWh</td><td class=num>{fmt(pw_clip[wp]['used'] / pw_clip[wp]['pv'] * 100)} %</td></tr>"
        for wp in pw_wps)
    pw_gain = pw[("S35", 800, V)]["eur"] - pw[("S35", 600, V)]["eur"]
    pw_gain90 = pw[("S90", 800, V)]["eur"] - pw[("S90", 600, V)]["eur"]
    pw_gain_big = pw[("S35", 1600, V)]["eur"] - pw[("S35", 800, V)]["eur"]
    pw_gain_small = pw[("S35", 800, 1500)]["eur"] - pw[("S35", 600, 1500)]["eur"]

    # Haushaltsgrößen-Artikel
    hh_cons = (1000, 1500, 2500, 3500, 4500)
    hh = {(v, wp): run("S35", wp, 0, v) for v in hh_cons for wp in (600, C.SET_WP, 1200)}
    hh_rows = "".join(
        f"<tr><th scope=row>{fmt(v)} kWh</th><td class=num>{fmt(hh[(v, C.SET_WP)]['used'])} kWh</td>"
        f"<td class=num>{fmt(hh[(v, C.SET_WP)]['used'] / hh[(v, C.SET_WP)]['pv'] * 100)} %</td>"
        f"<td class=num>{fmt(hh[(v, C.SET_WP)]['used'] / v * 100)} %</td>"
        f"<td class=num>{euro(hh[(v, C.SET_WP)]['eur'])}</td><td class=num>{fmt(amort(hh[(v, C.SET_WP)]), 1)} Jahre</td></tr>"
        for v in hh_cons)
    hh_wp_rows = "".join(
        f"<tr><th scope=row>{fmt(v)} kWh</th>" + "".join(f"<td class=num>{euro(hh[(v, wp)]['eur'])}</td>" for wp in (600, C.SET_WP, 1200)) + "</tr>"
        for v in hh_cons)
    hh_small, hh_big = hh[(1000, C.SET_WP)], hh[(4500, C.SET_WP)]

    # Homeoffice: zusätzliche Tageslast (Rechner, Monitor, Licht) an Homeoffice-Tagen, 9-17 Uhr, auf das H25-Profil addiert
    import datetime as _dt

    def ho_run(days_per_week, extra_kw=0.15, wp=C.SET_WP, key="S35", base=V):
        load0 = model.load
        wd = [d for d in range(7)][:5]
        pick = {0: [], 3: [0, 2, 4], 5: [0, 1, 2, 3, 4]}[days_per_week]
        vals, d0 = [], _dt.date(2021, 1, 1)
        for i in range(365):
            dd = d0 + _dt.timedelta(days=i)
            for h in range(24):
                extra = extra_kw if (dd.weekday() in pick and 9 <= h < 17) else 0
                vals.append(base * load0[len(vals)] / 1e6 + extra)
        tot = sum(vals)
        try:
            model.load = [v / tot * 1e6 for v in vals]
            return model.run(nm[key], key, wp, tot, 0), tot
        finally:
            model.load = load0

    ho = {k: ho_run(k) for k in (0, 3, 5)}
    ho_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(ho[k][1])} kWh</td><td class=num>{fmt(ho[k][0]['used'])} kWh</td>"
        f"<td class=num>{fmt(ho[k][0]['used'] / ho[k][0]['pv'] * 100)} %</td><td class=num>{euro(ho[k][0]['eur'])}</td>"
        f"<td class=num>{fmt(C.SET_PREIS_EUR / ho[k][0]['eur'], 1)} Jahre</td></tr>"
        for k, lbl in ((0, "Ohne Homeoffice"), (3, "3 Tage pro Woche"), (5, "5 Tage pro Woche")))
    ho_wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(ho_run(k, wp=wp)[0]['eur'])}</td>" for wp in (600, C.SET_WP, 1200, 1600)) + "</tr>"
        for k, lbl in ((0, "Ohne Homeoffice"), (3, "3 Tage Homeoffice"), (5, "5 Tage Homeoffice")))
    ho_o90 = ho_run(5, key="S90")[0]
    ho_w35 = ho_run(5, key="W35")[0]
    ho_gain3, ho_gain5 = ho[3][0]["eur"] - ho[0][0]["eur"], ho[5][0]["eur"] - ho[0][0]["eur"]
    ho_extra5 = ho[5][1] - V

    # E-Auto und Wärmepumpe: zusätzliche Jahreslast mit eigenem Zeitprofil auf das H25-Profil addiert
    def extra_run(extra_fn, extra_kwh, key="S35", wp=C.SET_WP, base=V):
        load0 = model.load
        w, d0 = [], _dt.date(2021, 1, 1)
        for i in range(365):
            dd = d0 + _dt.timedelta(days=i)
            for h in range(24):
                w.append(extra_fn(dd, h))
        sw = sum(w) or 1
        vals = [base * load0[i] / 1e6 + extra_kwh * w[i] / sw for i in range(len(w))]
        tot = sum(vals)
        try:
            model.load = [v / tot * 1e6 for v in vals]
            return run(key, wp, 0, tot), tot
        finally:
            model.load = load0

    EV_KWH, WP_KWH = 2000, 3000
    ev_cases = (
        ("Laden nachts (22–6 Uhr)", lambda d, h: 1 if (h >= 22 or h < 6) else 0),
        ("Laden abends (18–23 Uhr)", lambda d, h: 1 if 18 <= h < 23 else 0),
        ("Laden am Wochenende tagsüber (10–16 Uhr)", lambda d, h: 1 if (d.weekday() >= 5 and 10 <= h < 16) else 0),
        ("Laden werktags mittags im Homeoffice (10–15 Uhr)", lambda d, h: 1 if (d.weekday() < 5 and 10 <= h < 15) else 0),
    )
    ev0 = run("S35", C.SET_WP)
    ev_res = [(lbl, extra_run(fn, EV_KWH)) for lbl, fn in ev_cases]
    ev_rows2 = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(r['used'])} kWh</td><td class=num>{fmt(r['used'] / r['pv'] * 100)} %</td>"
        f"<td class=num>{euro(r['eur'])}</td><td class=num>{fmt(C.SET_PREIS_EUR / r['eur'], 1)} Jahre</td></tr>"
        for lbl, (r, tot) in ev_res)
    ev_night, ev_best = ev_res[0][1][0], ev_res[3][1][0]
    ev_tot = ev_res[0][1][1]
    # Wärmepumpe: grob nach Heizgradtagen verteilte Monatsanteile (Annahme), Warmwasser im Sommer eingeschlossen
    WPW = (17, 14, 12, 7, 3, 1.5, 1.5, 1.5, 3, 8, 14, 18)
    wpm = lambda d, h: WPW[d.month - 1] / [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][d.month - 1]
    wp_res = {k: extra_run(wpm, WP_KWH, key=k) for k in ("S35", "S90", "OW35")}
    wp_base = run("S35", C.SET_WP, 0, V + WP_KWH)
    wp_tot = wp_res["S35"][1]
    wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(r['used'])} kWh</td><td class=num>{fmt(r['used'] / r['pv'] * 100)} %</td>"
        f"<td class=num>{euro(r['eur'])}</td><td class=num>{fmt(C.SET_PREIS_EUR / r['eur'], 1)} Jahre</td></tr>"
        for lbl, (r, tot) in (("Süd, 35°", wp_res["S35"]), ("Süd, senkrecht 90°", wp_res["S90"]), ("Ost-West, 35°", wp_res["OW35"])))
    wp_share_winter = sum(WPW[i] for i in (10, 11, 0, 1)) / sum(WPW) * 100

    # Lebensrhythmus: gleicher Jahresverbrauch, aber unterschiedliche Tageszeit (Annahmen siehe Artikel)
    RT_KWH = 2800

    def rhythm_run(kind, key="S35", wp=C.SET_WP, annual=RT_KWH):
        load0 = model.load
        d0 = _dt.date(2021, 1, 1)
        vals = []
        for i in range(365):
            dd = d0 + _dt.timedelta(days=i)
            for h in range(24):
                v = load0[len(vals)]
                if kind == "away" and dd.weekday() < 5 and 8 <= h < 17:
                    v *= 0.4  # tagsüber außer Haus: nur Kühlschrank, Standby, Router
                elif kind == "home" and 9 <= h < 17:
                    v *= 1.7  # tagsüber zu Hause: Mittagessen, Fernseher, Waschen, Licht
                elif kind == "night" and (h >= 22 or h < 6):
                    v *= 1.8  # Nachtschicht: Haushalt wach, schläft tagsüber
                elif kind == "night" and 9 <= h < 16:
                    v *= 0.5
                vals.append(v)
        tot = sum(vals)
        try:
            model.load = [v / tot * 1e6 for v in vals]
            return run(key, wp, 0, annual)
        finally:
            model.load = load0

    rt_cases = (("away", "Tagsüber meist außer Haus (werktags 8–17 Uhr)"), ("std", "Standardprofil H25"),
                ("home", "Tagsüber zu Hause, z. B. im Ruhestand"), ("night", "Nachtschicht (schläft tagsüber)"))
    rt = {k: rhythm_run(k) for k, _ in rt_cases}
    rt_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(rt[k]['used'])} kWh</td><td class=num>{fmt(rt[k]['used'] / rt[k]['pv'] * 100)} %</td>"
        f"<td class=num>{euro(rt[k]['eur'])}</td><td class=num>{fmt(C.SET_PREIS_EUR / rt[k]['eur'], 1)} Jahre</td></tr>"
        for k, lbl in rt_cases)
    rt_ax_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(rhythm_run(k, key=key)['eur'])}</td>" for key in ("S35", "S90", "W35", "O35")) + "</tr>"
        for k, lbl in rt_cases)
    rt_wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(rhythm_run(k, wp=wp)['eur'])}</td>" for wp in (600, C.SET_WP, 1200, 1600)) + "</tr>"
        for k, lbl in rt_cases)
    rt_diff = rt["home"]["eur"] - rt["away"]["eur"]

    # Zweitnutzung: Gartenlaube, Wochenendhaus, Ferienwohnung (Lastprofil aus Grundlast + Nutzungstagen, Annahmen im Artikel)
    def sec_run(kind, key="S35", wp=C.SET_WP):
        load0 = model.load
        d0 = _dt.date(2021, 1, 1)
        occ_m = (0.3, 0.3, 0.3, 0.6, 0.6, 0.9, 0.9, 0.9, 0.6, 0.6, 0.3, 0.3)
        spec = {"garden": (0, 350), "weekend": (25, 900), "holiday": (40, 2500), "main": (0, V)}[kind]
        stb, annual = spec
        w = []
        for i in range(365):
            dd = d0 + _dt.timedelta(days=i)
            for h in range(24):
                sh = load0[len(w)]
                if kind == "garden":
                    w.append(1.0)
                elif kind == "weekend":
                    on = (dd.weekday() == 4 and h >= 17) or dd.weekday() == 5 or (dd.weekday() == 6 and h < 18)
                    w.append(sh if on else 0.0)
                elif kind == "holiday":
                    w.append(sh * occ_m[dd.month - 1])
                else:
                    w.append(sh)
        sw = sum(w)
        base = stb * 8.76
        vals = [stb / 1000 + (annual - base) * x / sw for x in w]
        tot = sum(vals)
        try:
            model.load = [v / tot * 1e6 for v in vals]
            return run(key, wp, 0, tot)
        finally:
            model.load = load0

    sec_cases = (("garden", "Gartenlaube (nur Grundlast, 40 W Dauerlast)", 350), ("weekend", "Wochenendhaus (Fr abend bis So abend)", 900),
                 ("holiday", "Ferienwohnung (Auslastung nach Saison)", 2500), ("main", "Zum Vergleich: Hauptwohnung (H25)", V))
    sec = {k: sec_run(k) for k, _, _ in sec_cases}
    sec_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(kw)} kWh</td><td class=num>{fmt(sec[k]['used'])} kWh</td><td class=num>{fmt(sec[k]['used'] / sec[k]['pv'] * 100)} %</td>"
        f"<td class=num>{euro(sec[k]['eur'])}</td><td class=num>{fmt(C.SET_PREIS_EUR / sec[k]['eur'], 1)} Jahre</td></tr>"
        for k, lbl, kw in sec_cases)
    sec_wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(sec_run(k, wp=wp)['eur'])}</td>" for wp in (300, 450, 600, C.SET_WP)) + "</tr>"
        for k, lbl, _ in sec_cases[:3])
    sec_ax_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(sec_run(k, key=key)['eur'])}</td>" for key in ("S35", "S90", "W35", "O35")) + "</tr>"
        for k, lbl, _ in sec_cases[:3])

    # Sommerlast: Klimaanlage und Pool-Pumpe (zusätzliche Last mit eigenem Zeitprofil auf H25, Annahmen im Artikel)
    AC_KWH, POOL_KWH = 400, 400
    ac_cases = (
        ("Klimagerät nachmittags (13–19 Uhr, Juni–August)", lambda d, h: 1 if (d.month in (6, 7, 8) and 13 <= h < 19) else 0),
        ("Klimagerät mittags (10–16 Uhr, Juni–August)", lambda d, h: 1 if (d.month in (6, 7, 8) and 10 <= h < 16) else 0),
        ("Schlafzimmer-Klimagerät nachts (22–6 Uhr, Juni–August)", lambda d, h: 1 if (d.month in (6, 7, 8) and (h >= 22 or h < 6)) else 0),
    )
    pool_cases = (
        ("Pumpe mittags (10–16 Uhr, Mai–September)", lambda d, h: 1 if (5 <= d.month <= 9 and 10 <= h < 16) else 0),
        ("Pumpe abends (18–24 Uhr, Mai–September)", lambda d, h: 1 if (5 <= d.month <= 9 and h >= 18) else 0),
        ("Pumpe nachts (0–6 Uhr, Mai–September)", lambda d, h: 1 if (5 <= d.month <= 9 and h < 6) else 0),
    )
    sl0 = run("S35", C.SET_WP)
    ac_res = [(lbl, extra_run(fn, AC_KWH)) for lbl, fn in ac_cases]
    pool_res = [(lbl, extra_run(fn, POOL_KWH)) for lbl, fn in pool_cases]

    def sl_rows(res):
        return "".join(
            f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(r['used'] - sl0['used'])} kWh</td>"
            f"<td class=num>{fmt((r['used'] - sl0['used']) / (AC_KWH if res is ac_res else POOL_KWH) * 100)} %</td>"
            f"<td class=num>{euro(r['eur'])}</td><td class=num>{euro(r['eur'] - sl0['eur'])}</td></tr>"
            for lbl, (r, tot) in res)

    ac_rows, pool_rows = sl_rows(ac_res), sl_rows(pool_res)
    ac_day, ac_mid, ac_night = ac_res[0][1][0], ac_res[1][1][0], ac_res[2][1][0]
    pool_noon, pool_night = pool_res[0][1][0], pool_res[2][1][0]
    ac_wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(extra_run(fn, AC_KWH, wp=wp)[0]['eur'])}</td>" for wp in (600, C.SET_WP, 1200, 1600)) + "</tr>"
        for lbl, fn in ac_cases)
    ac_ax_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(extra_run(fn, AC_KWH, key=key)[0]['eur'])}</td>" for key in ("S35", "S90", "W35", "O35")) + "</tr>"
        for lbl, fn in ac_cases[:2] + ac_cases[2:])

    # Elektroheizung: Zusatzlast nur in der Heizperiode (Monatsanteile grob nach Heizgradtagen, Annahme), eigenes Zeitprofil
    HZW = (18, 15, 12, 6, 0, 0, 0, 0, 0, 6, 13, 18)
    hz_month = lambda d: HZW[d.month - 1] / [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][d.month - 1]
    HZ_KWH = 1500
    hz_cases = (
        ("Abends und morgens (6–8 und 17–23 Uhr)", lambda d, h: hz_month(d) if (6 <= h < 8 or 17 <= h < 23) else 0),
        ("Tagsüber zu Hause (8–17 Uhr)", lambda d, h: hz_month(d) if 8 <= h < 17 else 0),
        ("Ganztägig (6–23 Uhr)", lambda d, h: hz_month(d) if 6 <= h < 23 else 0),
        ("Nachts (22–6 Uhr, Speicherheizung)", lambda d, h: hz_month(d) if (h >= 22 or h < 6) else 0),
    )
    hz_res = [(lbl, extra_run(fn, HZ_KWH)) for lbl, fn in hz_cases]
    hz_rows = "".join(
        f"<tr><th scope=row>{lbl}</th><td class=num>{fmt(r['used'] - sl0['used'])} kWh</td>"
        f"<td class=num>{fmt((r['used'] - sl0['used']) / HZ_KWH * 100)} %</td>"
        f"<td class=num>{euro(r['eur'])}</td><td class=num>{euro(r['eur'] - sl0['eur'])}</td></tr>"
        for lbl, (r, tot) in hz_res)
    hz_eve, hz_day, hz_all, hz_night = (x[1][0] for x in hz_res)
    hz_share = lambda r: (r['used'] - sl0['used']) / HZ_KWH * 100
    hz_day_fn = hz_cases[1][1]
    hz_kwh_rows = "".join(
        f"<tr><th scope=row>{fmt(kw)} kWh</th>" + "".join(
            f"<td class=num>{euro(extra_run(hz_day_fn, kw, key=key)[0]['eur'] - run(key, C.SET_WP)['eur'])}</td>" for key in ("S35", "S90")) + "</tr>"
        for kw in (500, 1500, 3000))
    hz_ax_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(extra_run(fn, HZ_KWH, key=key)[0]['eur'])}</td>" for key in ("S35", "S90", "W35", "O35")) + "</tr>"
        for lbl, fn in hz_cases[:3])
    hz_wp_rows = "".join(
        f"<tr><th scope=row>{lbl}</th>" + "".join(f"<td class=num>{euro(extra_run(fn, HZ_KWH, wp=wp)[0]['eur'])}</td>" for wp in (600, C.SET_WP, 1200, 1600)) + "</tr>"
        for lbl, fn in hz_cases[:3])
    hz_winter_pv = sum(nm["S35"][i] for i in (10, 11, 0, 1)) / sum(nm["S35"]) * 100
    hz_winter_pv90 = sum(nm["S90"][i] for i in (10, 11, 0, 1)) / sum(nm["S90"]) * 100
    hz_dec = lambda key: nm[key][11] / 31 * C.SET_WP / 1000
    hz_dec35, hz_dec90 = hz_dec("S35"), hz_dec("S90")

    return [
        {
            "slug": "ausrichtung-neigung",
            "title": "Balkonkraftwerk: Welche Ausrichtung und Neigung bringt am meisten?",
            "desc": f"Süd, Ost oder West, senkrecht oder schräg: So stark beeinflusst die Montage den Ertrag deines Balkonkraftwerks, ausgewertet für {len(cy)} deutsche Städte.",
            "html": f"""
<p class="lead">Die Ausrichtung entscheidet stärker über den Ertrag als der Standort. Ein senkrecht montiertes West-Modul bringt nur etwa halb so viel wie ein schräg aufgeständertes Süd-Modul.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Senkrecht am Geländer kostet rund {fmt(100 - rel('S90'))} % Ertrag gegenüber 35° Neigung.</li>
<li>Südost und Südwest verlieren nur etwa {fmt(100 - rel('SW35'))} % gegenüber genau Süd.</li>
<li>Auch Ost oder West lohnt sich meist, nur langsamer.</li></ul></div>
<p>Die Tabelle zeigt den Durchschnitt über {len(cy)} deutsche Städte für ein Set mit {C.SET_WP} Wp. In Klammern steht der Anteil am Ertrag bei Süd und 35°.</p>
<div class="scroll"><table><thead><tr><th>Ausrichtung</th><th class=num>35° aufgeständert</th><th class=num>60° angekippt</th><th class=num>90° Geländer</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Was das für dich heißt</h2>
<ul>
<li><b>Ankippen lohnt sich:</b> Schon 60° statt senkrecht bringen im Schnitt {fmt((n['S60'] / n['S90'] - 1) * 100)} % mehr. Viele Geländer-Halterungen lassen sich um 20–30° verstellen.</li>
<li><b>Südwest ist oft praktischer als Süd:</b> Der Strom kommt eher am Nachmittag, wenn du zu Hause bist.</li>
<li><b>Ost oder West:</b> Senkrecht nach Westen erzeugt ein {C.SET_WP}-Wp-Set im Schnitt {fmt(n['W90'] * KWP)} kWh. Das spart je nach Verbrauch etwa {euro(run('W90', C.SET_WP)['eur'])} im Jahr; ein günstiges Set hat sich nach rund {fmt(C.SET_PREIS_EUR / run('W90', C.SET_WP)['eur'], 1)} Jahren bezahlt.</li>
<li><b>Ost und West kombinieren:</b> Ein Modul nach Osten, eins nach Westen verteilt den Strom über den Tag. Mehr dazu im <a href="{url('ratgeber/ost-west/')}">Ost-West-Ratgeber</a>.</li>
</ul>
<h2>Verschattung schlägt Ausrichtung</h2>
<p>Alle Werte gelten ohne Schatten. Ein Baum, der Balkon darüber oder ein Nachbarhaus können den Ertrag stärker senken als eine ungünstige Ausrichtung. Beobachte an einem sonnigen Tag, wann die Sonne wirklich auf die Module scheint. Was Schatten kostet und wie du ihn prüfst, steht im <a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Ratgeber zur Verschattung</a>.</p>
<p>Die genauen Werte für jede Ausrichtung und Neigung an deinem Ort zeigt die Tabelle auf der {more(url('staedte/'), 'Seite deiner Stadt')}</p>""",
        },
        {
            "slug": "ost-west",
            "title": "Balkonkraftwerk Ost-West: Lohnt sich die geteilte Ausrichtung?",
            "desc": "Ein Modul nach Osten, eins nach Westen: weniger Spitzenertrag, aber mehr Strom zu den Zeiten, in denen du ihn brauchst. Mit Simulation und Zahlen.",
            "html": f"""
<p class="lead">Wer zwei Seiten hat, kann die Module auf Ost und West verteilen. Die Jahressumme ist kleiner als nach Süden, aber der Strom fließt morgens und abends und passt so besser zum Verbrauch.</p>
<h2>Der Vergleich</h2>
<p>Ein Set mit {C.SET_WP} Wp, 35° Neigung, {fmt(V)} kWh Jahresverbrauch, deutscher Durchschnittsstandort:</p>
<div class="scroll"><table><thead><tr><th></th><th class=num>Ertrag</th><th class=num>Selbst genutzt</th><th class=num>Eigenverbrauch</th><th class=num>Ersparnis</th></tr></thead><tbody>
<tr><th scope=row>Süd</th><td class=num>{fmt(s35['pv'])} kWh</td><td class=num>{fmt(s35['used'])} kWh</td><td class=num>{fmt(s35['used'] / s35['pv'] * 100)} %</td><td class=num>{euro(s35['eur'])}</td></tr>
<tr><th scope=row>Ost-West</th><td class=num>{fmt(ow35['pv'])} kWh</td><td class=num>{fmt(ow35['used'])} kWh</td><td class=num>{fmt(ow35['used'] / ow35['pv'] * 100)} %</td><td class=num>{euro(ow35['eur'])}</td></tr>
</tbody></table></div>
<p>Ost-West erzeugt {fmt((1 - ow35['pv'] / s35['pv']) * 100)} % weniger Strom, du nutzt davon aber einen größeren Anteil selbst. Unterm Strich liegt die Ersparnis {fmt(abs(1 - ow35['eur'] / s35['eur']) * 100)} % {'unter' if ow35['eur'] < s35['eur'] else 'über'} der Süd-Variante.</p>
<h2>Wann Ost-West besonders sinnvoll ist</h2>
<ul>
<li><b>Bei großer Modulleistung:</b> Mit {fmt(2000)} Wp gehen nach Süden {fmt(big[2000]['S35']['clipped'])} kWh an der 800-W-Grenze verloren, bei Ost-West nur {fmt(big[2000]['OW35']['clipped'])} kWh, weil die Spitzen flacher sind.</li>
<li><b>Wenn du morgens und abends viel verbrauchst</b>, etwa durch Kaffeemaschine, Kochen oder Homeoffice.</li>
<li><b>Wenn es keine Südseite gibt.</b> Zwei Seiten sind dann besser als nur eine.</li>
</ul>
<p>Im {more(url('rechner/'), 'Rechner')} kannst du unter „Ausrichtung“ auch „Ost-West“ wählen.</p>""",
        },
        {
            "slug": "balkonkraftwerk-winter",
            "title": "Balkonkraftwerk im Winter: Wie viel Strom kommt noch?",
            "desc": "Ertrag im Dezember, Januar und Februar, und warum senkrechte Module am Balkongeländer im Winter fast so gut sind wie schräge. Monatswerte aus PVGIS.",
            "html": f"""
<p class="lead">Im Winter erzeugt ein Balkonkraftwerk deutlich weniger, aber nicht nichts. Und hier spielt die senkrechte Montage am Geländer ihre Stärke aus.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Von November bis Februar liefert ein {C.SET_WP}-Wp-Set im Schnitt {fmt(w90)} kWh senkrecht und {fmt(w35)} kWh aufgeständert.</li>
<li>Im Dezember bringt die senkrechte Montage {fmt(nm['S90'][11] / nm['S35'][11] * 100)} % des Ertrags der schrägen, im Juni nur {fmt(nm['S90'][5] / nm['S35'][5] * 100)} %.</li>
<li>Am meisten Winterstrom gibt es im Süden, etwa in {dez_rank[0]} und {dez_rank[1]}.</li></ul></div>
<h2>Monat für Monat</h2>
<figure>{bars([v * KWP for v in nm['S90']], [v * KWP for v in nm['S35']])}
<div class="legend"><span>Senkrecht (90°)</span><span class="alt">Aufgeständert (35°)</span></div>
<figcaption>kWh pro Monat, {C.SET_WP} Wp, Süd, Durchschnitt aus {len(cy)} Städten</figcaption></figure>
<div class="scroll"><table><thead><tr><th>Monat</th><th class=num>Senkrecht 90°</th><th class=num>Aufgeständert 35°</th><th class=num>Verhältnis</th></tr></thead><tbody>{month_rows}</tbody></table></div>
<h2>Warum senkrecht im Winter gut ist</h2>
<p>Im Dezember steht die Sonne mittags in Deutschland nur 13–18° über dem Horizont. Ein senkrechtes Modul trifft sie fast frontal. Im Sommer steht sie über 60° hoch, dann fällt das Licht sehr flach auf senkrechte Module. Deshalb ist der Abstand zwischen beiden Montagearten im Winter klein und im Sommer groß.</p>
<h2>Tipps für den Winter</h2>
<ul>
<li><b>Schnee:</b> Senkrechte Module bleiben meist frei, schräge können zuschneien. Nicht mit harten Gegenständen abkratzen.</li>
<li><b>Grundlast decken:</b> Im Winter reicht der Ertrag oft genau für Kühlschrank, Router und Standby. Fast alles wird selbst genutzt.</li>
<li><b>Speicher:</b> Im Winter wird er kaum voll. Er lohnt sich vor allem durch den Sommer.</li>
</ul>
<p>Pro Monat im Detail: <a href="{url('monat/dezember/')}">Dezember</a>, <a href="{url('monat/januar/')}">Januar</a>, <a href="{url('monat/februar/')}">Februar</a> mit Städte-Ranking, oder die <a href="{url('monat/')}">Übersicht aller Monate</a>.</p>
<p>Winterwerte für deinen Ort: {more(url('staedte/'), 'Stadt auswählen')}</p>""",
        },
        {
            "slug": "2000-watt",
            "title": "Balkonkraftwerk mit 2000 Watt: Was bringen mehr Module?",
            "desc": "Erlaubt sind bis zu 2.000 Wp Modulleistung, aber nur 800 W Einspeisung. Wie viel mehr Strom vier Module wirklich bringen, mit und ohne Speicher.",
            "html": f"""
<p class="lead">Seit dem Solarpaket I darfst du bis zu 2.000 Wp Module an ein Balkonkraftwerk anschließen. Der Wechselrichter speist aber höchstens 800 W ein. Lohnen sich mehr Module trotzdem?</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Mehr Module bringen vor allem morgens, abends und an trüben Tagen mehr Strom.</li>
<li>Mittags gehen Spitzen über 800 W verloren: bei {fmt(2000)} Wp nach Süden etwa {fmt(big[2000]['S35']['clipped'] / (big[2000]['S35']['pv'] + big[2000]['S35']['clipped']) * 100)} % des Ertrags.</li>
<li>Über 960 Wp ist laut Produktnorm statt Schuko-Stecker eine Einspeisesteckdose (z. B. Wieland) nötig.</li></ul></div>
<h2>So viel bringen mehr Module</h2>
<p>Süd, 35° aufgeständert, {fmt(V)} kWh Jahresverbrauch, deutscher Durchschnittsstandort, ohne Speicher:</p>
<div class="scroll"><table><thead><tr><th class=num>Module</th><th class=num>Nutzbarer Ertrag</th><th class=num>Verlust an der 800-W-Grenze</th><th class=num>Selbst genutzt</th><th class=num>Ersparnis</th></tr></thead><tbody>
{''.join(f"<tr><td class=num>{fmt(wp)} Wp</td><td class=num>{fmt(r['S35']['pv'])} kWh</td><td class=num>{fmt(r['S35']['clipped'])} kWh</td><td class=num>{fmt(r['S35']['used'])} kWh</td><td class=num>{euro(r['S35']['eur'])}</td></tr>" for wp, r in big.items())}
</tbody></table></div>
<p>Der Ertrag steigt deutlich, die Ersparnis aber weniger: Ohne Speicher fließt ein großer Teil des zusätzlichen Stroms ungenutzt ins Netz. Mit einem Speicher von 2 kWh steigt die Ersparnis bei {fmt(2000)} Wp auf etwa {euro(big_b['eur'])}, das sind {euro(big_extra)} mehr im Jahr.</p>
<h2>Senkrecht und Ost-West: weniger Verlust</h2>
<p>Am Balkongeländer (90°) sind die Mittagsspitzen niedriger. Mit {fmt(2000)} Wp gehen dort nur etwa {fmt(big[2000]['S90']['clipped'])} kWh verloren, bei Ost-West (35°) {fmt(big[2000]['OW35']['clipped'])} kWh. Für viele Module am Geländer ist die 800-W-Grenze deshalb kaum ein Problem.</p>
<h2>Worauf du achten musst</h2>
<ul>
<li><b>Stecker:</b> Bis 960 Wp genügt nach DIN VDE V 0126-95 ein Schuko-Stecker, darüber brauchst du eine Einspeisesteckdose, die eine Elektrofachkraft setzt.</li>
<li><b>Wechselrichter:</b> Er muss genug Eingänge haben oder du brauchst einen Speicher mit eigenen Solar-Eingängen.</li>
<li><b>Platz und Statik:</b> Vier Module wiegen 80–100 kg. Kläre die Befestigung, als Mieter auch mit dem <a href="{url('vermieter-antrag/')}">Vermieter</a>.</li>
</ul>
<p>Rechne deine Variante durch: {more(url('speicher-rechner/'), 'Speicher-Rechner')}</p>""",
        },
        {
            "slug": "speicher-lohnt-sich",
            "title": "Lohnt sich ein Speicher fürs Balkonkraftwerk? Die ehrliche Rechnung",
            "desc": "Mit Speicher steigt der Eigenverbrauch, aber rechnet sich das? Stundengenaue Simulation mit echten Ertragsdaten und aktuellen Preisen.",
            "html": f"""
<p class="lead">Ein Speicher erhöht vor allem, wie viel deines Solarstroms du selbst nutzt. Ob er sich lohnt, hängt fast nur von der Modulleistung und vom Aufpreis ab.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Bei einem kleinen Set mit {C.SET_WP} Wp bringt ein Speicher nur rund {euro(speicher_extra)} mehr im Jahr.</li>
<li>Bei {fmt(2000)} Wp sind es etwa {euro(big_extra)} im Jahr, weil sonst viel Mittagsstrom verloren geht.</li>
<li>Speicher kosten laut Stiftung Warentest (2026) etwa 700–1.000 € Aufpreis.</li></ul></div>
<h2>Beispiel 1: Kleines Set am Geländer</h2>
<p>{C.SET_WP} Wp, Süd, senkrecht, {fmt(V)} kWh Jahresverbrauch, deutscher Durchschnittsstandort, {fmt(P, 1)} ct/kWh:</p>
<div class="scroll"><table><thead><tr><th></th><th class=num>Eigenverbrauch</th><th class=num>Ersparnis pro Jahr</th></tr></thead><tbody>
<tr><th scope=row>Ohne Speicher</th><td class=num>{fmt(s90['used'] / s90['pv'] * 100)} %</td><td class=num>{euro(s90['eur'])}</td></tr>
<tr><th scope=row>Mit 2 kWh Speicher</th><td class=num>{fmt(s90b['used'] / s90b['pv'] * 100)} %</td><td class=num>{euro(s90b['eur'])}</td></tr>
</tbody></table></div>
<p>Bei {euro(C.SPEICHER_PREIS_EUR)} Aufpreis dauert es hier rund {fmt(C.SPEICHER_PREIS_EUR / speicher_extra)} Jahre, bis der Speicher sich bezahlt hat. Das ist länger, als viele Speicher halten.</p>
<h2>Beispiel 2: {fmt(2000)} Wp aufgeständert</h2>
<div class="scroll"><table><thead><tr><th></th><th class=num>Eigenverbrauch</th><th class=num>Ersparnis pro Jahr</th></tr></thead><tbody>
<tr><th scope=row>Ohne Speicher</th><td class=num>{fmt(big[2000]['S35']['used'] / big[2000]['S35']['pv'] * 100)} %</td><td class=num>{euro(big[2000]['S35']['eur'])}</td></tr>
<tr><th scope=row>Mit 2 kWh Speicher</th><td class=num>{fmt(big_b['used'] / big_b['pv'] * 100)} %</td><td class=num>{euro(big_b['eur'])}</td></tr>
</tbody></table></div>
<p>Hier hat sich ein Speicher für {euro(C.SPEICHER_PREIS_EUR)} nach etwa {fmt(C.SPEICHER_PREIS_EUR / big_extra, 1)} Jahren bezahlt.</p>
<h2>Gut zu wissen</h2>
<ul>
<li><b>Verluste:</b> Beim Laden und Entladen gehen zusammen etwa 10 % verloren, dazu kommt der Eigenverbrauch der Elektronik. Die Simulation rechnet mit {C.STANDBY_W} W, das sind rund {fmt(C.STANDBY_W * 8.76)} kWh im Jahr. Achte beim Kauf auf einen niedrigen Standby-Verbrauch.</li>
<li><b>DC- oder AC-gekoppelt:</b> Nur ein Speicher zwischen Modulen und Wechselrichter (DC-seitig) kann Strom über der 800-W-Grenze auffangen.</li>
<li><b>Anmeldung:</b> Der Speicher wird im Marktstammdatenregister zusätzlich als eigene Einheit eingetragen. Die Produktnorm DIN VDE V 0126-95 gilt nicht für Geräte mit Speicher.</li>
</ul>
<p>Spiel deine eigene Situation durch: {more(url('speicher-rechner/'), 'Speicher-Rechner')}</p>""",
        },
        {
            "slug": "bundeslaender-ranking",
            "title": "Wo lohnt sich ein Balkonkraftwerk am meisten? Ranking der Bundesländer",
            "desc": "Ertrag eines Balkonkraftwerks in allen 16 Bundesländern und den sonnigsten Städten Deutschlands, berechnet mit Satellitendaten.",
            "html": f"""
<p class="lead">Der Süden liegt vorn, aber der Abstand ist kleiner als viele denken: Zwischen der sonnigsten und der trübsten Stadt liegen nur rund {fmt((cy[best]['y']['S35'] / cy[worst]['y']['S35'] - 1) * 100)} % Ertrag.</p>
<p>Am meisten Strom erzeugt ein Balkonkraftwerk in <a href="{url('stadt/' + slug(best) + '/')}">{best}</a> ({fmt(cy[best]['y']['S35'] * KWP)} kWh mit {C.SET_WP} Wp, Süd, 35°), am wenigsten in <a href="{url('stadt/' + slug(worst) + '/')}">{worst}</a> ({fmt(cy[worst]['y']['S35'] * KWP)} kWh).</p>
<h2>Ranking der Bundesländer</h2>
<div class="scroll"><table><thead><tr><th class=num>#</th><th>Bundesland</th><th class=num>Ertrag pro Jahr ({C.SET_WP} Wp, 35° Süd)</th></tr></thead><tbody>{state_rows}</tbody></table></div>
<h2>Die zehn sonnigsten Städte</h2>
<ol>{''.join(f'<li><a href="{url("stadt/" + slug(c) + "/")}">{c}</a>: {fmt(cy[c]["y"]["S35"] * KWP)} kWh</li>' for c in x["by_yield"][:10])}</ol>
<h2>Lohnt es sich im Norden trotzdem?</h2>
<p>Meistens ja. Auch an den ertragsschwächsten Orten erzeugt ein {C.SET_WP}-Wp-Set aufgeständert über {fmt(cy[worst]['y']['S35'] * KWP)} kWh im Jahr. Ausrichtung und Verschattung deines Balkons sind wichtiger als das Bundesland.</p>""",
        },
        {
            "slug": "balkonkraftwerk-anmelden",
            "title": "Balkonkraftwerk anmelden 2026: Was wirklich noch nötig ist",
            "desc": "Marktstammdatenregister, Netzbetreiber, Zähler, 800-Watt-Grenze, Stecker: Die Regeln für Balkonkraftwerke seit dem Solarpaket I und der neuen VDE-Norm.",
            "html": """
<p class="lead">Seit dem Solarpaket I (in Kraft seit 16. Mai 2024) ist die Anmeldung deutlich einfacher geworden. Übrig bleibt im Wesentlichen ein Online-Formular.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Nur noch Eintrag im Marktstammdatenregister, innerhalb eines Monats nach Inbetriebnahme.</li>
<li>Bis 800 VA Wechselrichterleistung und 2.000 Wp Modulleistung.</li>
<li>Schuko-Stecker ist bis 960 Wp Modulleistung zulässig, darüber braucht es eine Einspeisesteckdose.</li></ul></div>
<h2>1. Eintrag im Marktstammdatenregister</h2>
<p>Jedes Balkonkraftwerk muss im <a href="https://www.marktstammdatenregister.de" rel="noopener">Marktstammdatenregister</a> der Bundesnetzagentur eingetragen werden, und zwar innerhalb eines Monats nach der Inbetriebnahme. Für Steckersolargeräte gibt es seit April 2024 ein verkürztes Formular mit wenigen Pflichtangaben. Die Registrierung ist kostenlos. Ein Speicher wird zusätzlich als eigene Einheit eingetragen.</p>
<h2>2. Netzbetreiber: keine eigene Meldung mehr</h2>
<p>Früher musstest du die Anlage zusätzlich beim Netzbetreiber anmelden. Das ist entfallen: Der Netzbetreiber bekommt die Daten aus dem Marktstammdatenregister.</p>
<h2>3. Der Stromzähler</h2>
<p>Hast du noch einen alten Ferraris-Zähler ohne Rücklaufsperre, darfst du das Balkonkraftwerk trotzdem sofort betreiben; der Zähler darf vorübergehend rückwärts laufen. Der Messstellenbetreiber tauscht ihn bei Bedarf gegen eine moderne Messeinrichtung. Der Tausch selbst kostet nichts extra, für den neuen Zähler dürfen aber bis zu 25 € brutto im Jahr berechnet werden (§ 32 MsbG).</p>
<h2>4. Die Grenzwerte</h2>
<ul>
<li><b>800 Voltampere</b> (praktisch 800 W) darf der Wechselrichter höchstens abgeben (§ 8 Abs. 5a EEG).</li>
<li><b>2.000 Watt-Peak</b> Modulleistung sind nach dem EEG erlaubt. Mehr Module bringen vor allem morgens, abends und an trüben Tagen mehr Strom. Details im <a href="../2000-watt/">Ratgeber zu 2.000 Watt</a>.</li>
</ul>
<h2>5. Stecker und Steckdose</h2>
<p>Seit dem 1. Dezember 2025 gibt es mit der DIN VDE V 0126-95 eine eigene Produktnorm für Steckersolargeräte ohne Speicher. Danach ist ein normaler Schuko-Stecker bis 960 Wp Modulleistung zulässig. Darüber brauchst du eine spezielle Einspeisesteckdose (z.&nbsp;B. Wieland), die eine Elektrofachkraft setzt. Manche Förderprogramme verlangen sie generell. Nutze in jedem Fall eine intakte, eigene Steckdose ohne Mehrfachstecker.</p>
<h2>6. Steuern</h2>
<p>Für Balkonkraftwerke, Speicher und Montage gilt beim Kauf 0 % Mehrwertsteuer (§ 12 Abs. 3 UStG). Einnahmen aus dem Betrieb sind nach § 3 Nr. 72 EStG einkommensteuerfrei. Eine Gewerbeanmeldung ist für ein Balkonkraftwerk nicht nötig.</p>
<p class="note">Dieser Ratgeber ersetzt keine Rechtsberatung. Regeln können sich ändern; maßgeblich sind die Angaben der Bundesnetzagentur und deines Netzbetreibers.</p>""",
        },
        {
            "slug": "balkonkraftwerk-mieter",
            "title": "Balkonkraftwerk als Mieter oder Eigentümer: Darf der Vermieter Nein sagen?",
            "desc": "Seit dem 17. Oktober 2024 haben Mieter und Wohnungseigentümer einen Anspruch auf ein Balkonkraftwerk. Was der Vermieter noch mitbestimmen darf.",
            "html": f"""
<p class="lead">Seit dem 17. Oktober 2024 können Mieter und Wohnungseigentümer verlangen, dass sie ein Balkonkraftwerk anbringen dürfen. Ein pauschales Nein gibt es nicht mehr.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Mieter haben einen Anspruch auf Erlaubnis (§ 554 BGB), brauchen sie aber trotzdem.</li>
<li>Der Vermieter darf bei der Art der Montage mitreden und eine Sicherheit für den Rückbau verlangen.</li>
<li>In der Eigentümergemeinschaft gilt ein ähnlicher Anspruch (§ 20 WEG); vor dem Beschluss nicht montieren.</li></ul></div>
<h2>Mieter</h2>
<p>Du kannst verlangen, dass der Vermieter dir die Anbringung erlaubt (§ 554 Abs. 1 BGB). Ablehnen darf er nur, wenn ihm die Maßnahme auch unter Würdigung deiner Interessen nicht zugemutet werden kann. Er kann Vorgaben zur Art der Montage machen und eine zusätzliche Sicherheit für den Rückbau verlangen. Beim Auszug musst du die Anlage in der Regel wieder entfernen.</p>
<h2>Wohnungseigentümer</h2>
<p>Jeder Wohnungseigentümer kann angemessene bauliche Veränderungen für Steckersolargeräte verlangen (§ 20 Abs. 2 WEG). Über die Durchführung beschließt die Gemeinschaft. Montiere erst, wenn der Beschluss gefasst ist.</p>
<h2>So stellst du den Antrag</h2>
<ol>
<li>Datenblatt des Sets und ein Foto oder eine Skizze der geplanten Montage beilegen.</li>
<li>Befestigung beschreiben, möglichst mit Halterung am Geländer und ohne Bohren in die Fassade.</li>
<li>Versicherung klären: Frag kurz bei deiner Haftpflichtversicherung nach, ob das Balkonkraftwerk mitversichert ist. Mehr im <a href="{url('ratgeber/balkonkraftwerk-versicherung/')}">Versicherungs-Ratgeber</a>.</li>
<li>Schriftlich zustellen und eine angemessene Frist nennen.</li>
</ol>
<p>Den fertigen Brief erstellst du mit unserem {more(url('vermieter-antrag/'), 'Antrags-Generator')}</p>
<p class="note">Dieser Ratgeber ersetzt keine Rechtsberatung. Im Streitfall helfen Mietervereine oder die Verbraucherzentrale.</p>""",
        },
        {
            "slug": "balkonkraftwerk-foerderung",
            "title": "Balkonkraftwerk Förderung 2026: So findest du Zuschüsse in deiner Stadt",
            "desc": "Gibt es Geld vom Staat fürs Balkonkraftwerk? Was bundesweit gilt, wie du kommunale Zuschüsse findest und wie sie die Amortisation verkürzen.",
            "html": f"""
<p class="lead">Eine bundesweite Förderung für Balkonkraftwerke gibt es nicht. Zuschüsse zahlen einzelne Länder, Städte und Stadtwerke, und diese Programme ändern sich ständig: Töpfe sind schnell leer, manche enden ohne Vorwarnung.</p>
<p class="note">Stand: Oktober 2026. Wir nennen nur Programme, die wir bei der ausschreibenden Stelle prüfen konnten. Prüfe die Bedingungen immer dort, bevor du kaufst.</p>
<h2>Was bundesweit gilt</h2>
<ul>
<li><b>0 % Mehrwertsteuer</b> auf Steckersolargeräte, Speicher und Montage (§ 12 Abs. 3 UStG). Das wirkt automatisch an der Kasse und spart rund 16 % gegenüber dem früheren Preis.</li>
<li><b>Keine Einspeisevergütung:</b> Überschuss geht unvergütet ins Netz. Eine Vergütung wäre nur ohne die Steckersolar-Vereinfachungen möglich und lohnt bei Balkonkraftwerken praktisch nie.</li>
<li><b>Kein Bundeszuschuss.</b> Der KfW-Förderkredit 270 ist für Anlagen dieser Größe praktisch irrelevant.</li>
</ul>
<h2>Geprüftes Landesprogramm</h2>
<p><b>Mecklenburg-Vorpommern:</b> Das Landesförderinstitut zahlt Mietern 500 € pro Anlage (Programm bis 31.12.2027). Den Antrag stellst du nach Installation und Inbetriebnahme. Das Kontingent für selbstnutzende Eigentümer ist erschöpft. Quelle: <a href="https://www.mv-serviceportal.de/leistung?leistungId=124386998" rel="noopener">MV-Serviceportal</a>.</p>
<h2>Wo es sonst Zuschüsse geben kann</h2>
<ol>
<li><b>Gemeinde oder Stadt:</b> Die meisten Programme laufen kommunal. Suche auf der Website deiner Stadt nach „Balkonkraftwerk Förderung“ oder „Steckersolar Zuschuss“.</li>
<li><b>Stadtwerke und Energieversorger:</b> Manche zahlen Kunden einen Bonus oder bieten vergünstigte Sets an.</li>
<li><b>Verbraucherzentrale:</b> Beratungsstellen kennen die lokale Lage und wissen, ob ein Programm gerade ausgeschöpft ist.</li>
</ol>
<h2>Die häufigsten Fallen</h2>
<ul>
<li><b>Reihenfolge beachten:</b> Manche Programme verlangen den Antrag vor dem Kauf, andere (wie Mecklenburg-Vorpommern) erst nach der Inbetriebnahme. Lies die Bedingungen genau.</li>
<li><b>Technische Anforderungen:</b> Oft verlangt werden eine Mindest-Modulleistung, ein normgerechter Wechselrichter, teils ein Wieland-Stecker und die Registrierung im <a href="{url('ratgeber/balkonkraftwerk-anmelden/')}">Marktstammdatenregister</a>.</li>
<li><b>Nur ein Gerät pro Haushalt</b> oder pro Zählpunkt ist üblich.</li>
<li><b>Ausgeschöpfte Töpfe:</b> Auf Übersichtsseiten steht oft noch „Förderung 2026“, obwohl keine Mittel mehr da sind. Frag im Zweifel per E-Mail nach.</li>
</ul>
<h2>Wie stark verkürzt ein Zuschuss die Amortisation?</h2>
<p>Beispiel: Ein Set mit {C.SET_WP} Wp für {euro(C.SET_PREIS_EUR)} am Süd-Balkon (senkrecht) spart einem Haushalt mit {fmt(V)} kWh Verbrauch im deutschen Schnitt rund {euro(s90['eur'])} im Jahr.</p>
<div class="scroll"><table><thead><tr><th class=num>Zuschuss</th><th class=num>Eigenanteil</th><th class=num>Amortisation</th></tr></thead><tbody>
{''.join(f"<tr><td class=num>{euro(f)}</td><td class=num>{euro(C.SET_PREIS_EUR - f)}</td><td class=num>{fmt((C.SET_PREIS_EUR - f) / s90['eur'], 1)} Jahre</td></tr>" for f in (0, 100, 200, 300))}
</tbody></table></div>
<p>In den meisten Fällen rechnet sich ein Balkonkraftwerk auch ohne Förderung, sofern Ausrichtung und Verschattung passen. Wie viel dein Standort bringt, siehst du auf der <a href="{url('staedte/')}">Seite deiner Stadt</a>.</p>
<p class="note">Keine Rechts- oder Steuerberatung. Förderbedingungen ändern sich; maßgeblich sind die Angaben der jeweiligen Stelle.</p>""",
        },
        {
            "slug": "balkonkraftwerk-versicherung",
            "title": "Balkonkraftwerk versichern: Hausrat, Haftpflicht und was du melden solltest",
            "desc": "Brauchst du eine eigene Versicherung fürs Balkonkraftwerk? Meist nicht. Was Hausrat und Haftpflicht abdecken, was du dem Versicherer melden solltest und wo Lücken bleiben.",
            "html": f"""
<p class="lead">Für ein Balkonkraftwerk brauchst du in der Regel keine eigene Versicherung. Es lohnt sich aber, Hausrat- und Haftpflichtversicherung einmal kurz zu informieren und die Bestätigung aufzuheben.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Die Anlage ist meist Teil des Hausrats: Schäden durch Sturm, Hagel, Blitz/Überspannung oder Diebstahl können dort abgedeckt sein, je nach Vertrag.</li>
<li>Fremdschäden (etwa ein herabfallendes Modul) gehören in die private Haftpflicht.</li>
<li>Melde das Gerät beiden Versicherern und bewahre die Bestätigung auf. Das kostet oft nichts extra.</li></ul></div>
<h2>Hausratversicherung: Schäden an der Anlage</h2>
<p>Nach Angaben der Verbraucherzentrale gelten Balkonkraftwerke meist als Teil des Hausrats. Seit den neuen Musterbedingungen des Versicherungsverbands GDV (2023) sind sie dort ausdrücklich genannt. Diese Bedingungen sind aber nur eine Empfehlung: Dein Versicherer kann abweichen, und ältere Verträge enthalten sie womöglich nicht. Ob Diebstahl, Sturm und Hagel abgedeckt sind und bis zu welcher Summe, steht in deinen Vertragsbedingungen.</p>
<h2>Haftpflicht: Schäden bei anderen</h2>
<p>Fällt ein Modul bei Sturm vom Geländer und trifft ein Auto oder einen Passanten, ist das ein Fall für die private Haftpflichtversicherung. Frag nach, ob sie auch Schäden durch den Betrieb der Anlage abdeckt (zum Beispiel einen Kurzschluss), und lass dir das bei Bedarf schriftlich ergänzen. Wichtig ist eine solide Montage: Geländer-Halterungen müssen Windlast aushalten, und Kabel und Stecker gehören geschützt.</p>
<h2>Checkliste in 10 Minuten</h2>
<ol>
<li>Vertragsunterlagen von Hausrat und Haftpflicht heraussuchen und nach „Balkonkraftwerk“, „Steckersolar“ oder „Photovoltaik“ suchen.</li>
<li>Dem Versicherer das Gerät kurz melden: Modulleistung, Kaufpreis, Montageort. Eine E-Mail genügt.</li>
<li>Fragen: Ist Diebstahl mitversichert? Gilt das auch am Balkongeländer? Ist ein Speicher (Akku) ausdrücklich eingeschlossen?</li>
<li>Bestätigung der Versicherung abheften, zusammen mit Rechnung und Datenblatt.</li>
<li>Als Mieter oder Eigentümer: Den Versicherungsnachweis dem <a href="{url('vermieter-antrag/')}">Antrag an den Vermieter</a> beilegen. Das nimmt oft Bedenken.</li>
</ol>
<h2>Lohnt sich eine eigene Police?</h2>
<p>Bei einem Set für {euro(C.SET_PREIS_EUR)} meist nicht: Der Jahresbeitrag stünde in keinem Verhältnis zum Wert. Der GDV sieht die Hausratpolice als ausreichend. Teurer wird es bei einem Speicher oder wenn du eine Anlage fest am Gebäude montierst; dann kann sie eher zur Wohngebäudeversicherung gehören. Frag in dem Fall bei Vermieter bzw. Eigentümergemeinschaft nach.</p>
<p>Zum finanziellen Gesamtbild: Ein {C.SET_WP}-Wp-Set spart im Schnitt etwa {euro(s35['eur'])} im Jahr. Mehr dazu in der <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Kauf-Checkliste</a>.</p>
<p>Quellen: <a href="https://www.verbraucherzentrale.de/wissen/energie/erneuerbare-energien/faq-zu-steckersolargeraeten-das-sind-die-haeufigsten-fragen-86652">Verbraucherzentrale: FAQ zu Steckersolar-Geräten</a>, <a href="https://www.verbraucherzentrale-rlp.de/pressemitteilungen/richtig-gut-versichert-balkonkraftwerke-88229">Verbraucherzentrale Rheinland-Pfalz: Richtig gut versichert</a>, <a href="https://www.gdv.de/gdv/medien/medieninformationen/neue-musterbedingungen-balkonkraftwerke-kuenftig-ueber-die-hausratpolice-versichert-157730">GDV: Neue Musterbedingungen</a>.</p>
<p class="note">Stand Oktober 2026. Dieser Ratgeber ersetzt keine Versicherungsberatung; maßgeblich sind deine Vertragsbedingungen.</p>""",
        },
        {
            "slug": "balkonkraftwerk-verschattung",
            "title": "Balkonkraftwerk und Verschattung: Wie viel Ertrag kostet Schatten?",
            "desc": "Ein Schatten kann mehr Ertrag kosten als die falsche Ausrichtung. So erkennst du Verschattung am Balkon, was sie kostet und wann sich das Balkonkraftwerk trotzdem lohnt.",
            "html": f"""
<p class="lead">Schatten ist der größte Ertragskiller am Balkon, und er wird beim Kauf am häufigsten übersehen. Schon ein Schatten auf einem Teil des Moduls kann die Leistung stark drücken, weil die Zellen im Modul hintereinander geschaltet sind.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Alle Ertragswerte auf dieser Website gelten ohne Verschattung. Echte Werte liegen bei Schatten darunter.</li>
<li>Ein Set mit {C.SET_WP} Wp (Süd, 35°) spart unverschattet etwa {euro(shade[0]['eur'])} im Jahr, mit 30 % Ertragsverlust nur noch {euro(shade[0.3]['eur'])}.</li>
<li>Schatten am Morgen oder Abend kostet wenig, Schatten um die Mittagszeit viel.</li></ul></div>
<h2>Was Schatten mit dem Modul macht</h2>
<p>Die Zellen eines Moduls sind in Reihe geschaltet: Die schwächste Zelle bestimmt den Strom eines ganzen Strangs. Bypassdioden überbrücken verschattete Teile, damit nicht das ganze Modul ausfällt, aber der überbrückte Abschnitt liefert dann nichts. Deshalb ist die Faustregel: Ein Schatten, der nur ein Zehntel der Fläche bedeckt, kann deutlich mehr als zehn Prozent Leistung kosten. Wie viel genau, hängt von Modul, Schattenform und Wechselrichter ab, eine pauschale Zahl gibt es nicht.</p>
<h2>Was ein Ertragsverlust kostet</h2>
<p>Rechenbeispiel mit der Stundensimulation: {C.SET_WP} Wp, Süd, 35°, {fmt(V)} kWh Verbrauch, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten. Der Verlust ist hier pauschal über das Jahr angesetzt.</p>
<div class="scroll"><table><thead><tr><th></th><th class=num>Ertrag</th><th class=num>Ersparnis</th><th class=num>Amortisation</th></tr></thead><tbody>{shade_rows}</tbody></table></div>
<p>Selbst mit 30 % Verlust hat sich ein Set für {euro(C.SET_PREIS_EUR)} nach etwa {fmt(C.SET_PREIS_EUR / shade[0.3]['eur'], 1)} Jahren bezahlt. Verschattung macht ein Balkonkraftwerk also selten sinnlos, aber sie verlängert die Amortisation spürbar.</p>
<h2>Typische Schattenquellen am Balkon</h2>
<ul>
<li><b>Der Balkon darüber:</b> Im Sommer steht die Sonne mittags in Deutschland bis zu 60° hoch (bei 51° Breite rund 62°). Ein Überstand von oben beschattet senkrechte Module dann im oberen Teil. Im Dezember steht sie mittags nur etwa 15° hoch, dann reicht ein Nachbargebäude gegenüber.</li>
<li><b>Bäume:</b> Laubbäume schatten im Sommer, wenn du den meisten Ertrag hättest, und sind im Winter kahl.</li>
<li><b>Geländer und Brüstung:</b> Eine blickdichte Brüstung vor den Modulen oder ein Blumenkasten vor der Unterkante kann unten Schatten werfen.</li>
<li><b>Nachbarhäuser, Schornsteine, Antennen:</b> Sie wandern mit der Sonne und treffen oft nur Morgen oder Abend.</li>
<li><b>Die eigenen Module:</b> Aufgeständerte Module in mehreren Reihen verschatten sich gegenseitig. Nach dem Aufstellen mit Abstand planen.</li>
</ul>
<h2>So prüfst du deinen Balkon vor dem Kauf</h2>
<ol>
<li>Schau an einem sonnigen Tag zu drei Zeiten (9, 12 und 16 Uhr) auf die Stelle, an der die Module hängen sollen, und notiere, ob Schatten darauf fällt.</li>
<li>Mach jeweils ein Foto, am besten im Frühjahr oder Herbst, wenn die Sonne mittelhoch steht. Im Hochsommer ist das Bild zu optimistisch, im Winter zu pessimistisch.</li>
<li>Prüfe, welche Schatten gerade zur Mittagszeit fallen. Alles zwischen 10 und 15 Uhr zählt am stärksten.</li>
<li>Wenn nur die Randzeiten betroffen sind, rechne ruhig mit dem Normalwert. Bei Mittagsschatten plane mit 20–30 % weniger.</li>
</ol>
<h2>Was du tun kannst</h2>
<ul>
<li><b>Anderen Ort suchen:</b> Eine Stelle am Geländer, an der Wand oder auf dem Boden kann viel weniger Schatten bekommen als die erste Idee.</li>
<li><b>Höher oder weiter außen montieren:</b> Manchmal reichen 30 cm, damit der Überstand nicht mehr trifft.</li>
<li><b>Zwei Module getrennt ausrichten:</b> Verschattet nur ein Modul, kann der Schaden begrenzt bleiben. Bei Modellen mit zwei Eingängen (zwei MPP-Trackern) laufen beide unabhängig voneinander, frag danach beim Kauf.</li>
<li><b>Nach Verbrauch planen:</b> Fällt der Schatten am Vormittag, die Sonne scheint aber nachmittags, ist die Ausrichtung nach Südwest oft besser als Süd: <a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>.</li>
</ul>
<p>Eigene Verlustannahmen kannst du im {more(url('rechner/'), 'Rechner')} grob nachstellen, indem du eine ungünstigere Ausrichtung oder weniger Modulleistung wählst. Vor dem Kauf hilft die <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Kauf-Checkliste</a>.</p>
<p class="note">Stand Oktober 2026. Die Tabelle ist eine Modellrechnung mit pauschalem Verlust, keine Messung. Reale Schatten verändern sich mit Tages- und Jahreszeit.</p>""",
        },
        {
            "slug": "balkonkraftwerk-kaufen",
            "title": "Balkonkraftwerk kaufen: Checkliste für Stecker, Zähler und Leistung",
            "desc": "Worauf du vor dem Kauf achten solltest: 800 W und 960 Wp, Schuko oder Wieland, alter Stromzähler, Halterung und Preis. Mit Rechenbeispiel aus unseren Ertragsdaten.",
            "html": f"""
<p class="lead">Ein Balkonkraftwerk ist schnell bestellt, aber vier Dinge solltest du vorher klären: Leistung, Stecker, Zähler und Montage. Diese Checkliste führt dich durch.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Der Wechselrichter darf höchstens 800 W einspeisen, die Module dürfen mehr Leistung haben.</li>
<li>Am normalen Schuko-Stecker sind nach DIN VDE V 0126-95 höchstens 960 Wp Modulleistung vorgesehen.</li>
<li>Ein alter Zähler ist kein Hindernis: Anmelden musst du das Gerät nur im Marktstammdatenregister.</li></ul></div>
<h2>1. Leistung: Wie viel Wp brauchst du?</h2>
<p>Ein Set mit {C.SET_WP} Wp spart im deutschen Schnitt bei Süd-Ausrichtung und 35° Neigung etwa {euro(s35['eur'])} im Jahr (bei {fmt(V)} kWh Verbrauch und {C.STROMPREIS_CT} ct/kWh). Größere Module bringen mehr Ertrag, aber mit abnehmendem Nutzen, weil der Wechselrichter bei 800 W kappt:</p>
<div class="scroll"><table><thead><tr><th class=num>Modulleistung</th><th class=num>Ersparnis Süd 35°</th><th class=num>Gekappt</th></tr></thead><tbody>
{''.join(f"<tr><td class=num>{fmt(wp)} Wp</td><td class=num>{euro(big[wp]['S35']['eur'])}</td><td class=num>{fmt(big[wp]['S35']['clipped'])} kWh</td></tr>" for wp in (900, 1200, 1600, 2000))}
</tbody></table></div>
<p>Wer nicht genau nach Süden und schräg montieren kann, profitiert eher von mehr Modulleistung (Vergleich: <a href="{url('ratgeber/600-oder-800-watt-balkonkraftwerk/')}">600 oder 800 Watt?</a>). Mehr dazu im <a href="{url('ratgeber/2000-watt/')}">Ratgeber zu 2000 Wp</a>.</p>
<h2>2. Stecker: Schuko oder Wieland?</h2>
<ul>
<li><b>Schuko-Stecker:</b> Du steckst das Gerät in eine normale Steckdose. Das ist bis 960 Wp Modulleistung vorgesehen, also passend zu {C.SET_WP}-Wp-Sets. Der Wechselrichter muss die geltenden Sicherheitsanforderungen erfüllen. Frag den Händler nach der Konformität zur Norm.</li>
<li><b>Wieland-Steckdose:</b> Eine spezielle Energiesteckdose, die ein Elektriker installiert. Sie ist die Lösung für mehr Modulleistung (bis 2.000 Wp) und wird auch von manchen Förderprogrammen verlangt.</li>
<li><b>Keine Steckdosenleiste:</b> Schließe das Gerät nie über Mehrfachstecker an.</li>
</ul>
<p>Quelle: <a href="https://www.vzhh.de/presse/licht-schatten-die-neue-norm-fuer-balkonkraftwerke-bringt-klarheit">Verbraucherzentrale Hamburg zur neuen Norm</a>. Bei Unsicherheit entscheidet ein Elektriker.</p>
<h2>3. Zähler: Muss er getauscht werden?</h2>
<p>Ein alter Ferraris-Zähler dreht bei Einspeisung rückwärts. Das ist seit dem Solarpaket I vom April 2024 kein Verstoß mehr, und du musst das Gerät nicht mehr beim Netzbetreiber anmelden, sondern nur im <a href="{url('ratgeber/balkonkraftwerk-anmelden/')}">Marktstammdatenregister</a>. Der Netzbetreiber tauscht den Zähler später gegen einen zeitgemäßen. Zählerwechsel und Kosten dafür unterscheiden sich je nach Messstellenbetreiber; schau in dessen Preisblatt oder frag bei der Verbraucherzentrale nach.</p>
<h2>4. Montage: Wo und womit?</h2>
<ul>
<li><b>Geländer:</b> Prüfe vor dem Kauf, ob die Halterung zu Geländerform und -breite passt, und frag bei Mietwohnungen vorher den Vermieter (<a href="{url('ratgeber/balkonkraftwerk-mieter/')}">Ratgeber Mieter</a>).</li>
<li><b>Sicherheit:</b> Module wiegen etwa 20–25 kg pro Stück und müssen gegen Wind gesichert sein. Nutze nur Halterungen, die für das Gewicht und die Modulgröße zugelassen sind.</li>
<li><b>Ausrichtung:</b> Ein paar Grad mehr oder weniger machen kaum etwas aus. Wichtiger ist, dass kein Schatten auf die Module fällt (<a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">was Schatten kostet</a>): <a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>.</li>
</ul>
<h2>5. Preis und Wirtschaftlichkeit</h2>
<p>Komplettsets mit zwei Modulen und 800-W-Wechselrichter kosten meist {euro(300)}–{euro(500)}. Bei {euro(C.SET_PREIS_EUR)} und {euro(s35['eur'])} Ersparnis pro Jahr (Süd, 35°) hat sich das Set nach rund {fmt(C.SET_PREIS_EUR / s35['eur'], 1)} Jahren bezahlt. Am Geländer (senkrecht, Süd) sind es {fmt(C.SET_PREIS_EUR / s90['eur'], 1)} Jahre. Rechne deinen Fall im {more(url('rechner/'), 'Rechner')}</p>
<h2>Checkliste vor dem Kauf</h2>
<ol>
<li>Ausrichtung, Neigung und Verschattung des Balkons geprüft.</li>
<li>Bei Miete oder Eigentümergemeinschaft Erlaubnis eingeholt.</li>
<li>Wechselrichter mit höchstens 800 W und Nachweis der Normkonformität.</li>
<li>Stecker passend zur Modulleistung (Schuko bis 960 Wp, sonst Wieland).</li>
<li>Halterung passend zu Geländer und Modulgewicht.</li>
<li>Rechnung mit 0 % Umsatzsteuer aufbewahren (<a href="{url('ratgeber/balkonkraftwerk-steuer/')}">Steuer-Ratgeber</a>).</li>
<li>Nach der Montage: Registrierung im Marktstammdatenregister.</li>
</ol>
<p class="note">Stand: Oktober 2026. Keine Rechts- oder Elektrikerberatung; maßgeblich sind die Normen, die Angaben der Bundesnetzagentur und dein Netzbetreiber.</p>""",
        },
        {
            "slug": "lohnt-sich-balkonkraftwerk",
            "title": "Lohnt sich ein Balkonkraftwerk? Amortisation mit Rechenbeispielen",
            "desc": "Wann rechnet sich ein Balkonkraftwerk? Ersparnis und Amortisation nach Stromverbrauch, Ausrichtung, Strompreis und Standort, berechnet mit Stundensimulation und PVGIS-Daten.",
            "html": f"""
<p class="lead">Ja, in den meisten Fällen: Ein {C.SET_WP}-Wp-Set für {euro(C.SET_PREIS_EUR)} spart bei durchschnittlichem Standort und Süd-Ausrichtung etwa {euro(ls_base['eur'])} im Jahr und hat sich nach rund {fmt(amort(ls_base), 1)} Jahren bezahlt gemacht. Hier siehst du, wovon das abhängt und wann es sich nicht lohnt.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Beispiel: {C.SET_WP} Wp, Süd, 35°, {fmt(V)} kWh Verbrauch, {C.STROMPREIS_CT} ct/kWh: {fmt(ls_base['used'])} kWh Eigennutzung, {euro(ls_base['eur'])} Ersparnis pro Jahr.</li>
<li>Wie schnell es sich rechnet, hängt vor allem von der Ausrichtung und deinem Verbrauch ab. Der Standort in Deutschland macht deutlich weniger aus: zwischen {best} und {worst} liegen {fmt((ls_best['eur'] / ls_worst['eur'] - 1) * 100)} % Unterschied in der Ersparnis.</li>
<li>Über 20 Jahre bleiben im Beispiel rund {euro(ls_20)} nach Abzug der Anschaffung (ohne Strompreisänderung, ohne Förderung, ohne Ersatzkosten).</li></ul></div>
<h2>Die Rechnung</h2>
<p>Ein Balkonkraftwerk spart nur den Strom, den du selbst verbrauchst. Was du ins Netz einspeist, wird in der Praxis nicht vergütet. Deshalb zählt der <b>Eigenverbrauch</b>: Im Beispiel nutzt du {fmt(ls_share)} % der Erzeugung selbst, der Rest geht ins Netz oder wird vom Wechselrichter bei 800 W gekappt. Die Ersparnis ist also Eigennutzung × Strompreis. Alle Werte stammen aus der Stundensimulation mit Standardlastprofil H25 (<a href="{url('methodik/')}">Methodik</a>) und sind eine Modellrechnung, keine Garantie.</p>
<h2>Wie Verbrauch und Ausrichtung den Ertrag verändern</h2>
<p>Ersparnis pro Jahr und Amortisation (in Klammern) für ein {C.SET_WP}-Wp-Set zu {euro(C.SET_PREIS_EUR)}, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung:</p>
<div class="scroll"><table><thead><tr><th>Ausrichtung</th><th class=num>1.500 kWh</th><th class=num>2.500 kWh</th><th class=num>4.000 kWh</th></tr></thead><tbody>{ls_rows}</tbody></table></div>
<p>Je mehr du tagsüber verbrauchst, desto höher der Eigenverbrauch. Wer 1.500 kWh im Jahr verbraucht (Single, oft tagsüber außer Haus), nutzt weniger vom Solarstrom selbst als ein Haushalt mit Homeoffice. Im ungünstigen Fall (senkrecht am Geländer, nur {fmt(1500)} kWh) sind es {euro(ls_bad['eur'])} pro Jahr und {fmt(amort(ls_bad), 1)} Jahre bis zur Amortisation. Mehr zu den Winkeln: {more(url('ratgeber/ausrichtung-neigung/'), 'Ausrichtung und Neigung')}</p>
<h2>Wie der Strompreis die Amortisation verschiebt</h2>
<div class="scroll"><table><thead><tr><th>Strompreis</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{ls_price_rows}</tbody></table></div>
<p>Sinkende Strompreise verlängern die Amortisation, steigende verkürzen sie. Aktuelle Tarife vergleichst du auf Vergleichsportalen; die {C.STROMPREIS_CT} ct sind ein Richtwert (Stand Oktober 2026).</p>
<h2>Und der Standort?</h2>
<p>Das ertragreichste {best} liefert mit {C.SET_WP} Wp, Süd, 35° rund {fmt(cy[best]['y']['S35'] * KWP)} kWh, das schwächste {worst} {fmt(cy[worst]['y']['S35'] * KWP)} kWh. Das ergibt {euro(ls_best['eur'])} gegenüber {euro(ls_worst['eur'])} Ersparnis pro Jahr. Der Standort entscheidet also selten, ob es sich lohnt. Die Werte für deine Stadt: {more(url('staedte/'), 'Stadt auswählen')}</p>
<h2>Wann sich ein Balkonkraftwerk eher nicht lohnt</h2>
<ul>
<li><b>Dauerhafter Schatten</b> auf den Modulen: Schon 30 % weniger Ertrag verlängern die Amortisation spürbar (<a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Verschattung</a>).</li>
<li><b>Sehr niedriger Tagesverbrauch</b>, etwa wenn tagsüber niemand zu Hause ist und kaum Grundlast läuft.</li>
<li><b>Nordseite</b> oder stark verbaute Balkone. Ost und West dagegen rechnen sich meist (<a href="{url('ratgeber/balkonkraftwerk-ohne-suedbalkon/')}">Balkon ohne Süd</a>).</li>
<li><b>Sehr teures Set oder Speicher:</b> Ein Speicher kostet {euro(C.SPEICHER_PREIS_EUR)} extra und rechnet sich meist deutlich später (<a href="{url('ratgeber/speicher-lohnt-sich/')}">Speicher-Ratgeber</a>).</li>
</ul>
<h2>So bringst du die Amortisation nach vorn</h2>
<ol>
<li>Einen Platz mit wenig Schatten wählen; das bringt meist mehr als jede Zusatzausgabe.</li>
<li>Verbrauch in die Mittagsstunden legen: Waschmaschine, Spülmaschine und Trockner tagsüber laufen lassen (<a href="{url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/')}">Eigenverbrauch erhöhen</a>).</li>
<li>Preise vergleichen und auf Herstellerfreigaben achten (<a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Kauf-Checkliste</a>).</li>
<li>Vorher prüfen, ob dein Ort einen Zuschuss zahlt (<a href="{url('ratgeber/balkonkraftwerk-foerderung/')}">Förderung</a>).</li>
</ol>
<p>Für Single, Paar oder Familie im Detail: {more(url('ratgeber/balkonkraftwerk-single-paar-familie/'), 'Balkonkraftwerk nach Haushaltsgröße')} Mit deinen eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}.</p>
<p class="note">Stand November 2026. Modellrechnung auf Basis von PVGIS-Daten, Standardlastprofil und den hier genannten Annahmen; die tatsächliche Ersparnis hängt von Verbrauchsverhalten, Wetter und Strompreis ab. Keine Finanz- oder Steuerberatung.</p>""",
        },
        {
            "slug": "balkonkraftwerk-ohne-suedbalkon",
            "title": "Balkonkraftwerk ohne Südbalkon: Lohnt sich Ost, West oder Südwest?",
            "desc": "Dein Balkon zeigt nach Osten oder Westen? Ertrag, Ersparnis und Amortisation für jede Himmelsrichtung, senkrecht und aufgeständert, berechnet aus PVGIS-Daten und Stundensimulation.",
            "html": f"""
<p class="lead">Du brauchst keinen Südbalkon. Ein {C.SET_WP}-Wp-Set senkrecht an einem Westbalkon spart im Beispiel noch rund {euro(os_w90['eur'])} im Jahr und hat sich nach etwa {fmt(amort(os_w90), 1)} Jahren bezahlt; ein Ostbalkon liegt bei {euro(os_o90['eur'])}.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Südost und Südwest sind fast so gut wie Süd: aufgeständert verlierst du nur etwa {fmt(100 - rel('SW35'))} %.</li>
<li>Ost und West senkrecht bringen etwa {fmt(rel('W90') / rel('S90') * 100)} % des Ertrags einer senkrechten Süd-Montage, rechnen sich aber meist trotzdem.</li>
<li>Zum Ankippen: Nach Osten oder Westen ist eine flache Neigung besser als eine steile. Schon 15° bringen im Beispiel {euro(os_w15['eur'])} statt {euro(os_w90['eur'])}.</li></ul></div>
<h2>Ersparnis nach Himmelsrichtung</h2>
<p>{C.SET_WP} Wp, {fmt(V)} kWh Verbrauch, {C.STROMPREIS_CT} ct/kWh, Set für {euro(C.SET_PREIS_EUR)}, Durchschnitt aus {len(cy)} Städten, ohne Verschattung. Ersparnis pro Jahr, in Klammern die Amortisation:</p>
<div class="scroll"><table><thead><tr><th>Ausrichtung</th><th class=num>35° aufgeständert</th><th class=num>90° Geländer</th></tr></thead><tbody>{os_rows}</tbody></table></div>
<p>Die Werte stammen aus der Stundensimulation mit Standardlastprofil (<a href="{url('methodik/')}">Methodik</a>), nicht aus einer einfachen Jahressumme. Das ist wichtig: Ost- und Westmodule erzeugen weniger, der Strom verteilt sich aber breiter über den Tag, sodass ein größerer Teil davon im Haushalt gebraucht wird.</p>
<h2>Ost, West oder beides?</h2>
<ul>
<li><b>Nur Westseite:</b> Der Strom kommt am Nachmittag und frühen Abend. Das passt, wenn du nachmittags zu Hause bist oder abends kochst.</li>
<li><b>Nur Ostseite:</b> Der Strom kommt am Vormittag. Gut bei Homeoffice oder Frühstück, weniger gut bei Schichtarbeit am Morgen.</li>
<li><b>Ost und West kombiniert</b> (zwei Balkone oder Eckbalkon): senkrecht rund {euro(os_ow90['eur'])} im Jahr bei {fmt(os_ow90['pv'])} kWh Erzeugung. Mehr dazu im <a href="{url('ratgeber/ost-west/')}">Ost-West-Ratgeber</a>.</li>
<li><b>Südwest statt Süd:</b> Aufgeständert {euro(os_sw35['eur'])} statt {euro(run('S35', C.SET_WP)['eur'])}. Der Unterschied ist klein, der Strom kommt aber später am Tag.</li>
</ul>
<h2>Mehr Module, wenn die Ausrichtung schwach ist?</h2>
<p>Die Steckdose begrenzt die Einspeisung auf 800 VA, die Module dürfen mehr Leistung haben (<a href="{url('ratgeber/2000-watt/')}">2000-Watt-Ratgeber</a>). Bei Ost oder West wird die Grenze seltener erreicht, zusätzliche Module bringen deshalb mehr als nach Süden. Beispiel mit 1.600 Wp aufgeständert: West {euro(os_big_w['eur'])} im Jahr, Süd {euro(os_big_s['eur'])}. Ob die Mehrkosten sich rechnen, hängt vom Preis der zusätzlichen Module ab; die Simulation berücksichtigt nur den Mehrertrag.</p>
<h2>Und ein Nordbalkon?</h2>
<p>Für Nord haben wir keine Ertragsdaten ausgewertet, deshalb nennen wir keine Zahl. Ohne direkte Sonne liefern Module nur diffuses Licht; in der Regel lohnt sich ein Balkonkraftwerk dort kaum. Prüfe eher, ob das Geländer, ein Fensterbrett, die Garage oder ein Gartenplatz mit Sonne in Frage kommt.</p>
<h2>So gehst du vor</h2>
<ol class="steps">
<li><b>Himmelsrichtung bestimmen:</b> Kompass-App am Balkon, dann in der Tabelle die nächstliegende Zeile wählen.</li>
<li><b>Schatten prüfen:</b> Er kostet oft mehr als die Ausrichtung (<a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Verschattung</a>).</li>
<li><b>Neigung wählen:</b> Bei Ost und West lieber flach ankippen als senkrecht hängen lassen (<a href="{url('ratgeber/balkonkraftwerk-halterung/')}">Halterung</a>).</li>
<li><b>Für deine Stadt nachrechnen:</b> Im {more(url('rechner/'), 'Ertragsrechner')} wählst du Ausrichtung, Neigung und Verbrauch frei.</li>
</ol>
<p>Ob sich das Ganze insgesamt für dich lohnt, zeigt der Ratgeber <a href="{url('ratgeber/lohnt-sich-balkonkraftwerk/')}">Lohnt sich ein Balkonkraftwerk?</a>.</p>
<p class="note">Stand November 2026. Modellrechnung auf Basis von PVGIS-Daten, Standardlastprofil und den genannten Annahmen; keine Garantie.</p>""",
        },
        {
            "slug": "balkonkraftwerk-halterung",
            "title": "Balkonkraftwerk Halterung und Montage: Geländer, Boden oder Wand?",
            "desc": "Welche Halterung passt zu deinem Balkon? Geländer, Aufständerung oder Wand im Vergleich, mit Ertrag je Neigung aus unseren Daten und einer Sicherheits-Checkliste gegen Absturz und Wind.",
            "html": f"""
<p class="lead">Die Halterung entscheidet über Ertrag und Sicherheit: Ein Modul am Geländer wirkt bei Sturm wie ein Segel, und die Neigung bestimmt, wie viel Strom du bekommst. Hier siehst du die gängigen Montagearten und was sie kosten.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Nimm nur Halterungen, deren Hersteller sie für dein Geländer (Form, Querschnitt) und deine Modulgröße freigegeben hat.</li>
<li>Senkrecht am Geländer bringt etwa {fmt(rel('S90'))} % des Ertrags bei optimaler Süd-Neigung von 35°, aufgeständert sind es 100 %.</li>
<li>Montiere nie so, dass Module herabfallen können. Für Schäden haftest du, auch wenn die Versicherung zahlt, nur bei regelkonformer Montage.</li></ul></div>
<h2>Die drei gängigen Montagearten</h2>
<ul>
<li><b>Geländerhalterung:</b> Klemmen oder Haken am Balkongeländer. Am häufigsten, weil sie ohne Bohren auskommt. Die Module hängen meist senkrecht oder lassen sich je nach System ankippen.</li>
<li><b>Aufständerung am Boden oder auf dem Flachdach:</b> Ein Gestell stellt das Modul im optimalen Winkel auf. Es braucht Fläche und muss gegen Wegwehen beschwert oder verschraubt werden.</li>
<li><b>Wandmontage:</b> Befestigung an der Fassade. Sie erfordert meist Bohrungen und damit bei Miete die Zustimmung des Vermieters und bei Eigentum den Beschluss der Gemeinschaft (<a href="{url('ratgeber/balkonkraftwerk-mieter/')}">Ratgeber Mieter</a>).</li>
</ul>
<h2>Was die Neigung am Ertrag ändert</h2>
<p>Alle Werte: {C.SET_WP} Wp, Süd, Durchschnitt aus {len(cy)} Städten, {fmt(V)} kWh Verbrauch, {C.STROMPREIS_CT} ct/kWh, ohne Verschattung (Stundensimulation).</p>
<div class="scroll"><table><thead><tr><th></th><th class=num>Neigung</th><th class=num>Ertrag</th><th class=num>Rel.</th><th class=num>Ersparnis/Jahr</th></tr></thead><tbody>{mount_rows}</tbody></table></div>
<p>Senkrecht am Geländer verlierst du im Jahr spürbar Ertrag, bekommst aber im Winter mehr (<a href="{url('ratgeber/balkonkraftwerk-winter/')}">Winter-Ratgeber</a>) und bist im Sommer weniger von der 800-W-Grenze gekappt. Alle Neigungen und Himmelsrichtungen findest du in <a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>.</p>
<h2>Sicherheit: Absturz, Wind, Schnee</h2>
<p>Module wiegen meist rund 20–25 kg pro Stück. Gefährlicher als das Gewicht ist die Windlast: Ein Modul am Geländer wirkt wie ein Segel, bei Sturm entstehen Kräfte weit über dem Eigengewicht. Die Verbraucherzentralen weisen darauf hin, dass Balkonkraftwerke gegen Absturz sowie Wind- und Schneelasten gesichert sein müssen. Konkret:</p>
<ol>
<li>Prüfe, ob das Geländer die zusätzliche Last trägt. Bei Glas-, Holz- oder dünnen Geländern frag den Hersteller oder einen Fachbetrieb.</li>
<li>Nimm eine Halterung mit Herstellerfreigabe für deinen Geländerquerschnitt und die Modulgröße. Zusätzliche Löcher oder Eigenbauten ohne Freigabe sind kein Ersatz.</li>
<li>Sichere die Module zusätzlich mit einem Seil oder einer Kette gegen Herabfallen, wenn der Hersteller das vorsieht.</li>
<li>Prüfe die Schrauben nach den ersten Stürmen und danach regelmäßig, etwa im Frühjahr und Herbst.</li>
<li>Sind Fußwege oder Nachbarbalkone unter dir, sei besonders streng: Ein herabfallendes Modul kann Menschen verletzen.</li>
<li>Bei hohen Etagen, schwierigen Geländern oder Zweifel: Lass die Montage von einem Fachbetrieb machen.</li>
</ol>
<p>Zur Haftung: Die Privathaftpflicht zahlt bei Schäden meist nur, wenn die Montage regelkonform war. Was du bei Hausrat und Haftpflicht prüfen solltest, steht im <a href="{url('ratgeber/balkonkraftwerk-versicherung/')}">Versicherungs-Ratgeber</a>.</p>
<h2>Checkliste vor der Bestellung</h2>
<ul>
<li>Geländerform (rund, eckig, Glas, Holz) und Querschnitt gemessen.</li>
<li>Halterung und Modulmaße passen zusammen und sind vom Hersteller freigegeben.</li>
<li>Kein Schatten auf den Modulen, vor allem mittags (<a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Verschattung</a>).</li>
<li>Vermieter oder Eigentümergemeinschaft gefragt, besonders bei Bohrungen (<a href="{url('vermieter-antrag/')}">Antrag-Generator</a>).</li>
<li>Wechselrichter und Kabel liegen geschützt und nicht in Gehwegen oder Türöffnungen.</li>
<li>Weitere Punkte: <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Kauf-Checkliste</a>.</li>
</ul>
<p class="note">Stand November 2026. Keine Statik- oder Rechtsberatung; maßgeblich sind die Montageanleitung des Herstellers und die Hinweise der <a href="https://www.verbraucherzentrale.de" rel="noopener">Verbraucherzentralen</a>. Die Tabelle ist eine Modellrechnung, keine Messung.</p>""",
        },
        {
            "slug": "balkonkraftwerk-glossar",
            "title": "Balkonkraftwerk-Glossar: Wp, VA, MaStR und mehr einfach erklärt",
            "desc": "Was bedeuten Wp, kWh, VA, MaStR, Eigenverbrauch und Wieland-Steckdose? Die wichtigsten Begriffe rund ums Balkonkraftwerk kurz erklärt, mit Zahlen aus unseren Ertragsdaten.",
            "html": f"""
<p class="lead">Beim Balkonkraftwerk stolperst du schnell über Abkürzungen. Hier steht kurz und ohne Fachchinesisch, was sie bedeuten und warum sie für deine Kaufentscheidung wichtig sind.</p>
<div class="box"><h2>Die drei wichtigsten Zahlen</h2><ul>
<li><b>Wp</b> beschreibt die Leistung der Module (maximal 2.000 Wp erlaubt).</li>
<li><b>VA / W</b> beschreibt, wie viel der Wechselrichter einspeist (maximal 800).</li>
<li><b>kWh</b> ist der Strom, den du über das Jahr erzeugst und bezahlst.</li></ul></div>
<h2>Leistung und Energie</h2>
<dl>
<dt>Wp (Watt-Peak)</dt><dd>Höchstleistung eines Moduls unter Laborbedingungen. Zwei Module mit je 450 Wp sind ein 900-Wp-Set. Im Alltag erreichst du diesen Wert fast nie, weil Sonnenstand, Temperatur und Wolken abweichen.</dd>
<dt>W und VA (Watt, Voltampere)</dt><dd>Bei Wechselrichtern praktisch dasselbe. Das Gesetz begrenzt die Einspeisung auf 800 VA (§ 8 Abs. 5a EEG). Mehr Modulleistung ist erlaubt, der Überschuss geht an sonnigen Mittagen verloren („Kappung“). Ein {C.SET_WP}-Wp-Set verliert dadurch im deutschen Schnitt nur {fmt(s35['clipped'])} kWh im Jahr, ein 2.000-Wp-Set nach Süden dagegen {fmt(big[2000]['S35']['clipped'])} kWh.</dd>
<dt>kWh (Kilowattstunde)</dt><dd>Die Einheit auf deiner Stromrechnung. Ein {C.SET_WP}-Wp-Set erzeugt im deutschen Schnitt bei Süd und 35° etwa {fmt(s35['pv'])} kWh im Jahr; bei {C.STROMPREIS_CT} ct/kWh sind das, soweit du den Strom selbst nutzt, {euro(s35['eur'])} Ersparnis.</dd>
<dt>Spezifischer Ertrag (kWh/kWp)</dt><dd>Jahresertrag pro installiertem Kilowatt-Peak. Damit lassen sich Standorte und Ausrichtungen fair vergleichen, egal wie groß das Set ist. Die <a href="{url('staedte/')}">Städteübersicht</a> zeigt ihn für {len(cy)} Städte.</dd>
</dl>
<h2>Nutzung des Stroms</h2>
<dl>
<dt>Eigenverbrauch</dt><dd>Der Anteil des Solarstroms, den du direkt im Haushalt nutzt. Nur dieser Anteil spart Geld. Bei {C.SET_WP} Wp und {fmt(V)} kWh Jahresverbrauch sind es in unserer Simulation {fmt(s35['used'] / s35['pv'] * 100)} %.</dd>
<dt>Einspeisung</dt><dd>Strom, den du nicht selbst verbrauchst, fließt ins öffentliche Netz. Eine Vergütung gibt es bei Steckersolargeräten in der Regel nicht; rechne ihn nicht als Einnahme.</dd>
<dt>Grundlast</dt><dd>Der Strom, den dein Haushalt rund um die Uhr zieht (Kühlschrank, Router, Standby). Sie bestimmt, wie viel Solarstrom du auch ohne Speicher sofort verbrauchst.</dd>
<dt>Speicher</dt><dd>Eine Batterie, die Mittagsüberschuss für den Abend aufhebt. Rechnet sich meist nur bei hohem Abendverbrauch; Details im <a href="{url('ratgeber/speicher-lohnt-sich/')}">Speicher-Ratgeber</a> und im <a href="{url('speicher-rechner/')}">Speicher-Rechner</a>.</dd>
<dt>Amortisation</dt><dd>Die Zeit, bis die jährliche Ersparnis den Kaufpreis eingespielt hat. Bei {euro(C.SET_PREIS_EUR)} Kaufpreis und {euro(s35['eur'])} Ersparnis sind es rund {fmt(C.SET_PREIS_EUR / s35['eur'], 1)} Jahre.</dd>
</dl>
<h2>Technik</h2>
<dl>
<dt>Wechselrichter</dt><dd>Wandelt den Gleichstrom der Module in netzüblichen Wechselstrom um. Er begrenzt die Einspeisung auf 800 VA.</dd>
<dt>Mikrowechselrichter</dt><dd>Kleiner Wechselrichter, der hinter den Modulen hängt. Typisch für Balkonkraftwerke.</dd>
<dt>Steckersolargerät</dt><dd>Der amtliche Begriff für das Balkonkraftwerk: Module plus Wechselrichter, die du per Stecker anschließt.</dd>
<dt>Schuko-Stecker</dt><dd>Der normale Haushaltsstecker. Nach DIN VDE V 0126-95 vorgesehen bis 960 Wp Modulleistung.</dd>
<dt>Wieland-Steckdose</dt><dd>Spezielle Einspeisesteckdose, die ein Elektriker setzt. Nötig für mehr Modulleistung und bei manchen Förderprogrammen. Mehr im <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Kauf-Ratgeber</a>.</dd>
<dt>Neigung und Azimut</dt><dd>Neigung ist der Winkel der Module zur Waagerechten (90° = senkrecht am Geländer), Azimut die Himmelsrichtung. Beides entscheidet über den Ertrag, siehe <a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>.</dd>
<dt>Verschattung</dt><dd>Schatten von Bäumen, Balkonen oder Nachbarhäusern. Schon teilweiser Schatten kann den Ertrag deutlich senken, siehe <a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Verschattung</a>.</dd>
</dl>
<h2>Recht und Behörden</h2>
<dl>
<dt>MaStR (Marktstammdatenregister)</dt><dd>Das Register der Bundesnetzagentur. Dort trägst du dein Gerät innerhalb eines Monats nach Inbetriebnahme ein. Mehr im <a href="{url('ratgeber/balkonkraftwerk-anmelden/')}">Anmelde-Ratgeber</a>.</dd>
<dt>Netzbetreiber und Messstellenbetreiber</dt><dd>Der Netzbetreiber verwaltet das Stromnetz vor Ort, der Messstellenbetreiber den Zähler. Beide müssen dich für ein Balkonkraftwerk nicht mehr gesondert anmelden lassen.</dd>
<dt>Ferraris-Zähler</dt><dd>Der alte Zähler mit drehender Scheibe. Er darf bei Einspeisung vorübergehend rückwärts laufen, bis er getauscht wird.</dd>
<dt>Solarpaket I</dt><dd>Das Gesetzespaket, das die Regeln für Balkonkraftwerke seit 2024 vereinfacht hat (800 VA, vereinfachte Anmeldung, Duldung alter Zähler).</dd>
<dt>Privilegierung</dt><dd>Steckersolargeräte gehören seit Oktober 2024 zu den „privilegierten“ Maßnahmen: Mieter und Wohnungseigentümer haben Anspruch auf Erlaubnis. Mehr im <a href="{url('ratgeber/balkonkraftwerk-mieter/')}">Mieter-Ratgeber</a>.</dd>
</dl>
<p>Willst du wissen, was das alles für deinen Standort bedeutet? Im {more(url('rechner/'), 'Rechner')} stellst du Ausrichtung, Leistung und Verbrauch selbst ein.</p>
<p class="note">Stand: Oktober 2026. Begriffserklärungen ohne Rechts- oder Elektrikerberatung.</p>""",
        },
        {
            "slug": "balkonkraftwerk-steuer",
            "title": "Balkonkraftwerk und Steuer: 0 % Mehrwertsteuer, Einkommensteuer, Finanzamt",
            "desc": "Zahlt man Mehrwertsteuer auf ein Balkonkraftwerk? Muss man den Strom versteuern oder das Finanzamt informieren? Kurz und klar erklärt, mit Rechenbeispiel aus unseren Ertragsdaten.",
            "html": f"""
<p class="lead">Beim Balkonkraftwerk kommt die Steuer meist gar nicht vor: Du zahlst beim Kauf keine Mehrwertsteuer, der gesparte Strom ist steuerfrei, und beim Finanzamt musst du dich in aller Regel nicht melden.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li><b>Kauf:</b> Für Photovoltaik-Anlagen gilt seit 2023 der Umsatzsteuersatz 0 % (§ 12 Abs. 3 UStG). Auf der Rechnung steht der Nettopreis „zzgl. 0 % USt“.</li>
<li><b>Betrieb:</b> Einnahmen aus kleinen Photovoltaik-Anlagen sind einkommensteuerfrei (§ 3 Nr. 72 EStG). Der Strom, den du selbst nutzt, ist ohnehin keine Einnahme.</li>
<li><b>Anmeldung:</b> Ins Marktstammdatenregister musst du das Gerät eintragen, beim Finanzamt in der Regel nicht.</li></ul></div>
<h2>Mehrwertsteuer beim Kauf</h2>
<p>Seit dem 1. Januar 2023 ist die Lieferung und Installation von Photovoltaik-Anlagen und zugehörigen Speichern umsatzsteuerfrei im Sinn des Nullsteuersatzes: Händler stellen 0 % statt 19 % in Rechnung. Das gilt auch für Balkonkraftwerke. Die Preise, die du in Shops siehst, sind deshalb schon die Endpreise.</p>
<ul>
<li><b>Prüfe die Rechnung:</b> Es sollte „0 %“ stehen, nicht 19 %. Bewahre sie auf, auch für Garantie, Förderantrag und Versicherung.</li>
<li><b>Speicher:</b> Auch ein Speicher, der mit der Anlage geliefert wird, fällt unter die Regel.</li>
<li><b>Gebrauchte Geräte von Privat:</b> Hier fällt ohnehin keine Umsatzsteuer an, wenn der Verkäufer kein Unternehmer ist.</li>
</ul>
<p>Zum Vergleich: Würde die Mehrwertsteuer noch gelten, wäre ein {euro(C.SET_PREIS_EUR)}-Set rund {euro(C.SET_PREIS_EUR * 0.19)} teurer. Mit {euro(s35['eur'])} Ersparnis pro Jahr (Süd, 35°) entspricht das etwa {fmt(C.SET_PREIS_EUR * 0.19 / s35['eur'], 1)} Jahren zusätzlicher Amortisation.</p>
<h2>Einkommensteuer: Strom ist steuerfrei</h2>
<p>Den Strom, den du selbst verbrauchst, musst du nicht versteuern: Du sparst Stromkosten, aber du hast keine Einnahmen. Aber auch wenn du Strom ins Netz einspeist und dafür eine Vergütung bekommst, sind Einnahmen aus Photovoltaik-Anlagen dieser Größe nach § 3 Nr. 72 EStG steuerfrei. Ein Balkonkraftwerk liegt mit höchstens 2.000 Wp weit unter den Grenzen der Regelung.</p>
<ul>
<li>Du musst <b>keine Anlage N/EÜR oder Gewinnermittlung</b> abgeben, wenn du nur steuerfreie Einnahmen hast.</li>
<li>Eine <b>Gewerbeanmeldung</b> ist für ein privates Balkonkraftwerk nicht nötig.</li>
<li>Rechne nicht mit einer Vergütung: Die {fmt(s35['pv'] - s35['used'])} kWh, die du bei {C.SET_WP} Wp im Schnitt nicht selbst nutzt, fließen meist unbezahlt ins Netz. Wie viel du selbst verbrauchst, zeigt der <a href="{url('rechner/')}">Rechner</a>.</li>
</ul>
<h2>Muss ich das Finanzamt informieren?</h2>
<p>Bei kleinen, steuerbefreiten Photovoltaik-Anlagen verzichtet die Finanzverwaltung auf den Fragebogen zur steuerlichen Erfassung. Du musst dein Balkonkraftwerk also in der Regel nicht beim Finanzamt melden. Sicherheitshalber gilt: Hast du zusätzlich eine größere Anlage oder gewerbliche Einnahmen, lass dich von einer Steuerberatung oder dem Finanzamt beraten.</p>
<h2>Was du trotzdem melden musst</h2>
<ol>
<li><b>Marktstammdatenregister:</b> Eintragung innerhalb eines Monats nach Inbetriebnahme, kostenlos und in wenigen Minuten erledigt. Schritt für Schritt: <a href="{url('ratgeber/balkonkraftwerk-anmelden/')}">Balkonkraftwerk anmelden</a>.</li>
<li><b>Vermieter oder Eigentümergemeinschaft:</b> Keine Steuerfrage, aber Pflicht vor der Montage: <a href="{url('ratgeber/balkonkraftwerk-mieter/')}">Balkonkraftwerk als Mieter</a>.</li>
<li><b>Förderprogramme:</b> Ein Zuschuss ist steuerlich meist unkritisch, hat aber eigene Bedingungen: <a href="{url('ratgeber/balkonkraftwerk-foerderung/')}">Förderung</a>.</li>
</ol>
<h2>Weiter planen</h2>
<p>Die Steuer ändert die Rechnung kaum, wichtiger sind Ausrichtung, Verschattung und dein Verbrauch. Die Rechnung zur Amortisation findest du im Ratgeber <a href="{url('ratgeber/lohnt-sich-balkonkraftwerk/')}">Lohnt sich ein Balkonkraftwerk?</a>; vor dem Kauf hilft die <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Checkliste</a>.</p>
<p class="note">Stand: November 2026. Keine Steuerberatung. Rechtsgrundlagen: § 12 Abs. 3 UStG und § 3 Nr. 72 EStG auf <a href="https://www.gesetze-im-internet.de" rel="noopener">gesetze-im-internet.de</a>; Hinweise des <a href="https://www.bundesfinanzministerium.de" rel="noopener">Bundesfinanzministeriums</a> zu Photovoltaikanlagen. Maßgeblich sind der aktuelle Gesetzeswortlaut und die Auskunft deines Finanzamts.</p>""",
        },
        {
            "slug": "wie-viel-strom-balkonkraftwerk",
            "title": "Wie viel Strom erzeugt ein Balkonkraftwerk? kWh pro Tag, Monat und Jahr",
            "desc": f"Ein Balkonkraftwerk mit {C.SET_WP} Wp erzeugt in Deutschland rund {fmt(n['S35'] * KWP)} kWh pro Jahr. Hier siehst du den Ertrag pro Monat und Tag, nach Leistung und Montage, berechnet aus PVGIS-Daten von {len(cy)} Städten.",
            "html": f"""
<p class="lead">Ein Balkonkraftwerk mit {C.SET_WP} Wp erzeugt in Deutschland im Schnitt rund {fmt(n['S35'] * KWP)} kWh pro Jahr, wenn es nach Süden schräg aufgeständert ist, und rund {fmt(n['S90'] * KWP)} kWh, wenn es senkrecht am Geländer hängt. Im Juni sind das im Mittel etwa {fmt(st_day_jun, 1)} kWh pro Tag, im Dezember nur etwa {fmt(st_day_dec, 1)} kWh.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Jahresertrag ({C.SET_WP} Wp, Süd, ohne Schatten): {fmt(n['S35'] * KWP)} kWh bei 35°, {fmt(n['S90'] * KWP)} kWh bei 90°. Das entspricht etwa {fmt(n['S35'])} kWh pro installiertem kWp.</li>
<li>Von Mai bis August entstehen bei 35° rund {fmt(st_sum / (n['S35'] * KWP) * 100)} % der Jahresmenge, im Dezember nur rund {fmt(nm['S35'][11] / sum(nm['S35']) * 100, 1)} %.</li>
<li>Mehr Module bringen nicht beliebig mehr Strom ins Haus: Der Wechselrichter begrenzt die Einspeisung auf 800 VA, und du nutzt nur, was du gleichzeitig verbrauchst.</li></ul></div>
<h2>Ertrag pro Monat und pro Tag</h2>
<p>Durchschnitt aus {len(cy)} deutschen Städten für ein Set mit {C.SET_WP} Wp, Ausrichtung Süd, ohne Verschattung. Ein einzelner Tag schwankt stark: An bewölkten Wintertagen kommt nur ein Bruchteil des Durchschnitts zusammen, an klaren Sommertagen deutlich mehr.</p>
<div class="scroll"><table><thead><tr><th rowspan=2>Monat</th><th class=num colspan=2>35° aufgeständert</th><th class=num colspan=2>90° Geländer</th></tr><tr><th class=num>kWh/Monat</th><th class=num>kWh/Tag</th><th class=num>kWh/Monat</th><th class=num>kWh/Tag</th></tr></thead><tbody>{st_rows}</tbody></table></div>
<p>Auffällig: Im Dezember bringt die senkrechte Montage mit {fmt(st_day_dec90, 1)} kWh pro Tag {'mehr als' if st_day_dec90 > st_day_dec else 'etwa so viel wie'} die schräge, weil die tief stehende Sonne fast frontal auf die Module trifft. Mehr dazu: {more(url('ratgeber/balkonkraftwerk-winter/'), 'Balkonkraftwerk im Winter')}</p>
<h2>Ertrag nach Leistung</h2>
<p>Modulleistung (Wp) und Wechselrichterleistung sind zwei verschiedene Werte. Die Module können mehr liefern, als der Wechselrichter einspeisen darf; ab 800 VA wird gekappt. Die Tabelle zeigt für Süd, ohne Schatten, was die Module theoretisch erzeugen und was nach der Begrenzung tatsächlich ins Hausnetz gelangt (Simulation mit Standardlastprofil, <a href="{url('methodik/')}">Methodik</a>).</p>
<div class="scroll"><table><thead><tr><th rowspan=2>Modulleistung</th><th class=num colspan=2>35° aufgeständert</th><th class=num colspan=2>90° Geländer</th></tr><tr><th class=num>Module</th><th class=num>nach Wechselrichter</th><th class=num>Module</th><th class=num>nach Wechselrichter</th></tr></thead><tbody>{st_wp_rows}</tbody></table></div>
<p>Je steiler die Montage, desto flacher die Leistungsspitze und desto weniger wird gekappt. Ob sich mehr Module lohnen, steht im Ratgeber <a href="{url('ratgeber/2000-watt/')}">2.000-Watt-Balkonkraftwerk</a>; 600 gegen 800 Wp vergleicht <a href="{url('ratgeber/600-oder-800-watt-balkonkraftwerk/')}">600 oder 800 Watt?</a></p>
<h2>Erzeugt ist nicht gespart</h2>
<p>Für deine Stromrechnung zählt nur der Strom, den du selbst verbrauchst. Beim {C.SET_WP}-Wp-Set sind das bei Süd, 35° und {fmt(V)} kWh Jahresverbrauch etwa {fmt(st_s35['used'])} kWh von {fmt(st_s35['pv'])} kWh Erzeugung ({fmt(st_s35['used'] / st_s35['pv'] * 100)} %). Das spart bei {C.STROMPREIS_CT} ct/kWh rund {euro(st_s35['eur'])} pro Jahr. Zur Einordnung: Ein Kühlschrank braucht je nach Alter grob {st_fridge} kWh im Jahr. Wie sich das für dich rechnet: <a href="{url('ratgeber/lohnt-sich-balkonkraftwerk/')}">Lohnt sich ein Balkonkraftwerk?</a></p>
<h2>Was den Ertrag verändert</h2>
<ul>
<li><b>Ausrichtung und Neigung:</b> Ost oder West senkrecht liefert nur etwa {fmt(n['W90'] / n['S35'] * 100)} % eines Süd-Moduls bei 35° (<a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>).</li>
<li><b>Standort:</b> Zwischen dem sonnenreichsten ({best}) und dem sonnenärmsten ({worst}) Ort liegen bei Süd, 35° rund {fmt((cy[best]['y']['S35'] / cy[worst]['y']['S35'] - 1) * 100)} %. Werte für deine Stadt: {more(url('staedte/'), 'Stadt auswählen')}</li>
<li><b>Verschattung:</b> Schon teilweiser Schatten senkt den Ertrag deutlich (<a href="{url('ratgeber/balkonkraftwerk-verschattung/')}">Verschattung</a>).</li>
<li><b>Wetter und Alterung:</b> Einzelne Jahre weichen vom langjährigen Mittel ab; Module verlieren mit der Zeit langsam an Leistung. Die Werte hier sind Modellwerte, keine Garantie.</li>
</ul>
<h2>So prüfst du deinen eigenen Ertrag</h2>
<ol>
<li>Lies den Ertrag am Wechselrichter, in der Hersteller-App oder an einer Zwischensteckdose mit Messfunktion ab und notiere den Stand an einem festen Tag im Monat.</li>
<li>Vergleiche den Monatswert mit der Tabelle oben. Rechne dazu um: Deine Wp geteilt durch {C.SET_WP}, mal Tabellenwert.</li>
<li>Liegt der Wert dauerhaft deutlich darunter, prüfe Schatten, Ausrichtung und Anschluss.</li>
</ol>
<p>Mit deinen eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}.</p>
<p class="note">Stand November 2026. Modellwerte aus PVGIS-Strahlungsdaten (Europäische Kommission) und Stundensimulation; Durchschnitt über {len(cy)} Städte, ohne Verschattung. Der Ertrag einzelner Tage und Jahre weicht davon ab.</p>""",
        },
        {
            "slug": "eigenverbrauch-balkonkraftwerk-erhoehen",
            "title": "Eigenverbrauch beim Balkonkraftwerk erhöhen: 7 Tipps mit Rechenbeispiel",
            "desc": f"Wie nutzt du mehr von deinem Solarstrom selbst? Waschmaschine tagsüber, Grundlast, Ausrichtung, Speicher: Was es bringt, berechnet mit Stundensimulation und Standardlastprofil.",
            "html": f"""
<p class="lead">Ein Balkonkraftwerk spart nur den Strom, den du gleichzeitig verbrauchst. Im Beispiel ({C.SET_WP} Wp, Süd, 35°, {fmt(V)} kWh Verbrauch) sind das {fmt(ev_runs[0]['used'] / ev_runs[0]['pv'] * 100)} % der Erzeugung. Wer {fmt(ev_shifts[2])} kWh Abendverbrauch in die Mittagsstunden verlegt, kommt auf {fmt(ev_runs[ev_shifts[2]]['used'] / ev_runs[ev_shifts[2]]['pv'] * 100)} % und spart rund {euro(ev_runs[ev_shifts[2]]['eur'] - ev_runs[0]['eur'])} mehr pro Jahr.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Der Strom vom Balkon ist am wertvollsten, wenn du ihn selbst nutzt: Er ersetzt Strom zum vollen Preis ({C.STROMPREIS_CT} ct/kWh). Was ins Netz geht, wird in der Praxis nicht vergütet.</li>
<li>Der größte Hebel ohne Kosten: Verbrauch in die Mittagsstunden legen (Waschen, Spülen, Trocknen, Staubsaugen, Laden).</li>
<li>Ein Speicher erhöht den Eigenverbrauch am stärksten, bringt im Beispiel aber nur etwa {euro(ev_sp_extra)} pro Jahr mehr und kostet {euro(C.SPEICHER_PREIS_EUR)} (<a href="{url('ratgeber/speicher-lohnt-sich/')}">Speicher-Ratgeber</a>).</li></ul></div>
<h2>Warum Eigenverbrauch zählt</h2>
<p>Die Sonne scheint, wenn du bei der Arbeit bist; dein Verbrauch ist abends am höchsten. Ein Teil des Solarstroms trifft deshalb auf keinen Verbraucher und fließt ins Netz. Dazu kommt die 800-W-Grenze des Wechselrichters bei Mittagsspitzen. Wie viel du tatsächlich selbst nutzt, hängt vom Jahresverbrauch ab (Süd, 35°, {C.SET_WP} Wp, Standardlastprofil H25):</p>
<div class="scroll"><table><thead><tr><th>Jahresverbrauch</th><th class=num>Eigenverbrauchsanteil</th><th class=num>Eigennutzung pro Jahr</th></tr></thead><tbody>{ev_cons_rows}</tbody></table></div>
<p>Haushalte mit hohem Verbrauch, Homeoffice oder Dauerlasten nutzen mehr. Wie sich das auf die Amortisation auswirkt: {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')}</p>
<h2>Tipp 1: Große Verbraucher tagsüber laufen lassen</h2>
<p>Waschmaschine, Spülmaschine und Trockner brauchen viel Strom auf einmal und lassen sich meist verschieben. Die Tabelle zeigt, was es bringt, wenn du einen Teil des Abendverbrauchs (18–23 Uhr) auf die Zeit von 11 bis 15 Uhr verlegst:</p>
<div class="scroll"><table><thead><tr><th>Szenario</th><th class=num>Eigennutzung</th><th class=num>Anteil</th><th class=num>Ersparnis/Jahr</th><th class=num>Mehr als vorher</th></tr></thead><tbody>{ev_rows}</tbody></table></div>
<p>Das ist eine Modellrechnung: Wie viel Verbrauch du wirklich verschieben kannst, weißt nur du. Wichtig ist das Wetter. Starten die Geräte an einem bewölkten Tag, bringt das Verschieben wenig; Zeitvorwahl und Smart-Home-Steckdosen helfen nur an sonnigen Tagen. Wer zu Hause arbeitet, profitiert ohnehin ({more(url('ratgeber/balkonkraftwerk-homeoffice/'), 'Balkonkraftwerk im Homeoffice')}). Auch ein E-Auto oder eine Wärmepumpe verändert die Rechnung ({more(url('ratgeber/balkonkraftwerk-e-auto-waermepumpe/'), 'Balkonkraftwerk mit E-Auto oder Wärmepumpe')}).</p>
<h2>Tipp 2: Grundlast nutzen, nicht versuchen zu senken</h2>
<p>Router, Kühlschrank, Gefrierschrank, Standby-Geräte: Diese Dauerlast läuft rund um die Uhr und nimmt tagsüber automatisch Solarstrom ab. Unnötige Verbraucher abzuschalten spart trotzdem Geld, aber nur den Strom, den du ohnehin zum vollen Preis bezahlen würdest. Beides hilft, es ist kein Widerspruch.</p>
<h2>Tipp 3: Montage nach deinem Tagesablauf wählen</h2>
<p>Eine Westausrichtung liefert mehr am Nachmittag und Abend, wenn du eher zu Hause bist, Ost mehr am Vormittag. Süd liefert vor allem um die Mittagszeit. Eine flachere Leistungskurve passt oft besser zu einem Alltag, in dem tagsüber wenig läuft. Zahlen für alle Himmelsrichtungen: {more(url('ratgeber/balkonkraftwerk-ohne-suedbalkon/'), 'Balkonkraftwerk ohne Südbalkon')}</p>
<h2>Tipp 4: Nicht zu viele Module für zu wenig Verbrauch</h2>
<p>Mehr Module erzeugen mehr Strom, aber nicht mehr nutzbaren Strom, wenn tagsüber wenig läuft. Bei kleinem Verbrauch reicht oft ein Set mit 600 bis {fmt(C.SET_WP)} Wp (<a href="{url('ratgeber/600-oder-800-watt-balkonkraftwerk/')}">600 oder 800 Watt?</a>, <a href="{url('ratgeber/balkonkraftwerk-single-paar-familie/')}">nach Haushaltsgröße</a>). Ab wann sich mehr lohnt: {more(url('ratgeber/2000-watt/'), '2.000-Watt-Balkonkraftwerk')}</p>
<h2>Tipp 5: Schatten vermeiden</h2>
<p>Verschattete Module liefern weniger, genau zu den Zeiten, in denen du den Strom am besten nutzen könntest. Mehr dazu und ein Prüfschema: {more(url('ratgeber/balkonkraftwerk-verschattung/'), 'Verschattung')}</p>
<h2>Tipp 6: Messen, wo der Strom hingeht</h2>
<p>Eine Zwischensteckdose mit Messfunktion zeigt, welche Geräte viel verbrauchen und wann sie laufen. Die Ablesung am Wechselrichter oder in der Hersteller-App zeigt dir, wann viel Solarstrom entsteht. Beides zusammen verrät dir, welche Verbraucher du verschieben solltest. Eine Messung vor dem Kauf eines Speichers spart oft die Investition.</p>
<h2>Tipp 7: Speicher nur nach Rechnung</h2>
<p>Ein Speicher hebt den Eigenverbrauch deutlich: Im Beispiel von {fmt(ev_runs[0]['used'] / ev_runs[0]['pv'] * 100)} % auf {fmt(ev_sp['used'] / ev_sp['pv'] * 100)} % mit 2 kWh Kapazität. Das sind {euro(ev_sp_extra)} pro Jahr mehr, bei {euro(C.SPEICHER_PREIS_EUR)} Aufpreis. Die Verschiebung des Verbrauchs ist deutlich günstiger. Mit deinen Zahlen rechnest du im {more(url('speicher-rechner/'), 'Speicher-Rechner')}.</p>
<p>Alle Szenarien kannst du im {more(url('rechner/'), 'Ertragsrechner')} mit deinem Verbrauch nachstellen.</p>
<p class="note">Stand November 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Die Verschiebe-Szenarien verlegen den Verbrauch rechnerisch von 18–23 Uhr gleichmäßig auf 11–15 Uhr; echte Haushalte und Wetter weichen davon ab.</p>""",
        },
        {
            "slug": "600-oder-800-watt-balkonkraftwerk",
            "title": "600 oder 800 Watt Balkonkraftwerk? Welche Leistung sich lohnt",
            "desc": "Wie viel Strom und Geld bringen 400, 600, 800, 1.200 oder 1.600 Wp Modulleistung wirklich? Vergleich nach Jahresverbrauch und Montage, berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">Mehr Modulleistung erzeugt mehr Strom, aber nicht proportional mehr Ersparnis. Im Beispiel ({fmt(V)} kWh Verbrauch, Süd, 35°) bringen 800 Wp statt 600 Wp rund {euro(pw_gain)} mehr pro Jahr. Verdoppelst du von 800 auf 1.600 Wp, kommen nur {euro(pw_gain_big)} dazu, weil der Wechselrichter bei 800 VA deckelt und tagsüber oft weniger verbraucht wird.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Wechselrichterleistung (VA, am Netz) und Modulleistung (Wp) sind zwei Werte. Die Einspeisung ist auf 800 VA begrenzt, die Module dürfen mehr haben.</li>
<li>Der Sprung von 600 auf 800 Wp lohnt sich fast immer, wenn der Preisunterschied klein ist: bei Süd, 35° und {fmt(V)} kWh bringt er {euro(pw_gain)} pro Jahr, bei senkrechter Montage {euro(pw_gain90)}, bei nur {fmt(1500)} kWh Verbrauch (35°) {euro(pw_gain_small)}.</li>
<li>Über 800 Wp hinaus flacht der Nutzen schnell ab. Zusätzliche Module lohnen eher bei hohem Tagesverbrauch oder Ost-West-Montage (<a href="{url('ratgeber/2000-watt/')}">2.000-Watt-Ratgeber</a>).</li></ul></div>
<h2>Was „600 Watt“ und „800 Watt“ bedeuten</h2>
<p>Viele Angebote heißen „600-W-“ oder „800-W-Balkonkraftwerk“ und meinen mal die Modulleistung, mal den Wechselrichter. Für den Ertrag zählt beides: Die <b>Module</b> (Wp) bestimmen, wie viel Strom entsteht. Der <b>Wechselrichter</b> (VA) bestimmt, wie viel davon gleichzeitig ins Hausnetz darf. Details zu den Begriffen: <a href="{url('ratgeber/balkonkraftwerk-glossar/')}">Glossar</a>. Die Tabellen rechnen mit einem 800-VA-Wechselrichter und verschiedenen Modulleistungen; einen kleineren Wechselrichter bildet die Simulation nicht ab.</p>
<h2>Ersparnis nach Modulleistung und Verbrauch (Süd, 35°)</h2>
<p>Selbst genutzter Strom pro Jahr und Ersparnis bei {C.STROMPREIS_CT} ct/kWh, Durchschnittsstandort:</p>
<div class="scroll"><table><thead><tr><th>Modulleistung</th><th class=num>{fmt(pw_cons[0])} kWh/Jahr</th><th class=num>{fmt(pw_cons[1])} kWh/Jahr</th><th class=num>{fmt(pw_cons[2])} kWh/Jahr</th></tr></thead><tbody>{pw_rows}</tbody></table></div>
<h2>Dasselbe bei senkrechter Montage am Geländer (90°)</h2>
<p>Senkrechte Module erreichen die Leistungsspitze seltener. Deshalb lohnt sich mehr Modulleistung hier stärker als bei 35°:</p>
<div class="scroll"><table><thead><tr><th>Modulleistung</th><th class=num>{fmt(pw_cons[0])} kWh/Jahr</th><th class=num>{fmt(pw_cons[1])} kWh/Jahr</th><th class=num>{fmt(pw_cons[2])} kWh/Jahr</th></tr></thead><tbody>{pw_rows90}</tbody></table></div>
<h2>Wo der Wechselrichter kappt</h2>
<p>Bei {fmt(V)} kWh Jahresverbrauch (Süd, 35°):</p>
<div class="scroll"><table><thead><tr><th>Modulleistung</th><th class=num>Erzeugt (nach Wechselrichter)</th><th class=num>Abgeregelt</th><th class=num>Selbst genutzt</th></tr></thead><tbody>{pw_clip_rows}</tbody></table></div>
<p>„Abgeregelt“ ist der Strom, der wegen der 800-VA-Grenze oder fehlenden Verbrauchs verloren geht. Er steigt bei großen Modulflächen deutlich.</p>
<h2>Welche Leistung passt zu dir?</h2>
<ul>
<li><b>Kleiner Verbrauch (unter 2.000 kWh) oder Singlehaushalt:</b> 600 bis 800 Wp reichen. Mehr erzeugt vor allem Strom, den du tagsüber nicht brauchst.</li>
<li><b>Durchschnittshaushalt (um {fmt(V)} kWh):</b> 800 bis {fmt(C.SET_WP)} Wp sind meist die beste Mischung aus Preis und Ertrag. Sets gibt es oft zum fast gleichen Preis wie 600-Wp-Sets.</li>
<li><b>Hoher Tagesverbrauch (Homeoffice, Wärmepumpe, E-Auto laden):</b> Mehr Module können sich lohnen. Rechne es im <a href="{url('rechner/')}">Ertragsrechner</a> mit deinen Werten nach.</li>
<li><b>Geländer, Ost oder West:</b> Mehr Modulleistung gleicht den schwächeren Ertrag teilweise aus. Zahlen: <a href="{url('ratgeber/balkonkraftwerk-ohne-suedbalkon/')}">Ohne Südbalkon</a>.</li>
</ul>
<p>Prüfe vor dem Kauf die Grenze von {C.SET_WP} Wp für den Schuko-Anschluss und die Checkliste im Ratgeber <a href="{url('ratgeber/balkonkraftwerk-kaufen/')}">Balkonkraftwerk kaufen</a>. Ob sich der Aufpreis rechnet, zeigt <a href="{url('ratgeber/lohnt-sich-balkonkraftwerk/')}">Lohnt sich ein Balkonkraftwerk?</a></p>
<p class="note">Stand November 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25, 800-VA-Wechselrichter und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Einzelne Haushalte und Standorte weichen ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-single-paar-familie",
            "title": "Balkonkraftwerk für Single, Paar oder Familie: Was bringt es bei deinem Verbrauch?",
            "desc": "Wie viel spart ein Balkonkraftwerk bei 1.000 bis 4.500 kWh Jahresverbrauch? Eigenverbrauch, Ersparnis und Amortisation für Singlehaushalt, Paar und Familie, berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">Der Jahresverbrauch entscheidet, wie viel vom Solarstrom du selbst nutzt. Ein {C.SET_WP}-Wp-Set (Süd, 35°) spart bei {fmt(1000)} kWh Verbrauch rund {euro(hh_small['eur'])} im Jahr, bei {fmt(4500)} kWh rund {euro(hh_big['eur'])}. Es rechnet sich in beiden Fällen, bei großem Verbrauch aber deutlich schneller.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Bei kleinem Verbrauch nutzt du einen kleineren Anteil der Erzeugung selbst ({fmt(hh_small['used'] / hh_small['pv'] * 100)} % bei {fmt(1000)} kWh, {fmt(hh_big['used'] / hh_big['pv'] * 100)} % bei {fmt(4500)} kWh). Der Rest geht ins Netz und wird in der Praxis nicht vergütet.</li>
<li>Für Singlehaushalte reichen meist 600 bis {fmt(C.SET_WP)} Wp; mehr Module bringen kaum zusätzliche Ersparnis.</li>
<li>Bei großem Verbrauch (Familie, Homeoffice, Wärmepumpe) lohnen sich mehr Module eher.</li>
<li>Deinen echten Jahresverbrauch findest du auf der Stromabrechnung. Die Tabellen sind Szenarien, keine Aussage über „typische“ Haushalte.</li></ul></div>
<h2>Ersparnis nach Jahresverbrauch</h2>
<p>Set mit {C.SET_WP} Wp für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung:</p>
<div class="scroll"><table><thead><tr><th>Jahresverbrauch</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Anteil am Verbrauch</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{hh_rows}</tbody></table></div>
<p>„Anteil am Verbrauch“ zeigt, wie viel deines Strombedarfs das Balkonkraftwerk deckt. Bei kleinem Verbrauch ist das prozentual viel, in Euro aber wenig, weil insgesamt wenig Strom da ist, den du ersetzen kannst.</p>
<h2>Welche Leistung passt zu welchem Haushalt?</h2>
<p>Ersparnis pro Jahr bei verschiedener Modulleistung (800-VA-Wechselrichter, Süd, 35°):</p>
<div class="scroll"><table><thead><tr><th>Jahresverbrauch</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th><th class=num>1.200 Wp</th></tr></thead><tbody>{hh_wp_rows}</tbody></table></div>
<p>Je kleiner der Verbrauch, desto geringer der Gewinn durch mehr Module. Ausführlich: {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Singlehaushalt</h2>
<p>Wer tagsüber außer Haus ist, hat mittags oft nur Kühlschrank und Standby als Grundlast. Dann gehen große Teile der Erzeugung ins Netz. Hilfreich: Waschmaschine, Spülmaschine oder Trockner auf die Mittagsstunden legen (<a href="{url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/')}">Eigenverbrauch erhöhen</a>) und bei Homeoffice mit höherem Tagesverbrauch rechnen. Ein Speicher lohnt bei kleinem Verbrauch meist nicht (<a href="{url('ratgeber/speicher-lohnt-sich/')}">Speicher-Ratgeber</a>).</p>
<h2>Paar oder kleiner Haushalt</h2>
<p>Im mittleren Bereich ({fmt(2500)} kWh) ist ein {C.SET_WP}-Wp-Set meist die ausgewogene Wahl: {euro(hh[(2500, C.SET_WP)]['eur'])} Ersparnis, Amortisation nach rund {fmt(amort(hh[(2500, C.SET_WP)]), 1)} Jahren.</p>
<h2>Familie, Homeoffice, Wärmepumpe</h2>
<p>Bei {fmt(4500)} kWh läuft tagsüber mehr gleichzeitig, der Eigenverbrauchsanteil steigt auf {fmt(hh_big['used'] / hh_big['pv'] * 100)} %. Zum Homeoffice im Detail: <a href="{url('ratgeber/balkonkraftwerk-homeoffice/')}">Balkonkraftwerk im Homeoffice</a>. Hier können zusätzliche Module sinnvoll sein; Voraussetzungen und Grenzen stehen im <a href="{url('ratgeber/2000-watt/')}">2.000-Watt-Ratgeber</a>. Mehr als 800 VA darf der Wechselrichter nicht einspeisen. Tagsüber zu Hause, etwa im Ruhestand: <a href="{url('ratgeber/balkonkraftwerk-rentner-tagsueber-zuhause/')}">Balkonkraftwerk für Rentner</a>.</p>
<h2>So rechnest du für dich</h2>
<ol>
<li>Jahresverbrauch von deiner Stromabrechnung ablesen.</li>
<li>Ausrichtung und Neigung deines Balkons wählen (<a href="{url('ratgeber/ausrichtung-neigung/')}">Ausrichtung und Neigung</a>).</li>
<li>Werte im {more(url('rechner/'), 'Ertragsrechner')} eintragen und den Standort deiner Stadt wählen.</li>
<li>Grundsätzlich prüfen: <a href="{url('ratgeber/lohnt-sich-balkonkraftwerk/')}">Lohnt sich ein Balkonkraftwerk?</a></li>
</ol>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 (skaliert auf den jeweiligen Jahresverbrauch) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Haushalte weichen vom Standardprofil ab; tagsüber abwesende Haushalte erreichen eher niedrigere Eigenverbrauchswerte.</p>""",
        },
        {
            "slug": "balkonkraftwerk-homeoffice",
            "title": "Balkonkraftwerk im Homeoffice: Wie viel Mehrersparnis bringt Arbeiten zu Hause?",
            "desc": "Wer tagsüber zu Hause arbeitet, nutzt mehr Solarstrom selbst. Ersparnis, Eigenverbrauch und Amortisation bei 0, 3 und 5 Tagen Homeoffice, berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">Tagsüber zu Hause zu arbeiten passt gut zu einem Balkonkraftwerk: Rechner, Monitor und Licht laufen genau dann, wenn die Sonne scheint. Im Modell (Set mit {C.SET_WP} Wp, Süd, 35°) spart ein Haushalt mit 5 Tagen Homeoffice rund {euro(ho_gain5)} mehr pro Jahr als ohne, bei 3 Tagen etwa {euro(ho_gain3)}.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Der Eigenverbrauchsanteil steigt von {fmt(ho[0][0]['used'] / ho[0][0]['pv'] * 100)} % (ohne Homeoffice) auf {fmt(ho[5][0]['used'] / ho[5][0]['pv'] * 100)} % (5 Tage Homeoffice).</li>
<li>Die Mehrersparnis ist begrenzt, weil ein Arbeitsplatz nur wenig Strom braucht: Im Modell sind das {fmt(ho_extra5)} kWh zusätzlich pro Jahr.</li>
<li>Der Vorteil liegt vor allem darin, dass mittags nicht mehr nur Kühlschrank und Standby laufen. Mehr Module lohnen sich dadurch etwas eher, aber nicht automatisch.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Basis ist ein Haushalt mit {fmt(V)} kWh Jahresverbrauch nach dem Standardlastprofil H25. An Homeoffice-Tagen kommen von 9 bis 17 Uhr zusätzlich 150 W Dauerlast dazu (Laptop oder PC, Monitor, Licht, Ladegeräte). Das ist ein bewusst einfaches Modell: Feiertage, Urlaub und Krankheitstage sind nicht abgezogen, und wer heizt oder ein starkes Arbeitsgerät nutzt, liegt höher. Ein Arbeitszimmer mit Heizlüfter oder Klimagerät ist nicht eingerechnet. Wer ohnehin tagsüber zu Hause ist, etwa im Ruhestand: {more(url('ratgeber/balkonkraftwerk-rentner-tagsueber-zuhause/'), 'Balkonkraftwerk für Rentner und Menschen, die tagsüber zu Hause sind')}</p>
<h2>Ersparnis nach Homeoffice-Tagen</h2>
<p>Set mit {C.SET_WP} Wp für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung:</p>
<div class="scroll"><table><thead><tr><th>Szenario</th><th class=num>Gesamtverbrauch</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{ho_rows}</tbody></table></div>
<p>Die zusätzliche Ersparnis ist kein Riesensprung, aber sie kommt fast ohne eigenes Zutun: Du musst nichts verschieben, der Arbeitsplatz läuft ohnehin am Tag.</p>
<h2>Lohnen sich mehr Module im Homeoffice?</h2>
<p>Ersparnis pro Jahr bei verschiedener Modulleistung (800-VA-Wechselrichter, Süd, 35°):</p>
<div class="scroll"><table><thead><tr><th>Szenario</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th><th class=num>1.200 Wp</th><th class=num>1.600 Wp</th></tr></thead><tbody>{ho_wp_rows}</tbody></table></div>
<p>Auch mit Homeoffice bringt der Sprung über {C.SET_WP} Wp wenig, solange tagsüber nur ein Arbeitsplatz läuft. Mehr Details zur Leistung: {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Geländer oder West: passt das zum Arbeitstag?</h2>
<p>Bei senkrechter Montage am Geländer (Süd, 90°) sparst du im Modell mit 5 Tagen Homeoffice {euro(ho_o90['eur'])} pro Jahr, bei Westausrichtung (35°) {euro(ho_w35['eur'])}. Eine Westausrichtung verschiebt den Ertrag in den Nachmittag, wenn Homeoffice meist noch läuft und nach Feierabend gekocht wird. Zahlen für alle Ausrichtungen: {more(url('ratgeber/balkonkraftwerk-ohne-suedbalkon/'), 'Balkonkraftwerk ohne Südbalkon')}</p>
<h2>Praktische Tipps für den Arbeitstag</h2>
<ul>
<li><b>Mittags größere Verbraucher starten:</b> Waschmaschine oder Spülmaschine in der Mittagspause laufen lassen, am besten an sonnigen Tagen (<a href="{url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/')}">Eigenverbrauch erhöhen</a>).</li>
<li><b>Steckdosenleiste mit Schalter</b> für den Arbeitsplatz verhindert Standby-Verbrauch nach Feierabend. Das spart unabhängig vom Balkonkraftwerk.</li>
<li><b>Nicht überdimensionieren:</b> Ein Speicher oder deutlich mehr Module rechnen sich mit Homeoffice allein meist nicht (<a href="{url('ratgeber/speicher-lohnt-sich/')}">Speicher-Ratgeber</a>).</li>
</ul>
<p>Ob sich ein Balkonkraftwerk insgesamt für dich lohnt, siehst du im {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')} Mit E-Auto oder Wärmepumpe: {more(url('ratgeber/balkonkraftwerk-e-auto-waermepumpe/'), 'E-Auto und Wärmepumpe')}. Mit eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}, Haushaltsgrößen im Vergleich: <a href="{url('ratgeber/balkonkraftwerk-single-paar-familie/')}">Single, Paar oder Familie</a>.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 plus pauschaler Homeoffice-Last (150 W, 9–17 Uhr) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Haushalte und Arbeitsplätze weichen davon ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-e-auto-waermepumpe",
            "title": "Balkonkraftwerk mit E-Auto oder Wärmepumpe: Was bringt es wirklich?",
            "desc": "Ein Balkonkraftwerk kann kein Auto laden und keine Wärmepumpe versorgen, spart aber trotzdem. Ersparnis und Eigenverbrauch je nach Ladezeit und Heizlast, berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">E-Auto oder Wärmepumpe machen einen Haushalt zum Großverbraucher, aber ein Balkonkraftwerk liefert höchstens 800 W. Es deckt also nur einen kleinen Teil davon. Im Modell (Set mit {C.SET_WP} Wp, Süd, 35°) steigt die Ersparnis durch ein E-Auto um bis zu {euro(ev_best['eur'] - ev0['eur'])} pro Jahr, wenn du mittags zu Hause lädst; beim Laden nachts sind es nur {euro(ev_night['eur'] - ev0['eur'])}.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Das Balkonkraftwerk lädt das Auto nicht gezielt: Der Strom fließt ins Hausnetz und senkt zeitgleich den Bezug aus dem Netz. Das Auto ist nur ein zusätzlicher Verbraucher; mehr als 800 W liefert das Balkonkraftwerk nie.</li>
<li>Entscheidend ist die Ladezeit: Nachts und abends liefert das Balkonkraftwerk nichts; tagsüber geladener Strom lässt den Eigenverbrauchsanteil steigen.</li>
<li>Bei der Wärmepumpe fällt der Verbrauch im Winter an, wenn Balkonkraftwerke wenig liefern. Die Ersparnis liegt im Modell trotzdem etwas höher als ohne, weil die Pumpe auch im Sommer und tagsüber läuft. Ob der Balkonstrom sie erreicht, hängt von deinem Stromzähler ab.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Basis ist ein Haushalt mit {fmt(V)} kWh nach dem Standardlastprofil H25. Dazu kommen ein E-Auto mit {fmt(EV_KWH)} kWh pro Jahr (etwa 10.000 km bei 20 kWh/100 km) bzw. eine Wärmepumpe mit {fmt(WP_KWH)} kWh pro Jahr. Beide sind vereinfachte Modelle: Das Auto wird gleichmäßig in dem genannten Zeitfenster geladen, die Wärmepumpe läuft gleichmäßig rund um die Uhr, mit Monatsanteilen nach Heizbedarf (im Winter etwa {fmt(wp_share_winter)} % des Jahres in Nov–Feb). Gerechnet wird mit {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung. Wallbox- oder Wärmepumpentarife sind nicht eingerechnet: Haben sie einen günstigeren Preis, spart Solarstrom entsprechend weniger.</p>
<h2>E-Auto: Wann du lädst, entscheidet</h2>
<p>Ohne E-Auto sparst du im Modell {euro(ev0['eur'])} pro Jahr ({fmt(ev0['used'] / ev0['pv'] * 100)} % der Erzeugung genutzt). Mit {fmt(EV_KWH)} kWh Autostrom:</p>
<div class="scroll"><table><thead><tr><th>Ladezeit</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{ev_rows2}</tbody></table></div>
<p>Wer abends oder nachts lädt, hat nichts vom Balkonkraftwerk. Wer werktags mittags lädt, nutzt deutlich mehr der Erzeugung selbst. Der Gesamtverbrauch liegt in den Szenarien bei etwa {fmt(ev_tot)} kWh pro Jahr. Auch im besten Fall bleibt die Ersparnis überschaubar: Ein {C.SET_WP}-Wp-Set erzeugt im Jahr nur etwa {fmt(ev0['pv'])} kWh und damit einen Bruchteil des Autostroms. Wer ein E-Auto überwiegend mit eigenem Strom laden will, braucht dafür eine deutlich größere PV-Anlage; das ist kein Balkonkraftwerk mehr.</p>
<h2>Wärmepumpe: Meist im Winter, wenn wenig Sonne scheint</h2>
<p>Die Wärmepumpe braucht den meisten Strom im Winter, wenn das Balkonkraftwerk am wenigsten liefert. Weil sie rund um die Uhr läuft, nimmt sie aber auch im Frühling und Herbst Solarstrom ab. Mit {fmt(WP_KWH)} kWh Wärmepumpenstrom (Gesamtverbrauch rund {fmt(wp_tot)} kWh):</p>
<div class="scroll"><table><thead><tr><th>Montage</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{wp_rows}</tbody></table></div>
<p>Zum Vergleich: Ohne Wärmepumpe liegt die Ersparnis bei {euro(ev0['eur'])}. Senkrechte Module am Geländer nutzen einen größeren Anteil ihres Stroms, erzeugen im Jahr aber weniger; in Euro liegt Süd 35° vorn. Mehr zum Winter: {more(url('ratgeber/balkonkraftwerk-winter/'), 'Winterertrag')}</p>
<div class="box"><h2>Achtung: Zähler und Stromkreis prüfen</h2>
<p>Viele Wärmepumpen hängen an einem eigenen Zähler (Sondertarif) und fest an einem eigenen Stromkreis. Ein Balkonkraftwerk speist in den Stromkreis der Steckdose ein. Strom für Verbraucher hinter einem anderen Zähler liefert es nicht. Frag vor dem Kauf deinen Netzbetreiber oder einen Elektriker, ob das für dich zutrifft. Wie Zähler und Anmeldung zusammenhängen, steht im {more(url('ratgeber/balkonkraftwerk-anmelden/'), 'Anmelde-Ratgeber')}.</p></div>
<h2>Lohnt sich ein Balkonkraftwerk trotzdem?</h2>
<ul>
<li><b>Ja, aber als Zusatz:</b> Das Set rechnet sich wegen des restlichen Haushaltsverbrauchs auch ohne E-Auto oder Wärmepumpe ({more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')}).</li>
<li><b>Tagsüber laden, wenn möglich:</b> Im Homeoffice oder am Wochenende geladener Strom erhöht die Ersparnis; abends und nachts bringt das Balkonkraftwerk beim Laden nichts.</li>
<li><b>Mehr Module oder Speicher:</b> Die Einspeisung ist auf 800 W begrenzt. Ein Speicher verschiebt Strom in den Abend, der Aufpreis rechnet sich aber selten ({more(url('ratgeber/speicher-lohnt-sich/'), 'Speicher-Ratgeber')}).</li></ul>
<p>Mehr Strom für dein Zuhause erzeugst du mit einer größeren PV-Anlage; das Balkonkraftwerk ist dafür der Einstieg. Eigenverbrauch steigern: {more(url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/'), 'Eigenverbrauch erhöhen')}. Mit eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 plus pauschaler Zusatzlast ({fmt(EV_KWH)} kWh Auto bzw. {fmt(WP_KWH)} kWh Wärmepumpe mit vereinfachtem Zeitprofil) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Verbräuche weichen deutlich ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-rentner-tagsueber-zuhause",
            "title": "Balkonkraftwerk für Rentner und Menschen, die tagsüber zu Hause sind",
            "desc": "Wer tagsüber zu Hause ist, nutzt mehr Solarstrom selbst. Ersparnis, Eigenverbrauch und Amortisation je nach Tagesrhythmus (außer Haus, zu Hause, Nachtschicht), berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">Ein Balkonkraftwerk liefert seinen Strom mittags, und wer dann zu Hause ist, nutzt ihn selbst. Bei gleichem Jahresverbrauch von {fmt(RT_KWH)} kWh spart ein Haushalt, der tagsüber zu Hause ist, im Modell {euro(rt['home']['eur'])} pro Jahr, einer mit Nachtschicht {euro(rt['night']['eur'])} und einer, der werktags außer Haus ist, {euro(rt['away']['eur'])}.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Wer tagsüber zu Hause ist, nutzt {fmt(rt['home']['used'] / rt['home']['pv'] * 100)} % des Solarstroms selbst; bei Abwesenheit sind es {fmt(rt['away']['used'] / rt['away']['pv'] * 100)} %. Der Unterschied beträgt rund {euro(rt_diff)} pro Jahr.</li>
<li>Das Set mit {C.SET_WP} Wp ist für fast alle Rhythmen die richtige Größe; ein Speicher oder mehr Module rechnen sich auch tagsüber zu Hause selten.</li>
<li>Auch bei Abwesenheit lohnt sich ein Balkonkraftwerk meist noch, nur dauert die Amortisation länger.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Alle vier Haushalte verbrauchen {fmt(RT_KWH)} kWh pro Jahr; nur die Tageszeit ändert sich. Ausgangspunkt ist das Standardlastprofil H25. „Außer Haus“: werktags von 8 bis 17 Uhr nur 40 % des Standardverbrauchs (Kühlschrank, Router, Standby). „Zu Hause“: täglich von 9 bis 17 Uhr 70 % mehr als im Standardprofil (Mittagessen, Fernseher, Waschen, Licht). „Nachtschicht“: nachts von 22 bis 6 Uhr 80 % mehr, tagsüber von 9 bis 16 Uhr nur halb so viel. Anschließend wird jedes Profil auf {fmt(RT_KWH)} kWh umgerechnet. Das sind bewusst einfache Annahmen, echte Haushalte weichen ab. Gerechnet wird mit dem {C.SET_WP}-Wp-Set für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung.</p>
<h2>Ersparnis nach Tagesrhythmus</h2>
<div class="scroll"><table><thead><tr><th>Haushalt</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{rt_rows}</tbody></table></div>
<p>Der Zusammenhang ist einfach: Ein Haushalt mit Grundlast von etwa 100 bis 150 W nutzt mittags nur einen Teil der 600 bis 800 W, die das Set bei Sonne liefert. Der Rest wird ins Netz eingespeist und nicht vergütet. Läuft mittags zusätzlich Herd, Fernseher oder Waschmaschine, geht mehr in den Eigenverbrauch.</p>
<h2>Welche Ausrichtung passt zum Tagesrhythmus?</h2>
<p>Ersparnis pro Jahr bei verschiedener Montage ({C.SET_WP} Wp):</p>
<div class="scroll"><table><thead><tr><th>Haushalt</th><th class=num>Süd 35°</th><th class=num>Süd 90° (Geländer)</th><th class=num>West 35°</th><th class=num>Ost 35°</th></tr></thead><tbody>{rt_ax_rows}</tbody></table></div>
<p>In jedem Rhythmus liegt West im Modell leicht vor Ost, weil nachmittags und abends mehr Strom gebraucht wird als früh am Morgen. Der Abstand ist klein; Süd bleibt vorn, und auch Ost oder West lohnen sich. Alle Ausrichtungen im Vergleich: {more(url('ratgeber/balkonkraftwerk-ohne-suedbalkon/'), 'Balkonkraftwerk ohne Südbalkon')}</p>
<h2>Lohnen sich mehr Module, wenn man zu Hause ist?</h2>
<div class="scroll"><table><thead><tr><th>Haushalt</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th><th class=num>1.200 Wp</th><th class=num>1.600 Wp</th></tr></thead><tbody>{rt_wp_rows}</tbody></table></div>
<p>Der Wechselrichter begrenzt die Einspeisung auf 800 VA, und tagsüber verbraucht ein normaler Haushalt selten mehr als 300 bis 400 W im Schnitt. Deshalb bringt der Sprung auf mehr als {C.SET_WP} Wp auch zu Hause nur wenig zusätzliche Ersparnis. Details: {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Praktische Tipps</h2>
<ul>
<li><b>Mittags kochen und waschen:</b> Wer zu Hause ist, kann Waschmaschine, Geschirrspüler und Backofen gezielt in die sonnigen Stunden legen ({more(url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/'), 'Eigenverbrauch erhöhen')}).</li>
<li><b>Bei der Nachtschicht Geräte tagsüber laufen lassen:</b> Schläft ihr tagsüber, startet die Waschmaschine am besten per Zeitvorwahl oder vor dem Schlafen, solange die Sonne scheint.</li>
<li><b>Montage ohne Aufwand:</b> Gerade im Alter zählt Sicherheit. Wähle eine feste, einfache Halterung und lass schwere Module von einer zweiten Person montieren ({more(url('ratgeber/balkonkraftwerk-halterung/'), 'Halterung und Montage')}).</li>
<li><b>Nicht überdimensionieren:</b> Ein Speicher rechnet sich in diesem Profil meist nicht ({more(url('ratgeber/speicher-lohnt-sich/'), 'Speicher-Ratgeber')}).</li>
</ul>
<p>Ob sich ein Balkonkraftwerk bei dir insgesamt lohnt, zeigt der Ratgeber {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')} Für Arbeit zu Hause: {more(url('ratgeber/balkonkraftwerk-homeoffice/'), 'Balkonkraftwerk im Homeoffice')}. Selten genutzte Häuser: {more(url('ratgeber/balkonkraftwerk-ferienwohnung-wochenendhaus-gartenlaube/'), 'Ferienwohnung, Wochenendhaus und Gartenlaube')}. Haushaltsgrößen im Vergleich: <a href="{url('ratgeber/balkonkraftwerk-single-paar-familie/')}">Single, Paar oder Familie</a>. Mit eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 mit vereinfachten Tageszeit-Anpassungen (siehe Annahmen) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Haushalte weichen davon ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-ferienwohnung-wochenendhaus-gartenlaube",
            "title": "Balkonkraftwerk für Ferienwohnung, Wochenendhaus und Gartenlaube",
            "desc": "Lohnt sich ein Balkonkraftwerk, wenn kaum jemand da ist? Ersparnis, Eigenverbrauch und Amortisation für Gartenlaube, Wochenendhaus und Ferienwohnung, berechnet mit Stundensimulation.",
            "html": f"""
<p class="lead">Ein Balkonkraftwerk spart nur den Strom, der gleichzeitig verbraucht wird. Wo meist niemand ist, bleibt wenig übrig: Bei einem Wochenendhaus mit {fmt(900)} kWh Jahresverbrauch spart das Set im Modell {euro(sec['weekend']['eur'])} pro Jahr, bei der Gartenlaube {euro(sec['garden']['eur'])}, bei einer gut ausgelasteten Ferienwohnung {euro(sec['holiday']['eur'])}.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Entscheidend ist die Grundlast, die auch ohne Gäste läuft (Kühlschrank, Router, Standby), und wie viele Tage das Haus genutzt wird.</li>
<li>Wochenendhaus: Das {C.SET_WP}-Wp-Set amortisiert sich im Modell nach {fmt(C.SET_PREIS_EUR / sec['weekend']['eur'], 1)} Jahren, bei der Gartenlaube erst nach {fmt(C.SET_PREIS_EUR / sec['garden']['eur'], 1)} Jahren. Dort lohnt ein kleines, günstiges Set mehr.</li>
<li>Ferienwohnung: Mit hoher Auslastung im Sommer ({fmt(sec['holiday']['used'] / sec['holiday']['pv'] * 100)} % des Solarstroms genutzt) rechnet sich das Set in rund {fmt(C.SET_PREIS_EUR / sec['holiday']['eur'], 1)} Jahren.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Gerechnet wird mit dem {C.SET_WP}-Wp-Set für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung. <b>Gartenlaube:</b> gleichmäßig 40 W rund um die Uhr (Kühlschrank, Pumpe, Router), zusammen {fmt(350)} kWh. <b>Wochenendhaus:</b> 25 W Grundlast immer, dazu von Freitag 17 Uhr bis Sonntag 18 Uhr Verbrauch im Tagesverlauf des Standardlastprofils H25, zusammen {fmt(900)} kWh. <b>Ferienwohnung:</b> 40 W Grundlast, dazu H25-Verlauf mit Auslastung nach Saison (Juni bis August 90 %, April, Mai, September und Oktober 60 %, sonst 30 %), zusammen {fmt(2500)} kWh. Das sind bewusst einfache Modelle; Heizlüfter, Klimaanlage oder Boiler sind nicht eingerechnet (zur Klimaanlage: {more(url('ratgeber/balkonkraftwerk-klimaanlage-pool-pumpe/'), 'Klimaanlage und Pool-Pumpe')}).</p>
<h2>Ersparnis nach Nutzung</h2>
<div class="scroll"><table><thead><tr><th>Objekt</th><th class=num>Verbrauch/Jahr</th><th class=num>Selbst genutzt</th><th class=num>Anteil der Erzeugung</th><th class=num>Ersparnis/Jahr</th><th class=num>Amortisation</th></tr></thead><tbody>{sec_rows}</tbody></table></div>
<p>Der Rest des erzeugten Stroms geht ins Netz und wird im Normalfall nicht vergütet. Das Set liefert im Jahr rund {fmt(sec['main']['pv'])} kWh, aber ein selten genutztes Haus braucht nur einen kleinen Teil davon gleichzeitig. Bei der Gartenlaube nutzt das Modell nur {fmt(sec['garden']['used'])} kWh selbst. Mehr zum Zusammenhang von Erzeugung und Verbrauch: {more(url('ratgeber/wie-viel-strom-balkonkraftwerk/'), 'Wie viel Strom erzeugt ein Balkonkraftwerk?')}</p>
<h2>Kleineres Set oder volle Größe?</h2>
<p>Ersparnis pro Jahr nach Modulleistung. Der Wechselrichter begrenzt die Einspeisung ohnehin auf 800 VA, die Grundlast liegt bei unter 100 W:</p>
<div class="scroll"><table><thead><tr><th>Objekt</th><th class=num>300 Wp</th><th class=num>450 Wp</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th></tr></thead><tbody>{sec_wp_rows}</tbody></table></div>
<p>Bei der Gartenlaube bringen zusätzliche Module kaum mehr Ersparnis, weil schon das kleine Set die Grundlast deckt. Beim Wochenendhaus und der Ferienwohnung steigt die Ersparnis mit der Leistung deutlich, wenn auch langsamer als der Preis. Rechne den Preis des Sets gegen die Ersparnis in dieser Tabelle. Wie Leistung und Ertrag zusammenhängen: {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Ausrichtung</h2>
<div class="scroll"><table><thead><tr><th>Objekt</th><th class=num>Süd 35°</th><th class=num>Süd 90° (Geländer)</th><th class=num>West 35°</th><th class=num>Ost 35°</th></tr></thead><tbody>{sec_ax_rows}</tbody></table></div>
<p>Wer vor allem im Sommer da ist, verliert mit steilen Modulen am Geländer etwas mehr, weil die Sonne dann hoch steht. Alle Ausrichtungen im Vergleich: {more(url('ratgeber/balkonkraftwerk-ohne-suedbalkon/'), 'Balkonkraftwerk ohne Südbalkon')}</p>
<h2>Worauf du achten musst</h2>
<ul>
<li><b>Netzanschluss nötig:</b> Ein normaler Balkonkraftwerk-Wechselrichter schaltet sich ohne Netz ab. Eine Gartenlaube ohne Stromanschluss braucht eine Inselanlage mit Akku, das ist ein anderes Produkt.</li>
<li><b>Anmeldung gilt auch am Zweitwohnsitz:</b> Das Gerät muss am Standort angemeldet werden, an dem es betrieben wird. Das Vorgehen steht im {more(url('ratgeber/balkonkraftwerk-anmelden/'), 'Anmelde-Ratgeber')}.</li>
<li><b>Ferienwohnung zur Miete oder in einer Eigentümergemeinschaft:</b> Montage am Balkon oder an der Fassade kann die Zustimmung von Vermieter oder Eigentümergemeinschaft erfordern ({more(url('ratgeber/balkonkraftwerk-mieter/'), 'Balkonkraftwerk als Mieter')}).</li>
<li><b>Sicher montieren, wenn niemand da ist:</b> Wind und Sturm treffen ein unbeaufsichtigtes Haus genauso. Prüfe die Halterung vor der Saison ({more(url('ratgeber/balkonkraftwerk-halterung/'), 'Halterung und Montage')}) und die {more(url('ratgeber/balkonkraftwerk-versicherung/'), 'Versicherung')}.</li>
<li><b>Gäste nutzen den Strom mit:</b> Bei einer Ferienwohnung liegt die Stromrechnung meist beim Vermieter. Wer Strom pauschal oder per Zähler abrechnet, sollte das vorher klären.</li>
</ul>
<p>Eine ehrliche Einordnung: Bei der Gartenlaube dauert die Amortisation lang, beim Wochenendhaus ist sie noch vertretbar. Eine Ferienwohnung mit Sommerauslastung rechnet sich im Modell wie eine Hauptwohnung. Ob es bei deiner Hauptwohnung klappt: {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')} Mit eigenen Werten rechnest du im {more(url('rechner/'), 'Ertragsrechner')}.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), vereinfachten Lastprofilen (siehe Annahmen) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Nutzung weicht davon ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-klimaanlage-pool-pumpe",
            "title": "Balkonkraftwerk für Klimaanlage und Pool-Pumpe: Lohnt sich das im Sommer?",
            "desc": f"Passt Solarstrom zu Klimagerät und Pool-Pumpe? Simulation mit {AC_KWH} kWh Klimaanlage und {POOL_KWH} kWh Pumpe: Eigenverbrauch, Ersparnis und der Unterschied zwischen Tag und Nacht.",
            "html": f"""
<p class="lead">Im Sommer scheint die Sonne am meisten, und genau dann laufen Klimagerät und Pool-Pumpe. Ob der Solarstrom dafür reicht, hängt fast nur von der Uhrzeit ab: Im Modell deckt das {C.SET_WP}-Wp-Set eine Pool-Pumpe, die mittags läuft, zu {fmt((pool_res[0][1][0]['used'] - sl0['used']) / POOL_KWH * 100)} %. Ein Klimagerät mittags schafft {fmt((ac_res[1][1][0]['used'] - sl0['used']) / AC_KWH * 100)} %, eines am späten Nachmittag {fmt((ac_res[0][1][0]['used'] - sl0['used']) / AC_KWH * 100)} %. Nachts oder abends sind es null.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Ohne Zusatzlast spart das Set im Modell {euro(sl0['eur'])} im Jahr. Mit Pumpe mittags sind es {euro(pool_noon['eur'])}, mit Klimagerät mittags {euro(ac_mid['eur'])}, am späten Nachmittag {euro(ac_day['eur'])}.</li>
<li>Läuft das Gerät nachts oder abends, bringt die Zusatzlast {euro(ac_night['eur'] - sl0['eur'])} mehr im Jahr. Dann hilft nur ein Speicher oder eine andere Laufzeit.</li>
<li>Das Set deckt schon die Grundlast des Haushalts ab. Es bleibt deshalb nur ein Teil des Solarstroms für das Zusatzgerät übrig, und die Einspeisung ist auf 800 VA gedeckelt.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Gerechnet wird mit dem {C.SET_WP}-Wp-Set für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung. Der Haushalt verbraucht {fmt(V)} kWh im Jahr nach Standardlastprofil H25. Dazu kommen zwei Zusatzlasten, jeweils {fmt(AC_KWH)} kWh im Jahr, gleichmäßig auf die angegebenen Stunden verteilt: <b>Klimagerät</b> von Juni bis August (zum Vergleich: rund 0,7 kW im Mittel über etwa 550 Betriebsstunden) und <b>Pool-Pumpe</b> von Mai bis September (rund 0,45 kW über etwa 900 Betriebsstunden). Das sind bewusst runde Beispielwerte. Wie viel dein Gerät wirklich verbraucht, steht auf dem Typenschild oder zeigt ein Strommessgerät. Wie stark ein Gerät läuft, hängt auch vom Wetter und der Dämmung ab; das bildet das Modell nicht ab.</p>
<h2>Klimaanlage: Tag oder Nacht</h2>
<div class="scroll"><table><thead><tr><th>Betrieb</th><th class=num>Zusatzlast aus dem Solarstrom</th><th class=num>Anteil der Zusatzlast</th><th class=num>Ersparnis gesamt/Jahr</th><th class=num>Mehr als ohne Klimagerät</th></tr></thead><tbody>{ac_rows}</tbody></table></div>
<p>Zum Vergleich: Ohne Zusatzlast spart das Set im selben Modell {euro(sl0['eur'])} im Jahr. Wer die Klimaanlage mittags braucht, etwa im Homeoffice, nutzt davon einen kleinen bis mittleren Teil aus dem Balkonkraftwerk. Ein Schlafzimmergerät läuft dagegen, wenn die Sonne weg ist. Dann hilft nur ein Speicher, der sich bei dieser Last aber selten rechnet ({more(url('ratgeber/speicher-lohnt-sich/'), 'Speicher-Ratgeber')}).</p>
<h2>Pool-Pumpe: Laufzeit auf den Mittag legen</h2>
<div class="scroll"><table><thead><tr><th>Betrieb</th><th class=num>Zusatzlast aus dem Solarstrom</th><th class=num>Anteil der Zusatzlast</th><th class=num>Ersparnis gesamt/Jahr</th><th class=num>Mehr als ohne Pumpe</th></tr></thead><tbody>{pool_rows}</tbody></table></div>
<p>Die Pumpe ist die dankbarste Last: Sie läuft nur im Sommer, braucht wenig Leistung und die Laufzeit lässt sich meist per Zeitschaltuhr frei wählen (Mindestlaufzeit für die Wasserqualität beachten). Legst du sie auf die Mittagsstunden, kommt im Modell rund ein Drittel ihres Stroms aus dem Balkonkraftwerk; abends oder nachts ist es nichts. Das gilt auch für andere Zeitgeräte; weitere Tipps stehen im Ratgeber {more(url('ratgeber/eigenverbrauch-balkonkraftwerk-erhoehen/'), 'Eigenverbrauch erhöhen')}.</p>
<h2>Mehr Module für die Klimaanlage?</h2>
<p>Ersparnis pro Jahr nach Modulleistung, Klimagerät mit {fmt(AC_KWH)} kWh:</p>
<div class="scroll"><table><thead><tr><th>Betrieb</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th><th class=num>1.200 Wp</th><th class=num>1.600 Wp</th></tr></thead><tbody>{ac_wp_rows}</tbody></table></div>
<p>Die Einspeisung bleibt bei 800 VA gedeckelt. Mehr Module bringen im Sommer vor allem dann etwas, wenn zusätzlich zur Grundlast ein großes Gerät läuft; die 800 VA Einspeisung bleiben die Obergrenze. Wie viel das ausmacht, steht im Ratgeber {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Ausrichtung</h2>
<div class="scroll"><table><thead><tr><th>Betrieb</th><th class=num>Süd 35°</th><th class=num>Süd 90° (Geländer)</th><th class=num>West 35°</th><th class=num>Ost 35°</th></tr></thead><tbody>{ac_ax_rows}</tbody></table></div>
<p>Im Sommer steht die Sonne hoch, senkrechte Module am Geländer verlieren dann gegenüber schrägen Modulen. Eine Westausrichtung verschiebt den Ertrag in den Nachmittag, wenn das Klimagerät am meisten läuft. Mehr dazu: {more(url('ratgeber/balkonkraftwerk-ohne-suedbalkon/'), 'Balkonkraftwerk ohne Südbalkon')}</p>
<h2>Worauf du achten musst</h2>
<ul>
<li><b>Steckdose und Absicherung:</b> Ein Klimagerät zieht beim Anlaufen deutlich mehr Strom als im Dauerbetrieb. Das Balkonkraftwerk speist zusätzlich in denselben Stromkreis ein. Prüfe, dass die Leitung für beides ausgelegt ist, und lass im Zweifel eine Elektrofachkraft nachsehen ({more(url('ratgeber/balkonkraftwerk-kaufen/'), 'Balkonkraftwerk kaufen')}).</li>
<li><b>Pool-Pumpe im Außenbereich:</b> Für Steckdosen und Verlängerungskabel am Pool gelten besondere Sicherheitsregeln (Schutzbereiche, FI-Schutzschalter). Das lässt du von einer Elektrofachkraft prüfen.</li>
<li><b>Sparsames Gerät schlägt mehr Module:</b> Jede Kilowattstunde, die das Gerät weniger braucht, spart den Netzbezugspreis. Ein effizientes Klimagerät und eine drehzahlgeregelte Pumpe sind oft die bessere Investition als zusätzliche Module.</li>
<li><b>Messen statt schätzen:</b> Ein Strommessgerät zeigt, wie viel Gerät und Pumpe tatsächlich brauchen. Dann kannst du die Werte in den {more(url('rechner/'), 'Ertragsrechner')} übertragen.</li>
</ul>
<p>Ob sich ein Balkonkraftwerk bei dir grundsätzlich lohnt: {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')} Ähnliche Rechnung mit anderen Lasten: {more(url('ratgeber/balkonkraftwerk-e-auto-waermepumpe/'), 'E-Auto und Wärmepumpe')}, {more(url('ratgeber/balkonkraftwerk-homeoffice/'), 'Homeoffice')} und {more(url('ratgeber/balkonkraftwerk-ferienwohnung-wochenendhaus-gartenlaube/'), 'Ferienwohnung, Wochenendhaus und Gartenlaube')}. Im Winter: {more(url('ratgeber/balkonkraftwerk-elektroheizung-heizluefter/'), 'Elektroheizung und Heizlüfter')}.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 plus Zusatzlast (siehe Annahmen) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Geräte und Wetter weichen davon ab.</p>""",
        },
        {
            "slug": "balkonkraftwerk-elektroheizung-heizluefter",
            "title": "Balkonkraftwerk und Elektroheizung: Heizlüfter, Infrarotheizung & Co. im Winter",
            "desc": f"Kann ein Balkonkraftwerk Heizlüfter oder Infrarotheizung betreiben? Simulation mit {fmt(HZ_KWH)} kWh Heizstrom: Anteil aus Solarstrom, Ersparnis, und was Ausrichtung und Modulleistung ändern.",
            "html": f"""
<p class="lead">Eine Elektroheizung zieht schnell 1.000 bis 2.000 Watt, ein Balkonkraftwerk liefert im Dezember an einem trüben Tag kaum etwas. Trotzdem hilft es: Im Modell kommt bei einer Heizung, die tagsüber läuft, rund {fmt(hz_share(hz_day))} % des Heizstroms vom Balkon. Abends und nachts sind es {fmt(hz_share(hz_eve))} % und {fmt(hz_share(hz_night))} %. Eine Heizung ersetzt das Set nicht, es senkt nur die Rechnung etwas.</p>
<div class="box"><h2>Das Wichtigste in Kürze</h2><ul>
<li>Ohne Zusatzlast spart das {C.SET_WP}-Wp-Set im Modell {euro(sl0['eur'])} im Jahr. Mit {fmt(HZ_KWH)} kWh Heizstrom tagsüber sind es {euro(hz_day['eur'])}, abends {euro(hz_eve['eur'])}, nachts {euro(hz_night['eur'])}.</li>
<li>Der Winter ist die schwache Zeit: Von Nov bis Feb entfallen nur {fmt(hz_winter_pv)} % des Jahresertrags bei Süd 35°, bei senkrechter Montage {fmt(hz_winter_pv90)} %. Im Dezember sind es im Mittel nur {fmt(hz_dec35, 1)} kWh pro Tag (Süd 35°) bzw. {fmt(hz_dec90, 1)} kWh (Süd 90°).</li>
<li>Der Solarstrom aus dem Sommer hilft der Heizung nicht, ohne Speicher gibt es keine Verschiebung in den Winter. Mehr Modulleistung bringt im Winter am meisten.</li></ul></div>
<h2>Annahmen der Rechnung</h2>
<p>Gerechnet wird mit dem {C.SET_WP}-Wp-Set für {euro(C.SET_PREIS_EUR)}, Süd, 35°, {C.STROMPREIS_CT} ct/kWh, Durchschnitt aus {len(cy)} Städten, ohne Verschattung. Der Haushalt verbraucht {fmt(V)} kWh im Jahr nach Standardlastprofil H25. Dazu kommen {fmt(HZ_KWH)} kWh Heizstrom, gleichmäßig auf die angegebenen Stunden verteilt und nach einer groben Verteilung über die Monate (Januar 18, Februar 15, März 12, April 6, Oktober 6, November 13, Dezember 18 Teile; Mai bis September keine Heizung). Das ist ein bewusst einfaches Modell: Wie viel du wirklich heizt, hängt von Dämmung, Wetter und Raumgröße ab. Ein Heizlüfter mit 2 kW läuft kurz und oft, eine Infrarotheizung länger; im Modell wird beides zu einer gleichmäßigen Last geglättet. Wärmepumpen sind ein eigener Fall: {more(url('ratgeber/balkonkraftwerk-e-auto-waermepumpe/'), 'E-Auto und Wärmepumpe')}.</p>
<h2>Wann die Heizung läuft, entscheidet</h2>
<div class="scroll"><table><thead><tr><th>Heizzeit</th><th class=num>Heizstrom aus dem Solarstrom</th><th class=num>Anteil des Heizstroms</th><th class=num>Ersparnis gesamt/Jahr</th><th class=num>Mehr als ohne Heizung</th></tr></thead><tbody>{hz_rows}</tbody></table></div>
<p>Zum Vergleich: Ohne Heizung spart das Set im selben Modell {euro(sl0['eur'])} im Jahr. Wer tagsüber zu Hause ist, etwa im Homeoffice oder im Ruhestand, bekommt den meisten Solarstrom in die Heizung. Wer nur abends heizt, nutzt fast nur die Reststunden mit Tageslicht. Eine Speicherheizung, die nachts lädt, profitiert kaum. Für mehr Eigenverbrauch hilft sonst nur ein Speicher ({more(url('ratgeber/speicher-lohnt-sich/'), 'Speicher-Ratgeber')}).</p>
<h2>Wie viel Heizstrom?</h2>
<p>Mehrerlös gegenüber demselben Set ohne Heizung (pro Jahr), Heizung tagsüber (8–17 Uhr):</p>
<div class="scroll"><table><thead><tr><th>Heizstrom pro Jahr</th><th class=num>Süd 35°</th><th class=num>Süd 90° (Geländer)</th></tr></thead><tbody>{hz_kwh_rows}</tbody></table></div>
<p>Je mehr Strom in die Heizung geht, desto mehr Solarstrom wird gebraucht statt eingespeist, aber der Mehrerlös wächst nur bis zu einer Grenze: Im Modell ist er bei 1.500 und 3.000 kWh gleich, weil der Winterertrag dann schon vollständig verbraucht wird. Zum Heizen im Alltag ist ein Balkonkraftwerk deshalb kein Ersatz für eine größere PV-Anlage mit Speicher.</p>
<h2>Ausrichtung: senkrecht hilft im Winter, im Jahr aber nicht</h2>
<p>Ersparnis pro Jahr gesamt, mit {fmt(HZ_KWH)} kWh Heizstrom:</p>
<div class="scroll"><table><thead><tr><th>Heizzeit</th><th class=num>Süd 35°</th><th class=num>Süd 90° (Geländer)</th><th class=num>West 35°</th><th class=num>Ost 35°</th></tr></thead><tbody>{hz_ax_rows}</tbody></table></div>
<p>Im Winter steht die Sonne tief. Senkrechte Module am Geländer treffen sie fast frontal und liefern im Dezember mehr als schräge Module. Über das ganze Jahr liegt in Euro trotzdem Süd 35° vorn, weil der Sommer überwiegt. Wie sich das über das Jahr verteilt, steht im {more(url('ratgeber/balkonkraftwerk-winter/'), 'Winter-Ratgeber')}.</p>
<h2>Mehr Module für die Heizung?</h2>
<div class="scroll"><table><thead><tr><th>Heizzeit</th><th class=num>600 Wp</th><th class=num>{C.SET_WP} Wp</th><th class=num>1.200 Wp</th><th class=num>1.600 Wp</th></tr></thead><tbody>{hz_wp_rows}</tbody></table></div>
<p>Die Einspeisung bleibt bei 800 VA gedeckelt, das gilt auch hier. Mehr Module bringen im Winter etwas, weil dort wenig Sonne auf viel Fläche trifft; im Sommer wird dafür mehr gekappt. Wie das Verhältnis ausfällt: {more(url('ratgeber/600-oder-800-watt-balkonkraftwerk/'), '600 oder 800 Watt?')}</p>
<h2>Worauf du achten musst</h2>
<ul>
<li><b>Steckdose und Absicherung:</b> Eine Elektroheizung ist ein Dauerlastgerät. Das Balkonkraftwerk speist zusätzlich in denselben Stromkreis ein. Prüfe, dass Leitung und Steckdose für beides ausgelegt sind, und lass im Zweifel eine Elektrofachkraft nachsehen ({more(url('ratgeber/balkonkraftwerk-kaufen/'), 'Balkonkraftwerk kaufen')}).</li>
<li><b>Dämmung zuerst:</b> Jede Kilowattstunde, die du nicht heizen musst, spart den vollen Strompreis. Eine undichte Tür kostet mehr, als ein zusätzliches Modul im Winter bringt.</li>
<li><b>Direktstrom ist teuer:</b> Strom zum Heizen kostet im Modell {C.STROMPREIS_CT} ct pro kWh. Wer eine Wärmepumpe oder Zentralheizung nutzen kann, heizt meist günstiger; die Elektroheizung bleibt die Zusatz- oder Übergangslösung.</li>
<li><b>Messen statt schätzen:</b> Ein Strommessgerät zeigt, wie viel Heizlüfter oder Heizkörper tatsächlich brauchen. Dann rechnest du im {more(url('rechner/'), 'Ertragsrechner')} mit deinen Werten.</li>
</ul>
<p>Ob sich ein Balkonkraftwerk bei dir grundsätzlich lohnt: {more(url('ratgeber/lohnt-sich-balkonkraftwerk/'), 'Lohnt sich ein Balkonkraftwerk?')} Ähnliche Rechnungen mit anderen Lasten: {more(url('ratgeber/balkonkraftwerk-klimaanlage-pool-pumpe/'), 'Klimaanlage und Pool-Pumpe')}, {more(url('ratgeber/balkonkraftwerk-homeoffice/'), 'Homeoffice')} und {more(url('ratgeber/balkonkraftwerk-rentner-tagsueber-zuhause/'), 'tagsüber zu Hause')}.</p>
<p class="note">Stand Dezember 2026. Modellrechnung mit PVGIS-Daten (Durchschnitt über {len(cy)} Städte), Standardlastprofil H25 plus Zusatzlast (siehe Annahmen) und den Annahmen der <a href="{url('methodik/')}">Methodik</a>. Echte Geräte und Wetter weichen davon ab.</p>""",
        },
    ]


ANTRAG_TPL = """{name}
{adresse}

M|{empfaenger}
W|An die Wohnungseigentümergemeinschaft
W|vertreten durch die Verwaltung {empfaenger}

{ort}, {datum}

M|Antrag auf Erlaubnis zur Anbringung eines Steckersolargeräts (Balkonkraftwerk)
W|Antrag auf Gestattung eines Steckersolargeräts (Balkonkraftwerk) nach § 20 Abs. 2 WEG

Sehr geehrte Damen und Herren,

M|hiermit bitte ich um Ihre Erlaubnis, an meiner Wohnung {lage} ein Steckersolargerät anzubringen und zu betreiben. Nach § 554 Abs. 1 BGB kann ein Mieter verlangen, dass ihm bauliche Veränderungen erlaubt werden, die der Stromerzeugung durch Steckersolargeräte dienen.
W|als Eigentümer der Wohnung {lage} beantrage ich, mir die Anbringung und den Betrieb eines Steckersolargeräts zu gestatten und über die Art der Durchführung in der nächsten Eigentümerversammlung oder im Umlaufverfahren zu beschließen. Nach § 20 Abs. 2 WEG kann jeder Wohnungseigentümer angemessene bauliche Veränderungen verlangen, die der Stromerzeugung durch Steckersolargeräte dienen.

Geplant ist:
- Gerät: {geraet}
- Modulleistung: {wp} Wp, Wechselrichter höchstens 800 W
- Montage: {montage}
- Anschluss: {stecker}

Das Gerät wird fachgerecht montiert und im Marktstammdatenregister der Bundesnetzagentur angemeldet. Die Montage erfolgt ohne Eingriff in die Bausubstanz, soweit nicht anders vereinbart. Für Schäden durch die Anlage komme ich auf; meine Haftpflichtversicherung ist informiert. Bei {rueckbau} entferne ich die Anlage und stelle den ursprünglichen Zustand wieder her.

Datenblatt und eine Skizze der Montage füge ich bei. Für Rückfragen und Vorgaben zur Ausführung stehe ich gern zur Verfügung.

M|Ich bitte um Ihre Rückmeldung bis zum {frist}.
W|Ich bitte darum, den Antrag auf die Tagesordnung zu setzen, und um eine Rückmeldung bis zum {frist}.

Mit freundlichen Grüßen

{name}

Anlagen: Datenblatt des Geräts, Skizze der Montage"""


def antrag_page(url, icons):
    def inp(name, label, value="", placeholder=""):
        return f'<label>{label}<input name="{name}" value="{value}" placeholder="{placeholder}"></label>'

    return f"""<div class="noprint"><h1>Balkonkraftwerk: Antrag an Vermieter oder Eigentümergemeinschaft</h1>
<p class="lead">Seit dem 17. Oktober 2024 hast du als Mieter oder Wohnungseigentümer einen Anspruch auf ein Balkonkraftwerk, brauchst aber trotzdem die Zustimmung. Trag deine Daten ein, dann entsteht der Brief automatisch. Nichts davon verlässt deinen Browser.</p></div>
<div class="card noprint">
<form class="antrag grid2">
<fieldset class="lbl" style="border:0;padding:0;margin:0;grid-column:1/-1;gap:8px"><legend>Ich bin</legend>
<label class="radio"><input type="radio" name="art" value="miete" checked> Mieter und schreibe an den Vermieter</label>
<label class="radio"><input type="radio" name="art" value="weg"> Wohnungseigentümer und schreibe an die Gemeinschaft</label>
</fieldset>
{inp("name", "Dein Name", placeholder="Max Mustermann")}
{inp("adresse", "Deine Anschrift", placeholder="Musterstraße 1, 12345 Musterstadt")}
{inp("empfaenger", "Vermieter bzw. Verwaltung", placeholder="Hausverwaltung Beispiel GmbH, Beispielweg 2, 12345 Musterstadt")}
{inp("lage", "Lage der Wohnung", placeholder="im 2. OG links")}
{inp("geraet", "Gerät (Hersteller und Modell)", placeholder="z. B. 800-W-Komplettset mit 2 Modulen")}
{inp("wp", "Modulleistung (Wp)", "900")}
{inp("montage", "Montage", "mit Halterungen am Balkongeländer, ohne Bohrungen in der Fassade")}
<label>Anschluss<select name="stecker"><option>über eine vorhandene Außensteckdose (Schuko, bis 960 Wp zulässig)</option><option>über eine Einspeisesteckdose (Wieland), gesetzt durch eine Elektrofachkraft</option></select></label>
{inp("rueckbau", "Rückbau bei", "Auszug")}
{inp("ort", "Ort", placeholder="Musterstadt")}
{inp("frist", "Antwort bis", placeholder="15.11.2026")}
</form>
<div class="actions"><button class="btn btn-primary" type="button" data-print>{icons["print"]}<span> Drucken oder als PDF speichern</span></button>
<button class="btn btn-ghost" type="button" data-copy>{icons["copy"]}<span> Text kopieren</span></button></div>
</div>
<h2 class="noprint">Dein Brief</h2>
<div class="letter"></div>
<script type="text/plain" id="antrag-tpl">{ANTRAG_TPL}</script>
<section class="noprint prose">
<h2>Was du wissen solltest</h2>
<ul>
<li><b>Mieter:</b> Der Vermieter darf nur ablehnen, wenn ihm die Anlage auch unter Würdigung deiner Interessen nicht zugemutet werden kann (§ 554 BGB). Er darf Vorgaben zur Montage machen und eine Sicherheit für den Rückbau verlangen.</li>
<li><b>Eigentümer:</b> Über die Durchführung beschließt die Gemeinschaft (§ 20 WEG). Montiere erst nach dem Beschluss.</li>
<li><b>Anlagen:</b> Leg das Datenblatt und ein Foto oder eine Skizze bei; das beschleunigt die Antwort.</li>
</ul>
<p>Hintergründe im <a href="{url('ratgeber/balkonkraftwerk-mieter/')}">Ratgeber für Mieter und Eigentümer</a>.</p>
<p class="note">Muster ohne Gewähr, keine Rechtsberatung. Im Streitfall helfen Mietervereine oder die Verbraucherzentrale.</p>
</section>"""


def methodik_page(url, fmt, C):
    return f"""<h1>Methodik: So berechnen wir Ertrag und Ersparnis</h1>
<div class="prose">
<p class="lead">Alle Zahlen auf {C.SITE_NAME} entstehen aus öffentlichen Daten und einem einfachen, offen beschriebenen Modell. Hier steht, woher die Daten kommen und wo die Grenzen liegen.</p>
<h2>1. Solarertrag: PVGIS</h2>
<p>Die Erträge stammen aus <a href="https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en" rel="noopener">PVGIS 5.3</a>, dem Solarwerkzeug der Gemeinsamen Forschungsstelle der EU-Kommission. Für jede Stadt haben wir die Monats- und Jahreserträge eines fest montierten Systems mit 1 kWp abgefragt, für 5 Ausrichtungen (Süd, Südost, Südwest, Ost, West) und 8 Neigungen (0° bis 90°).</p>
<ul>
<li>Strahlungsdaten: SARAH-3 (Satellitendaten, langjähriges Mittel)</li>
<li>Systemverluste: 14 % (PVGIS-Empfehlung, enthält Kabel, Wechselrichter, Verschmutzung)</li>
<li>Koordinaten: Stadtmittelpunkt laut GeoNames</li>
<li>Keine Verschattung durch Gebäude, Bäume oder Balkone darüber</li>
</ul>
<h2>2. Stundensimulation</h2>
<p>Für Eigenverbrauch und Speicher reicht eine Jahressumme nicht. Der Rechner verteilt den Monatsertrag deiner Stadt auf die 8.760 Stunden eines Jahres. Den Tagesverlauf mit sonnigen und trüben Tagen liefert eine stündliche PVGIS-Zeitreihe (Referenzort Kassel, Jahr 2020) für dieselbe Ausrichtung und Neigung.</p>
<ul>
<li><b>Verbrauch:</b> BDEW-Standardlastprofil H25 für Haushalte (2025), skaliert auf deinen Jahresverbrauch</li>
<li><b>Einspeisegrenze:</b> höchstens 0,8 kWh pro Stunde (800 W); was darüber liegt, geht verloren</li>
<li><b>Speicher:</b> lädt mit Überschuss, auch über 800 W (DC-gekoppelt), entlädt bei Bedarf bis 800 W, Wirkungsgrad {fmt(C.ETA * 100)} % je Lade- und Entladevorgang, dazu {C.STANDBY_W} W Dauerverbrauch der Elektronik</li>
<li><b>Abschlag:</b> Ein Standardlastprofil ist der Mittelwert vieler Haushalte und viel glatter als ein einzelner Haushalt. Ohne Korrektur würde das Modell den Eigenverbrauch überschätzen. Wir ziehen deshalb {fmt(C.KALIBRIERUNG * 100)} % vom direkt genutzten Strom ab. Damit liegen die Ergebnisse im Bereich, den die Verbraucherzentrale nennt (30–60 % ohne, rund 70 % mit Speicher).</li>
</ul>
<h2>3. Ersparnis und Amortisation</h2>
<ul>
<li>Ersparnis = selbst genutzter Strom × Strompreis. Eingespeister Überschuss wird nicht vergütet.</li>
<li>Strompreis-Vorgabe: {fmt(C.STROMPREIS_CT, 1)} ct/kWh (Verivox-Durchschnitt Oktober 2026, ohne Grundgebühr)</li>
<li>Set-Preis-Vorgabe: {fmt(C.SET_PREIS_EUR)} € für {C.SET_WP} Wp, Speicher-Aufpreis {fmt(C.SPEICHER_PREIS_EUR)} € (Stiftung Warentest 2026: 700–1.000 €)</li>
<li>CO₂: {fmt(C.CO2_KG_PRO_KWH, 2).replace(',', ',')} kg pro kWh Solarstrom, der Netzstrom ersetzt (Strommix laut Umweltbundesamt, gerundet)</li>
<li>Amortisation = Anschaffungspreis ÷ Ersparnis pro Jahr, ohne Strompreissteigerung und ohne Zinsen</li>
</ul>
<h2>4. Grenzen</h2>
<p>Die Werte sind gute Richtwerte, keine Garantie. Abweichen können sie vor allem durch Verschattung, verschmutzte Module, ein besonders sonniges oder trübes Jahr, einen anderen Wechselrichter und deinen echten Tagesablauf. Wer es genau wissen will, misst nach dem ersten Jahr mit einem Steckdosen-Messgerät nach.</p>
<p>Fehler gefunden? Die Rechenwege sind offen: <a href="https://github.com/Alpaka05/balkonertrag" rel="noopener">Quellcode auf GitHub</a>.</p>
</div>"""
