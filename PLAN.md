# Ziel: 200 € pro Monat

Gestartet am 07.10.2026. Ziel: dauerhaft 200 € Einnahmen pro Monat.

## Strategie

**Balkonertrag**: eine kostenlose Website mit echten Ertragsdaten für Balkonkraftwerke in ~950 deutschen Städten
(PVGIS-Daten der EU-Kommission), dazu Rechner und Ratgeber. Geld kommt über Partnerlinks (Amazon, später
Fachhändler mit 5–8 % Provision) und später Werbung.

Warum dieses Thema:
- Hohe Suchnachfrage in Deutschland („Balkonkraftwerk Ertrag [Stadt]“, „lohnt sich“, „anmelden“, „Speicher“).
- Teure Produkte (300–1.500 €): Eine Provision bringt 10–60 €, für 200 € reichen also ~10 Verkäufe im Monat.
- Echte, ortsgenaue Daten statt Textwüste: Jede Stadtseite hat eigene Messwerte. Das können Konkurrenten mit Fließtext nicht.
- Komplett statisch, kostet 0 € Betrieb (GitHub Pages).

Rechnung: ~15.000 Besucher/Monat × 3 % Klick auf Partnerlink × 5 % Kaufquote × 40 € Provision ≈ 900 €. Selbst bei
einem Viertel davon ist das Ziel erreicht. Realistische Zeit bis dahin: 4–9 Monate (Google braucht Zeit).

## Was nur du machen kannst (einmalig, zusammen ca. 30 Minuten)

1. **Impressum-Daten** in `scripts/config.py` → `IMPRESSUM` eintragen (Name, Anschrift, E-Mail). Pflicht, sobald Partnerlinks aktiv sind.
2. **Amazon PartnerNet** anmelden (partnernet.amazon.de), den Tag (z. B. `balkonertrag-21`) in `config.py` → `AMAZON_TAG` eintragen.
   Danach `python3 scripts/build.py` und pushen, oder einfach mir Bescheid geben.
3. **Google Search Console**: Eigentum der Seite bestätigen und `sitemap.xml` einreichen. Beschleunigt die Indexierung enorm.
4. Optional: **eigene Domain** (z. B. balkonertrag.de, ~10 €/Jahr). Wirkt seriöser und rankt besser als github.io.

Ich kann diese Schritte nicht für dich erledigen: Sie brauchen deine Identität, Bank-/Steuerdaten oder Zahlungen.

## Fortschritt

| Datum | Stand |
|---|---|
| 24.12.2026 | Neuer Ratgeber „Balkonkraftwerk und Elektroheizung: Heizlüfter, Infrarotheizung & Co.“ (1.500 kWh Heizstrom in der Heizperiode, vier Heizzeiten, Menge, Ausrichtung, Modulleistung; nur Simulation mit offengelegten Annahmen, ehrliches Ergebnis: Anteil Solarstrom gering); verlinkt aus Klimaanlage-Ratgeber |
| 21.12.2026 | Neuer Ratgeber „Balkonkraftwerk für Klimaanlage und Pool-Pumpe“ (je 400 kWh Zusatzlast im Sommer, Laufzeit mittags/nachmittags/nachts, Modulleistung, Ausrichtung; nur Simulation mit offengelegten Annahmen, Sicherheitshinweise ohne Rechtsaussagen); verlinkt aus Ferienwohnungs-Ratgeber |
| 17.12.2026 | Neuer Ratgeber „Balkonkraftwerk für Ferienwohnung, Wochenendhaus und Gartenlaube“ (Grundlast + Nutzungstage, Ersparnis, Eigenverbrauch, Amortisation, Modulleistung 300–900 Wp, Ausrichtung; nur Simulation mit offengelegten Annahmen, Hinweise Netzanschluss/Anmeldung/Eigentümer); verlinkt aus Rentner-Ratgeber |
| 14.12.2026 | Neuer Ratgeber „Balkonkraftwerk für Rentner und Menschen, die tagsüber zu Hause sind“ (gleicher Jahresverbrauch, vier Tagesrhythmen: außer Haus, Standard, zu Hause, Nachtschicht; Ersparnis, Eigenverbrauch, Amortisation, Ausrichtung, Modulleistung; nur Simulation mit offengelegten Annahmen); verlinkt aus Homeoffice und Single/Paar/Familie |
| 10.12.2026 | Neuer Ratgeber „Balkonkraftwerk mit E-Auto oder Wärmepumpe“ (2.000 kWh Auto nach Ladezeit, 3.000 kWh Wärmepumpe nach Montage; nur Simulation, Hinweis auf Zähler/Stromkreis ohne Rechtsaussagen); verlinkt aus Homeoffice und Single/Paar/Familie |
| 07.12.2026 | Neuer Ratgeber „Balkonkraftwerk im Homeoffice“ (angepasstes Lastprofil: H25 + 150 W an 0/3/5 Homeoffice-Tagen, Ersparnis, Eigenverbrauch, Amortisation, Modulleistung, Montage; nur Simulation); verlinkt aus „Eigenverbrauch erhöhen“ und „Single, Paar, Familie“ |
| 03.12.2026 | Neuer Ratgeber „Balkonkraftwerk für Single, Paar oder Familie“ (Ersparnis, Eigenverbrauchsanteil und Amortisation bei 1.000–4.500 kWh, Modulleistung je Verbrauch; nur Simulation); verlinkt aus „Lohnt sich“ und „Eigenverbrauch erhöhen“. Primärquellen (gesetze-im-internet.de) weiter gesperrt |
| 30.11.2026 | Neuer Ratgeber „600 oder 800 Watt Balkonkraftwerk?“ (Ersparnis nach Modulleistung 400–1.600 Wp × Verbrauch, Süd 35° und 90°, Abregelung; nur Simulation, keine externen Fakten); verlinkt aus Kaufen, Wie viel Strom, Eigenverbrauch. Hinweis: verbraucherzentrale.de und bundesnetzagentur.de sind in der Sandbox gesperrt, daher Einspeisevergütung/Zähler weiter offen |
| 26.11.2026 | Neuer Ratgeber „Eigenverbrauch erhöhen: 7 Tipps mit Rechenbeispiel“ (Eigenverbrauchsanteil nach Verbrauch, Szenario Abendverbrauch auf Mittag verlegen, Speicher-Vergleich; alles aus Simulation, keine externen Fakten); verlinkt aus „Lohnt sich“ |
| 23.11.2026 | Interne Verlinkung: Ratgeber „Wie viel Strom“ aus der FAQ aller Stadtseiten verlinkt; Startseite mit neuem Block „Beliebte Ratgeber“ (Teaser auf Lohnt sich, Ohne Südbalkon, Wie viel Strom, Anmelden) |
| 19.11.2026 | Neuer Ratgeber „Wie viel Strom erzeugt ein Balkonkraftwerk?“ (kWh pro Monat/Tag, nach Leistung 600–2.000 Wp mit Wechselrichter-Kappung, Erzeugt-vs-gespart, Selbstcheck; alles aus PVGIS und Simulation, keine externen Fakten) |
| 16.11.2026 | Neuer Ratgeber „Balkonkraftwerk und Steuer“ (0 % USt, Einkommensteuerbefreiung, Finanzamt, MaStR bleibt Pflicht; nur Kernaussagen, BMF-Schreiben-Datum bewusst weggelassen, da Primärquellen in der Sandbox gesperrt waren), verlinkt aus Kauf-Checkliste |
| 12.11.2026 | Neuer Ratgeber „Balkonkraftwerk ohne Südbalkon“ (Ersparnis und Amortisation je Himmelsrichtung, 35°/90°, Ost/West kombiniert, mehr Module bei schwacher Ausrichtung; Nord bewusst ohne Zahlen, da keine Daten); Links aus FAQ „Lohnt sich“/„Ausrichtung“ auf allen Stadtseiten (962 Seiten) und aus dem Lohnt-sich-Ratgeber |
| 09.11.2026 | Neuer Ratgeber „Lohnt sich ein Balkonkraftwerk?“ (Amortisation nach Verbrauch × Ausrichtung, Strompreis-Sensitivität, Standort best/worst, Wann es sich nicht lohnt; alles aus der Simulation), verlinkt im Ratgeber-Index |
| 05.11.2026 | Neuer Ratgeber „Balkonkraftwerk Halterung und Montage“ (Geländer/Aufständerung/Wand, Ertragstabelle je Neigung aus der Simulation, Sicherheits-Checkliste Wind/Absturz, Haftung), verlinkt im Ratgeber-Index |
| 29.10.2026 | Neuer Ratgeber „Balkonkraftwerk-Glossar“ (ca. 20 Begriffe von Wp bis MaStR, mit Simulationswerten, verlinkt zu den Ratgebern); CSS für Definitionslisten |
| 26.10.2026 | Monatsseiten: /monat/ (Übersicht mit Diagramm) und 12 Seiten /monat/januar/ … /dezember/ (Durchschnittsertrag 90°/35°, Top-15-Städte, Bundesländer-Ranking, FAQ mit Schema); verlinkt aus Städteübersicht und Footer |
| 19.10.2026 | Neuer Ratgeber „Balkonkraftwerk und Verschattung“ (Simulationstabelle Ertragsverlust 0–50 %, Schattenquellen, Prüf-Checkliste), verlinkt aus Ausrichtung und Kaufen |
| 15.10.2026 | Neuer Ratgeber „Balkonkraftwerk versichern“ (Hausrat, Haftpflicht, Melde-Checkliste, Quellen Verbraucherzentrale/GDV), verlinkt aus Mieter-Ratgeber |
| 12.10.2026 | Neuer Ratgeber „Balkonkraftwerk kaufen“ (Checkliste: Leistung mit Simulationstabelle, Schuko vs. Wieland, Zähler, Montage, Amortisation); Build braucht Python ≥ 3.12 |
| 08.10.2026 | Großes Update nach Review (Design, Faktencheck, Features): neues Design-System, Rechner mit Stundensimulation (BDEW H25, 800-W-Grenze, Speicher, Ost-West, 8 Neigungen), Speicher-Rechner, Vermieter-Antrag-Generator, PLZ- und Standortsuche, teilbare Rechner-Links, Heatmap Neigung×Ausrichtung pro Stadt, Methodik-Seite, Ratgeber Winter/2000 Watt/Ost-West, Fakten korrigiert (VDE-Norm 960 Wp, Zählerkosten, Mietrecht, Förderung MV, Speicherpreise), Datenschutz ergänzt |
| 08.10.2026 | Neuer Ratgeber „Förderung“ (bundesweite Regeln, Fallen, Amortisationstabelle mit Zuschuss) + FAQ-Eintrag auf allen Stadtseiten verlinkt. Einzelne Städte-Beträge bewusst weggelassen: Quellen widersprüchlich, Primärseiten (LFI, Städte) vom Sandbox-Proxy blockiert |
| 07.10.2026 | Projekt angelegt, Daten für ~950 Städte, Generator, Rechner, 5 Ratgeber-Artikel, Veröffentlichung auf GitHub Pages |

## Nächste Ausbaustufen

- Ratgeber nach Nutzungsszenario aus der Simulation: weitere Szenarien (Mehrfamilienhaus-Balkon mit Gemeinschaftsstrom); Elektroheizung/Heizlüfter, Homeoffice, E-Auto/Wärmepumpe, Tagesrhythmus, Ferienwohnung/Wochenendhaus/Gartenlaube und Klimaanlage/Pool-Pumpe sind erledigt, extra_run() in ratgeber.py nimmt beliebige Zusatzlast
- Ratgeber „Balkonkraftwerk Stromzähler/Zählerwechsel“ und „Einspeisung/Einspeisevergütung“ nur mit Primärquellen (Bundesnetzagentur, Verbraucherzentrale)
- Steuer-Ratgeber gegen Primärquellen (§ 12 Abs. 3 UStG, § 3 Nr. 72 EStG, BMF-FAQ) gegenprüfen, sobald gesetze-im-internet.de/bundesfinanzministerium.de erreichbar sind
- Nord-Ausrichtung (azimuth 180) in PVGIS nachladen, um Nordbalkon im Ratgeber „ohne Südbalkon“ mit Zahlen zu belegen
- Förderung pro Stadt/Bundesland nur mit geprüften Primärquellen (Stadt-Websites) ergänzen, mit Stand-Datum – falls Zugriff möglich
- Einbett-Widget für andere Websites (Backlinks), Seite /einbinden/
- Vergleichstabellen Speicher/Sets mit Datum (data/produkte.json), sobald Partnerprogramme laufen
- Ratgeber: Zählerwechsel/Balkonkraftwerk-Anbieter-Vergleich (Glossar, Versicherung, Verschattung, Halterung sind erledigt) (Stromzähler/Schuko/Kaufen-Checkliste sind erledigt; Zählerwechsel-Kosten ggf. mit Primärquelle nachtragen)
- Monatsseiten ausbauen: Winter-Ranking pro Stadt in Ratgeber „Winter“ verlinken, ggf. Stadt×Monat-Texte (nur mit echtem Mehrwert)
- Vergleichsseiten für Speicher und Sets (dort sind die Provisionen am höchsten)
- Weitere Rechner-Seiten mit eigenen Suchbegriffen (Wärmepumpe, Stromkosten Geräte, PV-Dach)
