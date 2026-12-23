# HTML-Testbericht – EW06 Zeitlich veränderliche Felder und Maxwellgleichungen

## Stand
HTML-Testversion nach persönlicher Python-Freigabe. Unveränderte Python-Grundlage SHA-256 64a7333776aaca1634221484290c5540156d80fe641a30a5c870ed5082b5fbd9. Alle vier Fälle einschließlich analytischer geschlossener Feldlinien des homogen magnetisierten Kugelmagneten und geometrischer axialer Feldzeichen umgesetzt.

HTML SHA-256: 88796aa290fab02462740bdbf8d845ba05b31fe57f1c8af74e867c7257c97fb6

## Tatsächlich durchgeführte Prüfungen
- 128 von 128 tatsächliche Offline-Chromium-Prüfgruppen bestanden (Chromium 158, Linux, lokales file:// ohne Netzwerk).
- Faraday und Ampère-Maxwell: 7.128 Kombinationen aus Amplituden, Frequenzen, Feld-/Konturradien (Achse, Innenbereich, Rand und Außenbereich), drei Verläufen und Phasen/Knicken. Python-Parität exakt; unabhängige normierte analytische Referenzabweichung 1,68 · 10⁻¹⁶, Umlaufintegral 2,78 · 10⁻¹⁷.
- Elektrisches Gauß-Gesetz: 48 Flussfälle einschließlich Null-Ladung und undefinierter Kontur durch Punktladung; 1.350 Coulomb-Feldpunkte, maximale normierte CPU-/Browserabweichung 8,16 · 10⁻¹⁴.
- Kugelmagnet: 1.172 Feldpunkte innen, außen und an der Oberfläche, Parität exakt; 6.020 Normal-/Halbkugelflussfälle, maximale absolute Normalkomponentenabweichung 1,09 · 10⁻¹⁹ T, Fluss exakt gleich; unabhängige analytische Referenzen. Vier analytische geschlossene Pfade gespiegelt zu acht, maximale Koordinatenabweichung 2,09 · 10⁻¹⁶ m, kleinstes Tangenten-Skalarprodukt normiert 0,99999999988. Unabhängige numerische Oberflächenintegration über 20 Kugeln: Nettofluss 0 Wb, relative Halbkugelabweichung höchstens 3,66 · 10⁻⁵. Pole und alle Pfeile bei Umpolung umgekehrt, Nullfeld ohne Linien.
- Tatsächliche Browserinteraktionen: alle vier Fälle, Einzelladung/Dipol, drei Signalformen, Eingaben, Bereichsbegrenzung und ungültige Zahl, Regler per Tastatur, Zeitfortschritt, Start/Pause, Anfang/Startwerte, Tempo, automatisches Ende, Frequenzänderung mit Phasenerhalt; Messdiagramme und progressive Kurven. Faraday-/Ampère-Punkt-/Kreuz-Symbole, Umlaufrichtung, Nullstellen und Kondensatorpolarität tatsächlich geprüft.
- Layout: 1024×768 DPR 1 und 2, 1366×768 DPR 1 und 1,25, 1920×1080/1, 1280×720/1,5 sowie 390×844/2 (mobile Ergänzung). Kein horizontaler Überlauf, PC vollständig ohne Scrollen. Alle 26 Browser-Screenshots visuell kontrolliert (Übersicht und wichtige Einzelansichten); keine verbleibenden sichtbaren Layoutfehler festgestellt..
- Erste Tests zeigten, dass versteckte SVG-Flächen nicht über die HTMLElement-Eigenschaft eingeblendet werden. Sichtbarkeit korrigiert, Messwert-Datenattribute normalisiert, weitere visuelle Korrekturen durchgeführt und sämtliche Prüfungen wiederholt.

## Grenzen und Unterschiede
JavaScript/SVG anstelle von Python/Tk/Matplotlib mit responsiven Karten. Elektrischer Dipolfluss wird am singulären Radius zusätzlich mit offenen Endpunkten statt verbindender Linie gezeichnet (das Modell war bereits undefiniert). Keine neue fachliche Modellannahme. Vier idealisierte Teilmodelle ohne Strahlung, Randfelder, Materialeffekte oder absolute Feldlinienlängenskalierung. Kein nativer Windows-, Firefox- oder Safari-Test, keine reale experimentelle Validierung. Keine QR-/Portaländerung, kein Live-Deployment.

## Reproduktion
`python -m pip install playwright numpy matplotlib`; `python -m playwright install chromium`; `python tests/test_html.py`. Optional CHROMIUM_EXECUTABLE und --html, --python, --output. Testprotokoll und Screenshots unter tests/.

Empfohlener nächster Schritt: Persönliche Prüfung der HTML-Testversion.
