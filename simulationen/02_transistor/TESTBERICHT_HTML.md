# HTML-Testbericht – EW02 Transistor als Schalter und Verstärker

**Stand:** 23.12.2026 · Python persönlich freigegeben; HTML-Testfassung entwickelt, persönliche HTML-/Veröffentlichungsfreigabe ausstehend.

Verbindliche Python-Referenz `transistor.py`, geprüfter SHA-256 `32ce776909524acabc08534598fcb1a2e8c641d7f24d9240c5c0d9957b5b73b1`. HTML enthält alle Styles, SVG-Grafiken und JavaScript in einer vollständig eigenständig lauffähigen Datei. Keine Netzwerkverbindung erforderlich.

## Fachliche und funktionale Umsetzung

- Schalter mit Lampensymbol und schematischer Leuchtfarbe aus Leistung der ohmschen Ersatzlast ($P=RI^2$); Sperre/aktiver Bereich/Sättigung nach dem freigegebenen statischen NPN-Modell. Alle Zweigströme und Ausgangs-/Eingangsspannungen konsistent. Strompfeile technische Richtung oder Elektronenfluss; permanenter NPN-Symbolpfeil unverändert.
- Verstärker mit stückweise quasistatischem NPN-Modell, sinusförmigem Eingang um veränderbaren Arbeitspunkt, Ausgang Kollektor gegen Emitter. Im aktiven Bereich invertierte Verstärkung $-\beta R_\mathrm C/R_\mathrm B$. Übersteuerungsgrenzen 0,20 V und Versorgungsspannung, farbige Zeitintervalle, lineare Extrapolation bei aktivem Arbeitspunkt, Hubverhältnis und analytisch berechnete Clippinganteile, Nullamplitude. Arbeitspunkt-/Zeitregler, Start/Pause/Fortsetzung, Anfang, Stopp nach drei Perioden.
- Unveränderte statische Kennlinien inkl. automatische Vergrößerung schmaler aktiver Bereiche, gesamte 0–10-V-Skala und Klick zur Einstellung des Arbeitspunkts. Synchronisierte Regler und Eingaben inklusive Tastaturschritt. Vollständiger Reset. Dezimalkomma, Zehnerpotenzschreibweise, kursiv gesetzte Größen und aufrechte Einheiten; mathematische Indizes.

## Tatsächlich durchgeführte Tests

**77/77 bestanden.** tatsächliche Offline-Browserprüfgruppen in Chromium/Playwright.

- **Numerisch:** 8.449 statische Betriebspunkte × 8 skalare Werte (I_B, I_C, I_E, U_BE, U_CE, U_RC, U_RB, P_R) sowie Betriebsbereich gegen die tatsächlich ausgeführte Python-Referenz. Max. absolute Abweichung 4,55 · 10⁻¹³. Zusätzlich unabhängige Kirchhoff-Zweiglösung gegen 5 Werte, max. abs. Abweichung 5,68 · 10⁻¹⁴. Weitere 30.375 Sinusproben × 4 Größen sowie 1.215 Clipping-/Verstärkungsfälle; Abweichung zu Python in den getesteten Fällen 0, unabhängige Zweiglösung für den jeweiligen Sinuszeitpunkt max. abs. 5,40 · 10⁻¹⁴. Grenzfälle (Sperre/aktiv/Sättigung, 0,7 V, schmale aktive Bereiche, Übersteuerung beider Grenzen, Nullamplitude) enthalten; Sollwerte mittiger Arbeitspunkt, −10-Verstärkung, 5 V/0,20 V und Clippinganteile bestätigt.
- **Interaktionen:** reale Browserbedienung für Eingabefelder und Slider, Tastatur, ungültige Werte/Begrenzungen, Lampenschaltung/Leistung, Elektronenfluss, Klick in Kennlinien, Zoom, Betriebsart, Arbeitspunkt, Amplitude, Phase, Tempo, Start/Pause/Fortsetzen und automatisches Ende, Reset. Keine Zukunftskurven am Anfang, Kurven enden tatsächlich bei aktueller Zeit. 
- **Grafik/Layout:** echte Screenshots bei 1.024 × 768 (DPR 1 und 2), 1.366 × 768 (DPR 1/1,25/1,5/2), 1.920 × 1.080 (DPR 1), 390 × 844 (DPR 2), beide Modi; 64 zusätzliche Randparameterkombinationen. Alle SVG-Beschriftungen vollständig; auf Desktop kein vertikales Scrollen. In der Sichtprüfung kompakte Schaltbildbeschriftung vergrößert und ein Rundungspixel der Desktop-Höhe korrigiert, vollständigen Test wiederholt.
- **Technik:** keine externen Ressourcenabrufe und keine unbehandelten JavaScript-/Konsolenfehler.

Protokolle `tests/html-tests.log`, `tests/html-results.json`; reproduzierbares Prüfprogramm `tests/test_html.py`. Für die Tests Python mit NumPy, Matplotlib, Tkinter, Pillow, Playwright und Chromium; ggf. `CHROMIUM_PATH` auf installierte Chromium-Datei setzen. Start der Simulations-HTML-Datei benötigt dagegen keine Abhängigkeiten.

## Abweichungen zur Python-Version

Die HTML-Version nutzt SVG und browsernative Controls statt Matplotlib/Tkinter. Diagramm-Teilstriche/Abmessungen, Strichstärken und navyfarbener Titelbereich folgen der veröffentlichten HTML-Gestaltung; auf schmalen Bildschirmen Umbruch. Die Berechnungen, Startwerte, Betriebsarten und Bedienelemente bleiben erhalten. Die Zeit basiert auf Browserzeit, unabhängig von der Bildwiederholrate; die analytischen Funktionswerte bleiben davon unabhängig.

Nicht modelliert: reale exponentielle Basis-Emitter-Kennlinie, Temperatur-/Frequenzabhängigkeit, Bauteilbelastung, Durchbruch, Lampenthermik oder quantitative Lichtleistung. Persönlicher Windows-/Edge-/Chrome-Praxistest steht aus; Portal, QR-Code und offizielle Übersicht bleiben bis zur Veröffentlichungsfreigabe unverändert.
