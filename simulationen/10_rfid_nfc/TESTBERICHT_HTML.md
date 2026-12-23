# HTML-Testbericht – EW10 RFID und NFC

**Status:** HTML getestet, wartet auf persönliche Freigabe. Keine offizielle Veröffentlichung.

Verbindliche Python-Grundlage: `10_RFID_NFC.py`, SHA-256 `eb26417a4b54e98a4a920ccfa7cc226ef67f61a1f370aadec4a2031dab700ecc`.

Geprüfte HTML-Datei: `simulation.html`, SHA-256 `90086799808bd991da22a00b67efb56afb0073ab523fa0617045a7306fdd6486`.

## Tatsächlich durchgeführt

**85/85 Prüfungen bestanden**, Chromium über Playwright mit deaktiviertem Netzwerkzugriff, Start der tatsächlichen Datei per file://.

- **324 Parameter-/Lastkombinationen** (3 Abstände × 3 Winkel × 3 Eigenfrequenzen × 3 Lasten × 2 Lastzustände × Sender an/aus). Direktvergleich des produktiven Browsermodells mit der exakt freigegebenen Python-Datei: elf Ergebnisgrößen (komplexe Zeiger, reflektierte Impedanz, Last-/Verlust-/Quellenleistungen, Lastwiderstand), plus vier abgeleitete Modellwerte. Maximale absolute Abweichung 1,43·10⁻¹⁴ in den jeweiligen SI-Einheiten.
- **324 unabhängige komplexe Kirchhoff-Matrixlösungen**: maximale absolute Abweichung 2,43·10⁻¹⁴ in den jeweiligen SI-Einheiten. Unabhängige numerische HF-Wirkleistungsquadratur mit je 1.024 Zeitpunkten und Bilanzvergleich: maximal 5,56·10⁻¹⁷ W. **10.368 HF-Momentanwerte** gegen die unabhängige Zeigerlösung verglichen (I₁, I₂, U_ind, U_L an acht Phasen je Betriebspunkt), maximale absolute Abweichung 3,28·10⁻¹⁵ in A/V. Zusätzlich ideal erkannte Beispielfolge und Leistungskontrast sowie Zeitbasis an Bitgrenzen gegen Python verglichen.
- Tatsächliche Browserinteraktionen: Offline-Startwerte; vollständig ausgeblendete Zusatzdarstellung mit sichtbarer Leistungsbilanz; geschlossenes Quellensymbol; keine vorzeitigen HF-Kurven; gleiche gezeichnete Quellen- und Abgabeleistung; synchronisierte fünf Regler/Zahleneingaben; ungültige Werte; genaue Abstimmung auf 13,56 MHz; realer Zeitlupenablauf mit Start/Pause/Fortsetzen und progressivem SVG-Kurvenendpunkt; Tempo ohne Zeitrücksetzung, Sender an/aus, entkoppelte Spulen und Verstimmung; Anfang; tatsächliches Einblenden der Zusatzdarstellung, verständliche Erklärung, beide tatsächlich gezeichneten Lastzustände, Auswahl der Beispielfolge, reales Durchlaufen der Bitgrenze und sämtlicher sechs Teile der Folge, korrekt erkanntes Rücksignal, Endabschaltung, fehlender Kontrast, Abwählen mit Rückkehr zur Leistungsbilanz, Wiederanlauf und vollständiger Reset mit ausgeblendeter Lastmodulation.
- **40 Layoutprüfungen**: 20 Kombinationen 1920×1080, 1366×768, 1024×768, 1000×660, 390×844 mit jeweils DPR 1 / 1,25 / 1,5 / 2 und jeweils beiden Ansichten (Energie/Lastmodulation). Alle Desktop-Bedienelemente und SVG-Diagramme liegen im sichtbaren Fenster, kein horizontaler Überlauf bei schmalen Fenstern. SVG-Achsenbeschriftungen einschließlich Indizes vollständig innerhalb der Grafik geprüft. 13 tatsächliche Screenshots der endgültigen Datei wurden einzeln visuell geprüft (Start/Energie/Entkopplung, Zusatzansicht am Anfang und nach kompletter Rückfolge, beide Modi bei mehreren PC-Größen und Smartphone). Anfangs erkannte abgeschnittene HF-Indizes und offene Verbindung zum Quellensymbol bei schmalem Fenster behoben; anschließend vollständige Browserregression.
- Keine JavaScript-/Konsolenfehler und keine Netzwerkzugriffe.

## Abweichungen zur freigegebenen Python-Fassung

Keine Abweichung des physikalischen Modells, der Parameter, Startwerte, Zeitbasis oder zentralen Bedienfunktionen. Matplotlib wurde durch eigenständiges SVG ersetzt; die Schaltbild-Proportionen und Achsenteilungen sind an die responsive HTML-Darstellung angepasst, Regler und Werte werden exakt synchronisiert. Die Lastmodulation ist wie in der revidierten Python-Version ein standardmäßig vollständig ausgeblendeter Zusatzbereich. Referenzpegel sind zusätzlich mit eigener Legende gekennzeichnet. Die Schaltkreise sind illustrative Modellbilder; keine reale Hardware.

## Reproduzierbarkeit

`tests/test_html.py` (Python 3, Playwright, NumPy, Matplotlib, Pillow, Tkinter sowie verfügbares Chromium):
```bash
CHROMIUM_PATH=/pfad/zu/chromium python tests/test_html.py
```
Die freigegebene Python-Datei muss neben der HTML-Datei (als rfid_nfc.py) oder lokal im benachbarten Ordner `10` liegen. Testprotokoll: `tests/html-tests.log`, `tests/html-results.json`; Screenshots: `tests/EW10_HTML_*.png`.

## Noch ausstehend

Persönlicher Unterrichtstest im bevorzugten Windows-Browser und ausdrückliche Veröffentlichungsfreigabe. Andere Browser-Engines wurden nicht praktisch geprüft. Keine GitHub-Commits, keine Portal- oder QR-Änderungen in diesem Teilauftrag.
