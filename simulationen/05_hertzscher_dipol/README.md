# 05 – Hertzscher Dipol: Ladungs- und Stromverteilung

Kursstufe JG1/JG2, Elektromagnetische Wellen, Unterrichtsskript §1.2–1.3 (PDF S. 27–29; Skript S. 1-21–1-23). Eigenständig ausführbare Python-Version. Veröffentlichung am 23.12.2026 freigegeben.

## Start

Python 3 mit Tkinter, NumPy und Matplotlib (inklusive Pillow):
```bash
python -m pip install numpy matplotlib
python 05_Hertzscher_Dipol.py
```
Modelltests: `python 05_Hertzscher_Dipol.py --test`. Zusätzliche unabhängige Referenzprüfung: `python test_reference.py` (NumPy). `test_gui.py` bedient das tatsächliche Tkfenster und erstellt Screenshots. Linux-Testumgebung: Xvfb; `test_entrypoint.sh` prüft zusätzlich den unmittelbaren Programmstart.

## Fachliches Modell

Der Name „Hertzscher Dipol“ folgt dem Unterrichtsskript. Die Simulation modelliert einen ideal dünnen linearen offenen Drahtresonator mit Gesamtlänge L (nicht den infinitesimal kurzen Hertzschen Dipol aus der Antennentheorie). Endeffekte, Drahtdurchmesser, Verluste und reale Einspeiseimpedanz werden bewusst vernachlässigt. Die Grundmode hat λ = 2L. Optional sind die ungeraden zentrumsgekoppelten Moden n = 3 und 5 auswählbar; sie besitzen ein Strommaximum in der Mitte. Andere zulässige Eigenmoden eines idealen offenen Drahts mit Stromknoten in der Mitte werden bei der hier angenommenen zentrischen Stromeinspeisung nicht angeboten.

Bei Ortskoordinate −L/2 ≤ x ≤ L/2, positives I in +x-Richtung, c₀ = 299792458 m/s, k = nπ/L, ω = c₀k, f = n c₀/(2L):
- I(x,t) = Î cos(kx) cos(ωt).
- Ladung pro Länge λ_q(x,t) = (Î/c₀) sin(kx) sin(ωt).
- ∂λ_q/∂t = −∂I/∂x (Kontinuitätsgleichung), keine willkürliche Spannungskurve.
- Stromknoten an beiden Enden, Ladungsbäuche dort. In der Grundmode Strombauch in der Mitte. Die Ladungs- und Stromschwingung stehen zeitlich in Quadratur.
- Ladung auf der rechten Drahthälfte Q_rechts = (Î/ω) sin(ωt), Q_links = −Q_rechts. Der Gesamtleiter bleibt in diesem Modell neutral. Die Ableitung von Q_rechts ist der Strom in der Mitte.
- Strom I in A, Ladungsdichte λ_q in nC/m und integrierte Halbladung Q in nC. Ladungsdichte und elektrische Spannung werden nicht gleichgesetzt. Die im Skript gezeigten Glimmlampennachweise werden qualitativ als Hinweis auf Ladungsbäuche besprochen, nicht als Spannungsmessung berechnet.

Die zwei lokalen normierten Nachweiswerte am Messpunkt entsprechen der quadratischen Stromamplitude (Î_P/Î)² und der Betragsamplitude der Ladungsdichte |λ̂_q,P|/(Î/c₀). Sie sind didaktische Kenngrößen, keine reale Glimmlampen-/Stromlampenkennlinie.

## Teleskop-Empfänger und relative Helligkeit

Ein zweiter idealer Empfänger in seiner Grundmode mit Gesamtlänge L_R hat f_R = c₀/(2L_R). Eine Empfangsabstimmung maximiert das relative normierte Lampenmaß bei f=f_R. Winkel α ist der Winkel zwischen Empfängerachse und der angenommenen linear polarisierten elektrischen Fernfeldrichtung (parallel zur Senderachse im betrachteten Breitstrahl-Fernfeld). Das Modell setzt bewusst
η = cos²(α)/(1 + [2 Q_R(f/f_R−1)]²), Q_R=8 (fest).

η ist ein rein illustratives dimensionsloses normiertes Empfangsmaß bei gleicher Senderamplitude. Es berechnet weder realen Lampenstrom, Strahlungsleistung, Reichweite noch eine Antennencharakteristik. Die beiden Symbole sind nebeneinander angeordnet, ohne tatsächlichen räumlichen Ortsbezug, ausdrücklich keine Annahme eines Empfängers auf der Senderachse. Nahfeldkopplung, reale Hertz-Funkenstrecke, Spannungsversorgung oder Schaltung werden nicht modelliert. Das Senderbild zeigt qualitative lokale Ladungszeichen und Stromrichtungen, keine E- oder B-Feldlinien.

## Bedienung

Länge L, Empfängerlänge L_R, Stromamplitude Î, Orientierung α und relative Messpunktposition x_P/L per Regler und direkter Zahleneingabe. Abstimmbutton setzt L_R = λ/2, Orientierungsbutton schaltet zwischen parallel und senkrecht. Ortsdiagramme für I und λ_q mit optionalen Amplitudenhüllen; Messpunkt über Regler oder Klick in Ortsdiagramme. Zwei synchrone progressive Zeitdiagramme am Messpunkt und frei wählbare Zeitfenster (1, 2, 4 Perioden). Start/Pause, Anfang, Startwerte sowie direkte Phasenmomente T/4, T/2 und 3T/4. Tempo 1: eine Periode in zwei realen Sekunden; die Achsen zeigen weiterhin physikalische Zeit in ns. Änderung von Sendermode, Senderlänge oder Stromamplitude setzt die Zeit zurück; Messpunkt-/Empfängeränderungen behalten die Phase.

Deutsche Oberfläche, Dezimalkomma, Zehnerpotenzen, echte Indizes und einheitliche Sans-Schrift. Optimiert für Unterrichts-PCs; Bildschirm- und Funktionstests im Testbericht.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/05_hertzscher_dipol/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/05_hertzscher_dipol/05_Hertzscher_Dipol.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/05_hertzscher_dipol/05_Hertzscher_Dipol.py)
