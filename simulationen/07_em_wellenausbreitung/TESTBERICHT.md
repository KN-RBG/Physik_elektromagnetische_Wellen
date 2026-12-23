# Testbericht – EW07 Ausbreitung elektromagnetischer Wellen (Python)

## Durchgeführt

- **6/6 Modelltests:** bekannte Vakuumwerte, Wasser-Modell (λ/λ₀ = c/c₀ = 1/9), richtige Phase und Vorzeichen, Energiedichtengleichheit, Poynting-Fluss, Orthogonalität und Raum-/Zeitperiodizität.
- **17.901 unabhängig berechnete Raumzeitpunkte × 5 Feld-/Energiegrößen**: 81 Parametersätze (Frequenz, ε_r, µ_r, Ê aus Rand- und Standardwerten), jeweils 13 Orte × 17 Zeitpunkte. Referenz aus komplexer Wellenfunktion, unabhängiger Materialrelation und Kreuzprodukt E × H; maximale skalenbezogene relative Abweichung 3,78·10⁻¹⁵. Zusätzlich numerische Maxwell-Prüfung mit zentralen Differenzen (Faraday und Ampère-Maxwell): max normierte Residuen 3,44·10⁻¹¹ bzw. 3,44·10⁻¹¹.
- **35/35 tatsächliche GUI-Interaktionstests** mit Tkinter/Matplotlib und virtueller X11-Anzeige: Startwerte, orthogonale und synchronisierte 3D-Feldkurven, kein vorzeitiger Kurvenaufbau, Poynting-Richtung bei negativen Feldwerten und am rechten Messort, Zeitsprung/Nullpunkt/positive Projektionen, synchronisierte Parameterregler und Zahleneingaben, ungültige Eingaben und Grenzwerte, konstante Frequenz beim Materialwechsel, Wellenlängenverhältnis, getrennte Vakuum- und Mediumkurven, Messortwahl, Klick in Raum- und Zeitdiagramm, Tempo, Anfang, tatsächliche Wiedergabe anhand verstrichener Realzeit, Pause, begrenztes Zeitfenster und Neustart, echte Mausrotation der 3D-Ansicht, Erhalt und Rücksetzung der Ansicht, Rücksetzung aller Parameter, Sichtbarkeit der Bedienelemente und Legendenabstände bei beiden zusätzlichen PC-Auflösungen, keine Callback-Fehler.
- Vier tatsächliche GUI-Screenshots bei 1366×768 (Vakuum und Wasser-Modell), 1000×660 und 1920×1080 wurden einzeln visuell geprüft. Erkannte Anfangsprobleme (3D-Initialisierung, Legendenposition, beschränkte Pfeildarstellung am rechten Rand und Diagrammbeschriftungen) wurden behoben und alle Modell-/GUI-Tests anschließend wiederholt.

## Fachlich/theoretisch geprüft

Ausbreitung in +x; E in y, B in z. Die Zeichen der beiden Feldkomponenten ändern sich synchron, ihr Kreuzprodukt zeigt weiterhin in +x. Für dieselbe Frequenz ändern sich Phasengeschwindigkeit und Wellenlänge im Medium; Frequenz bleibt gleich. Die gleich großen elektrischen und magnetischen Energiedichten sind lokale Energiegrößen, nicht zeitlich wechselweise allein vorhandene Felder. Die Vergleichskurven sind ausdrücklich normierte Modelle zweier getrennter Medien und kein Modell von Einfall, Reflexion oder Transmission an einer Grenze. Die Wasserzahl 81 wird als statischer Modellparameter gekennzeichnet; reales Wasser ist dispersiv und verlustbehaftet.

## Noch ausstehend

Persönlicher Unterrichtstest auf dem Windows-PC, Python-Freigabe; erst dann HTML-Version und Browserprüfungen. Kein Commit, keine Portal- oder QR-Änderung.

## Reproduzierbare Ergebnisse

- `tests/model-tests.log`
- `tests/reference-tests.log` / `tests/test_reference.py`
- `tests/gui-tests.log` / `tests/gui-results.json` / `tests/test_gui.py` / `tests/run_gui_tests.sh`
- `tests/EW07_Start_1366x768.png`
- `tests/EW07_Wasser_1366x768.png`
- `tests/EW07_1000x660.png`
- `tests/EW07_1920x1080.png`

Geprüfte Python-Datei SHA-256: `47a135e29cae3392b33be9c96217bb2e01813e27fabf07dcb16c831fd32db17c`.

**Empfohlener nächster Schritt:** persönliche Prüfung und Python-Freigabe.
