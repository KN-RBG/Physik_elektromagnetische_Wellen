# HTML-Testbericht – EW07 Ausbreitung elektromagnetischer Wellen

**Status:** HTML getestet, wartet auf persönliche Freigabe. Keine offizielle Veröffentlichung.

Verbindliche Python-Grundlage: `ausbreitung.py`, SHA-256 `47a135e29cae3392b33be9c96217bb2e01813e27fabf07dcb16c831fd32db17c`.

Geprüfte HTML-Datei: `simulation.html`, SHA-256 `368d56614ce3bc6bb2c5a8ec89f556c42e7d0c887051780899dc7db920e96b17`.

## Tatsächlich durchgeführt

**56/56 Prüfungen bestanden**, Chromium über Playwright mit deaktiviertem Netzwerkzugriff, Start der tatsächlichen Datei per file://.

- **17.901 Raumzeitpunkte × 6 Feld-/Energiegrößen** (81 Parametersätze × 13 Orte × 17 Zeitpunkte) im produktiven Browsermodell mit freigegebenem Python verglichen: normierte Phase, E, B, beide Energiedichten, Poynting-Fluss. Maximale skalenbezogene relative Abweichung im geprüften Raster: 0. Zusätzlich dieselben Punkte unabhängig über komplexe Wellenfunktion und Medienrelationen berechnet; maximale skalenbezogene relative Abweichung 3,78·10⁻¹⁵. Abgeleitete Geschwindigkeit, Periode, Vakuum- und Medienwellenlänge, magnetische Amplitude und Energiedichten ebenfalls abgeglichen.
- Tatsächliche Browserinteraktionen: Offline-Startwerte; vorhandene 3D-Kurven; negative Feldwerte und positiver Poynting-Fluss; quantitativ korrekte tatsächlich gezeichnete 3D-Projektion der beiden Feldvektoren und einer +x-Poynting-Pfeilspitze; Nullpunkt und positive Projektion; progressiver SVG-Zeitkurvenaufbau mit tatsächlich gezeichnetem Endpunkt; synchronisierte Parameterregler und Zahleneingaben, ungültige Eingaben und Grenzwerte; Wasser-Modell mit gleicher Frequenz und λ/λ₀=1/9; getrennte Vergleichskurven; Messort und Zeit per Eingabe bzw. Diagrammklick; Poynting-Pfeil am rechten Messort; Tempo, Anfang, Start/Pause und verstrichene Realzeit, Endbegrenzung und Wiederanlauf; tatsächliche Mausrotation und Tastaturrotation, Erhalt und Rücksetzung der Ansicht; Vakuumtaste und vollständiger Reset.
- **20 Layoutfälle:** 1920×1080, 1366×768, 1024×768, 1000×660, 390×844, jeweils DPR 1 / 1,25 / 1,5 / 2. Alle Desktop-Bedienelemente und SVG-Diagramme liegen im sichtbaren Fenster, kein horizontaler Überlauf bei schmalen Fenstern. Acht echte Screenshots der endgültigen Datei wurden einzeln visuell geprüft, einschließlich Rotationsansicht, FHD, Standard-PC, 1024×768, kompaktem Desktop und Smartphone. Anfangs erkannte Überlagerung einer 3D-Achsenbeschriftung mit der Feldkurve wurde korrigiert, Variablennotation angepasst; sämtliche 56 Prüfungen nochmals durchgeführt.
- Keine JavaScript-/Konsolenfehler und keine Netzwerkzugriffe.

## Abweichungen zur freigegebenen Python-Fassung

Keine Abweichung des physikalischen Modells, der Parameter, Startwerte, Zeitachsen oder Bedienfunktionen. Matplotlib-3D wurde durch eine eigenständige orthografische SVG-Projektion derselben räumlichen Vektoren ersetzt; Mausrotation und Rücksetzen sind erhalten, optional ist auch Tastaturrotation möglich. Die Default-Kameraposition und Diagrammgestaltung sind an die HTML-Kapitelstandards angepasst. Die 2D-Diagramme haben adaptive Achsenteilung und separate Legenden. Es besteht weiterhin ausdrücklich kein Grenzflächenmodell.

## Reproduzierbarkeit

`tests/test_html.py` (Python 3, Playwright, NumPy, Matplotlib, Pillow, Tkinter sowie verfügbares Chromium):
```bash
CHROMIUM_PATH=/pfad/zu/chromium python tests/test_html.py
```
Die freigegebene Python-Datei muss neben der HTML-Datei (oder lokal im benachbarten Ordner `07`) liegen. Testprotokoll: `tests/html-tests.log`, `tests/html-results.json`; Screenshots: `tests/EW07_HTML_*.png`.

## Noch ausstehend

Persönlicher Unterrichtstest im bevorzugten Windows-Browser und ausdrückliche Veröffentlichungsfreigabe. Andere Browser-Engines wurden nicht praktisch geprüft. Keine GitHub-Commits, keine Portal- oder QR-Änderungen in diesem Teilauftrag.
