# 04 – Vom geschlossenen Schwingkreis zum Dipol (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Die Datei `simulation.html` lokal im Browser öffnen; keine Installation, aktive Netzwerkverbindung oder externe Bibliothek nötig. Sechs direkt anwählbare Stufen visualisieren den Übergang vom klassischen LC-Schwingkreis zum offenen Stabdipol. Die HTML-Version übernimmt die vollständigen Modelle und Bedienfunktionen des freigegebenen Python-Prototyps. Die parallel ausgeführte Korrektur der B-Feld-Symbole ist enthalten: Kreise mit Punkt oder diagonalen Kreuzlinien als echte SVG-Geometrie, unabhängig von Schriftart und Browser.

## Physikalische Modelle

- Stufen 0–2: konzentriertes, verlustfreies LC-Modell mit illustrativen L-/C-Beispielwerten. Thomson-Formel, Ladung, Strom und Energiewechsel wie Python. Keine geometrische Berechnung dieser L-/C-Werte.
- Stufen 3–4: zunehmend offene, verteilte Geometrie, normierte Ladungs-/Stromphase, keine künstliche Thomson-Frequenz oder konzentrierte LC-Energiebilanz.
- Stufe 5: idealer dünner Halbwellendipol, λ ≈ 2l und f ≈ c/(2l). Lokale Phasenmarken sind schematisch; der reale Dipol strahlt und benötigt Anregung.
- Normiertes stationäres Fernfeld entlang eines Strahls nur in Stufe 5. Retardierte Phase 2π(t/T−r/λ), E und B phasengleich und senkrecht zueinander und zur Ausbreitungsrichtung; Poynting-Vektor nach außen. Periodische Vorgeschichte statt künstlicher Wellenfront. Keine quantitative Feldstärke, Strahlungsleistung oder Nahfeldverteilung.

## Bedienung

Direkte Stufenwahl und Vor/Zurück. Eingaberegler und direkte Zahleneingaben synchron; nur die pro Stufe relevanten Parameter sichtbar. Anfangsspannung, Dipollänge, Messort und Tempo. Start/Pause, Anfang, Startwerte und Phasenregler. Lokale Feldpfeile und Dipol-Fernfeld separat ein-/ausblendbar. Normierte, progressiv aufgebaute Zeitkurven; Messortänderung bewahrt die Phase. Deutsche Dezimalkommas, kursive Größen und aufrechte Einheiten.

## Prüfung und Dateien

98/98 reale Offline-Browserprüfgruppen bestanden. 17.157 LC- und 70.432 Fernfeld-Zustandszeitpunkte mit Python und unabhängigen Sollwerten verglichen; 13 finale Screenshots visuell geprüft. Geometrisches B-Feld-Symbol ausdrücklich in mehreren Auflösungen und Pixeldichten getestet.

- [HTML-Version](simulation.html)
- [HTML-Testbericht](TESTBERICHT_HTML.md), [PDF](tests/EW04_HTML_Testbericht.pdf), [Testprotokoll](tests/html-tests.log)
- [LC-Phase](tests/EW04_HTML_LC_Phase_1366x768.png), [Öffnung](tests/EW04_HTML_Plattenabstand_1366x768.png), [Dipol](tests/EW04_HTML_Dipol_1366x768.png), [Kompaktes Fenster](tests/EW04_HTML_1024x768.png)

Test reproduzieren: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html.py` (optional CHROMIUM_EXECUTABLE für vorhandenes Chromium; --html, --python und --output).

Offizielle Veröffentlichung am 23.12.2026 freigegeben.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/04_schwingkreis_dipol/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/04_schwingkreis_dipol/vom_schwingkreis_zum_dipol.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/04_schwingkreis_dipol/vom_schwingkreis_zum_dipol.py)
