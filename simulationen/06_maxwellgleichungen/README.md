# EW06 – Zeitlich veränderliche Felder und Maxwellgleichungen

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Unterrichtskapitel Elektromagnetische Wellen, Kursstufe JG1/JG2, Skript 1.4 (PDF S. 29–31). Die vier Maxwellgleichungen werden in jeweils geeigneten idealisierten Teilmodellen sichtbar. Die zeitlichen Modelle bauen die Diagramme bis zum aktuellen Zeitpunkt auf; sie sind keine vollständigen gekoppelten Maxwell-Lösungen und zeigen noch keine Wellenausbreitung.

## Ausführung

```bash
python maxwellgleichungen.py
```

Voraussetzungen: Python 3, Tkinter, NumPy, Matplotlib (ab 3.6 empfohlen). Keine zusätzlichen Dateien, keine Internetverbindung erforderlich. Windows/Linux/Mac mit installiertem Tk möglich; tatsächlich getestet unter Linux/X11 in einem virtuellen Display.

## Bedienung

- Auswahl der vier Maxwellgleichungen im Feld links oben.
- Einzelladung/Dipol bzw. Sinus, konstanter Verlauf oder lineare Rampe; Parameter als Schieberegler und direkte Zahleneingaben mit Dezimalkomma oder Dezimalpunkt; Eingabe mit Enter oder beim Verlassen übernehmen.
- Für die zeitlichen Modi: Start/Pause, Anfang, Startwerte, Zeitfortschritt 0–200 % und Wiedergabetempo. Tempo 1 bedeutet 5 s Bildschirmzeit je Periode; 100 % entspricht einer Periode. Beim Ändern der Frequenz bleibt der normierte Zeitfortschritt erhalten. Die Rampe läuft von minus nach plus innerhalb einer Periode und bleibt danach konstant; am Knick wird die rechtsseitige Ableitung verwendet.
- Blaue Magnetfelder, rote elektrische Felder, grüne gestrichelte Messkontur. Positiver Umlauf gegen den Uhrzeigersinn beim Blick aus +z-Richtung, axial Kreis mit Punkt: aus der Ebene; Kreis mit Kreuz: hinein. Die Zeichen bestehen aus geometrischen Linien/Kreisen, nicht aus Schriftzeichen.

## Teilmodelle und Grenzen

1. **Elektrisches Gauß-Gesetz:** Coulomb-Feld einzelner Punktladungen oder eines statischen Dipols mit Abstand 16 cm. Gauß-Kugel um die erste Ladung; der Nettofluss entspricht der eingeschlossenen Ladung geteilt durch ε₀ und verschwindet, sobald beide gegengleichen Ladungen eingeschlossen sind. Eine von einer nichtnulligen Punktladung durchstoßene Kugelfläche ist im Punktmodell nicht definiert. Pfeillängen qualitativ komprimiert zur besseren Darstellung, Quellen selbst als farbige Ladungssymbole.
2. **Magnetisches Gauß-Gesetz:** homogen magnetisierte Kugel (grau dargestellt, Radius a = 5,5 cm) mit innen homogenem Magnetfeld B₀ und außen exaktem Punktdipolfeld. Das Vorzeichen von B₀ bestimmt die Zuordnung von Nord- und Südpol sowie alle Feldpfeilrichtungen. Die acht sichtbaren Feldlinien sind analytische, vollständig geschlossene Kurven: außen r = L sin²θ (mit L = äquatorialem Maximalradius je Linie); innerhalb der Kugel gerade, achsenparallele Segmente. An der Oberfläche ist die Normalkomponente stetig; die tangentiale Komponente besitzt den physikalisch zulässigen Sprung durch den gebundenen Oberflächenstrom. Für die grüne konzentrische Gauß-Kugel gilt B_n = B₀ cosθ innen bzw. B₀(a/r)³ cosθ außen. Die Flüsse der beiden Halbkugeln sind ±πr²B₀ (innen) bzw. ±πa³B₀/r (außen); Summe null. Die Kugelmagnet-Anordnung ersetzt das vorherige glatte dipolähnliche Modell mit numerischem Streamplot, dessen Darstellung an den Plotgrenzen und nahe der Neutralstellen missverständlich wirkte. Es wurde kein magnetischer Monopol eingeführt.
3. **Faraday:** axiales zeitvariables B-Feld in idealisiertem zylindrischen Bereich mit Radius R; außerhalb des Bereichs ist dessen axiale Feldkomponente im Modell null. Mit rechtshändiger Orientierung gilt Eφ = −(dBz/dt) min(r,R)²/(2r), für r = 0 Grenzwert 0. Die Umlaufspannung ist U_ind = 2πr Eφ; das angegebene Vorzeichen gilt für die feste positive Konturorientierung, nicht als Spannung zwischen zwei skalaren Potentialen in einem Wirbelfeld.
4. **Ampère-Maxwell:** quasistatischer Plattenkondensator mit kreisförmigen Platten (vernachlässigte Randfelder); im Plattenspalt ist E_z zeitabhängig und homogen. Verschiebungsstromdichte j_D = ε₀ dE_z/dt; eingeschlossener Verschiebungsstrom I_D(r) = j_D π min(r,R)²; Bφ = μ₀ I_D(r)/(2πr), Grenzwert null auf Achse. Die Leitungsströme in den Zuleitungen sind gleich dem gesamten Verschiebungsstrom I_D = j_D πR²; eine kleinere Kreisfläche im Spalt umfasst entsprechend nur einen Teil. Die Skizze zeigt zwei entgegengesetzt geladene Platten sowie die Richtung des Leitungsstroms. Sie ist nicht als exakte Geometrie aller Stromwege außerhalb des Plattenspalts zu verstehen.

Konstante Felder lassen hier nur den jeweiligen **zeitlichen Ableitungsterm** verschwinden; das bedeutet nicht, dass andere Quellen wie stationäre Ladungen oder Ströme keine Felder erzeugen. Allgemein gilt eine Beziehung zur Rotation beziehungsweise Divergenz der Felder, nicht die bloße Gleichsetzung einer zeitlichen Ableitung mit dem anderen Feld. Verzögerung, Strahlung, Rand- und Materialeffekte werden bewusst nicht berechnet.

## Prüfung

```bash
python maxwellgleichungen.py --test
python test_gui.py
```

Zweiter Befehl benötigt ein laufendes grafisches X11-Display (Pillow ImageGrab für Screenshots). Siehe `TESTBERICHT.md`, `model-tests.log`, `gui-tests.log` und Screenshots.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/06_maxwellgleichungen/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/06_maxwellgleichungen/maxwellgleichungen.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/06_maxwellgleichungen/maxwellgleichungen.py)

## V1.1 – Farbstandard der Magnetpole (25.12.2026)

Persönlich zur Veröffentlichung freigegeben. Nordpol bleibt rot, Südpol-Beschriftung des Kugelmagneten grün (#21815e). Feldlinien bleiben blau, Kugel grau, elektrische Farben, Modelle, Bedienung und Download-URLs unverändert. 30/30 Python-Modelltests und 6/6 tatsächliche Tk-Darstellungsprüfgruppen bestanden (beide Polungen, Nullfeld, blaue Feldlinien, keine Callback-Ausnahme). Native Windows-Prüfung nicht erneut durchgeführt. Die vorherigen Screenshots und Prüfberichte dokumentieren V1.0.

Aktuelle Python SHA-256 V1.1: 609f47549f89b78392a2f421e8c6d966743232d8597d4123ee45fb78fa1a672d
