# 07 – Ausbreitung elektromagnetischer Wellen

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Grundlage: Unterrichtsskript *Elektromagnetische Wellen*, § 1.5 und 1.6 (PDF-Seiten 32–33).

## Start

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter:

```bash
python -m pip install numpy matplotlib pillow
python ausbreitung.py
```

Eigenständig lauffähige Datei ohne Netzwerkverbindung.

## Bedienung

- Frequenz, relative Permittivität, relative Permeabilität und elektrische Feldamplitude über Regler oder Zahleneingabe verändern. Startfrequenz 434,48 MHz, entsprechend einer Vakuumwellenlänge von etwa 69 cm aus dem Skript.
- „Vakuum“ setzt beide relativen Materialparameter auf 1. „Wasser-Modell“ setzt ε_r = 81 und µ_r = 1 bei unveränderter Frequenz. Die 81 ist ein idealisierter statischer Modellwert und darf nicht als frequenzunabhängiger realer Wasserwert aufgefasst werden.
- Oben links ein drehbares 3D-Bild der nach +x laufenden, bereits etablierten ebenen Welle. Elektrische Vektoren in Blau entlang y, magnetische in Rot entlang z. Die grünen Markierungen kennzeichnen den Messort und den Poynting-Vektor in +x-Richtung. Die Vektorlängen der beiden verschieden dimensionierten Felder sind zur Übersicht jeweils auf ihre Amplitude normiert. Die Poynting-Pfeillänge ist proportional zur momentanen relativen Energietransportdichte.
- Rechts Momentaufnahme über zwei Wellenlängen in cm und fortschreitend aufgebaute Zeitkurven am Messort in ns. Beide zeigen die vorzeichenrichtigen normierten Feldgrößen. Auslenkungswerte und Energiedichten mit physikalischen Einheiten stehen in der Seitenleiste.
- Messort x/λ regulieren oder die räumliche Kurve anklicken. t/T regulieren oder das Zeitdiagramm anklicken; „Start“, „Pause“, „Anfang“ und „Startwerte“. Zeitlupe: Tempo gibt simulierte Perioden pro realer Sekunde an, nicht die tatsächliche Frequenz. Bei geändertem Medium/Frequenz werden normierter Messort und normierte Phase beibehalten; physikalische Größen werden unmittelbar angepasst. Parameteränderungen pausieren die Wiedergabe. Die 3D-Ansicht lässt sich mit gedrückter linker Maustaste drehen und über die Taste zurücksetzen.
- Unten links zwei **getrennte** unendlich ausgedehnte Medien bei identischem f, gleicher normierter Amplitude und Phase am Ursprung, verglichen über eine Vakuumwellenlänge. Die Kurven zeigen keine Grenzfläche, keine Transmission oder Reflexion und keine tatsächliche Amplitudenänderung am Übergang. Der Zweck ist allein der Wellenlängenvergleich.

## Modell

Homogenes, isotropes, verlustfreies linear-dielektrisches Medium mit konstanten reellen Materialparametern (keine Dispersion). c = c₀/√(ε_r µ_r), λ = c/f, T = 1/f. Vakuumlichtgeschwindigkeit c₀ = 299 792 458 m/s; µ₀ = 1,25663706212·10⁻⁶ H/m, ε₀ = 1/(µ₀ c₀²).

Phase φ = 2π(t/T − x/λ). E_y = Ê sin φ, B_z = B̂ sin φ, B̂ = Ê/c. Die beiden Feldkomponenten sind gleichphasig, orthogonal zueinander und zur Ausbreitungsrichtung. Energiedichten ρ_el = ε E_y²/2 und ρ_magn = B_z²/(2µ) sind zu jedem Raumzeitpunkt gleich. Energietransportdichte S_x = E_y B_z/µ ≥ 0, zugleich S_x = c(ρ_el + ρ_magn). Auch bei gleichzeitig negativen Feldkomponenten zeigt der Energietransport nach +x. Bei Nulldurchgang verschwindet er vorübergehend.

Das Modell zeigt keine Nahfelder, Erzeugungsmechanismen, Absorption, Polarisationseffekte, Dispersion oder Grenzflächen. Der Vergleich zweier idealisierter Medien ersetzt kein Fresnel-Modell.

## Prüfungen

```bash
python ausbreitung.py --test
python tests/test_reference.py
python tests/test_gui.py  # grafische Oberfläche; mindestens 1920 × 1080 für alle Screenshots
```

Siehe [TESTBERICHT.md](TESTBERICHT.md).

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/07_em_wellenausbreitung/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/07_em_wellenausbreitung/ausbreitung.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/07_em_wellenausbreitung/ausbreitung.py)
