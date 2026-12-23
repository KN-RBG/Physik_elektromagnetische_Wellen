# 07 – Ausbreitung elektromagnetischer Wellen (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

[simulation.html](simulation.html) herunterladen und direkt per Doppelklick im Browser öffnen. HTML, CSS, SVG und JavaScript befinden sich in einer einzigen Datei. Die Simulation benötigt keine externe Bibliothek oder Internetverbindung. Der optionale Portal-Link ist für den lokalen Betrieb nicht erforderlich.

## Bedienung

- Frequenz f, relative Permittivität ε_r, relative Permeabilität µ_r und elektrische Feldamplitude Ê über die synchronisierten Regler oder direkten Zahleneingaben einstellen.
- „Vakuum“ setzt ε_r und µ_r auf 1. „Wasser-Modell“ setzt ε_r = 81, µ_r = 1 bei unveränderter Frequenz. Die 81 ist ein idealisierter statischer Modellwert, kein frequenzunabhängiger realer Wasserwert.
- 3D-Feldbild: blaue elektrische Feldvektoren in y-Richtung, rote magnetische Feldvektoren in z-Richtung. Die verschieden dimensionierten Felder sind jeweils durch ihre Amplitude normiert. Grün zeigt den Messort und den Poynting-Vektor in +x-Richtung. Die 3D-Ansicht wird per Mausziehen (oder Pfeiltasten nach Fokussierung) gedreht; „3D-Ansicht zurücksetzen“ stellt die Ausgangsansicht wieder her.
- Räumliche Momentaufnahme in cm über zwei Wellenlängen, Zeitkurven in ns am Messort. Messort x/λ bzw. t/T direkt einstellen oder entsprechendes Diagramm anklicken; die Zeitkurven werden progressiv aufgebaut. Die Auslenkungen und physikalischen Energiewerte sind vorzeichenrichtig und zeitgleich ablesbar.
- „Start/Pause“, „Anfang“ und „Startwerte“. Tempo bedeutet simulierte Perioden pro realer Sekunde; die Zeitdarstellung ist bewusst Zeitlupe.
- Vergleich von Vakuum und Medium bei identischer Frequenz und normierter Amplitude. Es sind ausdrücklich zwei getrennte Medien, keine Grenzfläche oder reale Transmissions-/Reflexionsrechnung.

## Modell und Grenzen

Die HTML-Version folgt dem freigegebenen Python-Prototyp: ideale, nach +x laufende harmonische ebene Welle, E_y = Ê sin φ, B_z = B̂ sin φ, φ = 2π(t/T − x/λ), B̂ = Ê/c, c = c₀/√(ε_r µ_r), T = 1/f, λ = c/f. Energiedichten ρ_el und ρ_magn sind gleich; der Poynting-Fluss S_x = E_y B_z/µ ist auch bei gemeinsam negativen Feldwerten nicht negativ und verschwindet am Nulldurchgang. Homogenes, isotropes, lineares, verlustfreies und nicht dispersives Medium; keine Nahfelder, Erzeugungsmechanismen, Absorption oder Grenzflächen.

## Tests

Siehe [TESTBERICHT_HTML.md](TESTBERICHT_HTML.md) und [tests](tests/).

Die zugrundeliegende Python-Datei bleibt unverändert. Persönliche Prüfung der HTML-Fassung steht aus.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/07_em_wellenausbreitung/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/07_em_wellenausbreitung/ausbreitung.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/07_em_wellenausbreitung/ausbreitung.py)
