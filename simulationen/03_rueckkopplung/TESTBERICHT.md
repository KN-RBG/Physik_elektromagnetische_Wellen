# EW03 – Fach- und Testbericht

## Didaktische und fachliche Grundlage

Das Unterrichtsskript § 1.1, PDF-Seiten 18–23, behandelt die Meißnersche Rückkopplung und die Dreipunktschaltung. Entscheidend ist die Rückführung eines induktiven Spannungsanteils auf die Basis des vorgespannten NPN-Transistors: Bei passender Polarität wird dieser leitend, sodass Energie aus einer Gleichspannungsquelle den gedämpften Schwingkreis erhält. Die Induktionsspannung ist proportional zur Stromänderung, nicht zum Strom selbst. Im verlustarmen Fall ist sie nahe den Extremwerten der Kondensatorladung maximal. Die Dreipunktschaltung gewinnt den AC-Anteil am Spulenabgriff (Punkt 3 am DC-Potential); der Koppelkondensator blockiert den DC-Anteil.

Beide Prinzipschaltbilder bilden die wesentlichen Komponenten nach den Skriptseiten ab. Die numerische Reduktion ist für beide gleich; sie behandelt die Phasensteuerung am Resonator ausdrücklich unabhängig von einer konkreten Transistorkennlinie, der Wicklungszahl, dem Kopplungsgrad oder der Versorgungsspannung. Sie ist **kein** SPICE-, BJT-, Hochfrequenz- oder apparatespezifisches Dimensionierungsmodell. Die festen Kondensator-Plus-/Minuszeichen bezeichnen die positive Spannungsbezugsrichtung, nicht den momentanen Ladungszustand.

## Physikalisches Modell

Konvention: $U_\mathrm{C}$ positiv in Richtung der äußeren Ladespannung, $I$ positiver Entladestrom des Kondensators durch die Spule. $I_\mathrm{zu}\ge0$ ist der aus der Gleichspannungsversorgung modellierte Speisestrom. $R$ ist der effektive serielle Verlustwiderstand des Resonatormodells. Es gilt

$$C\dot U_\mathrm{C}=I_\mathrm{zu}-I,\qquad L\dot I=U_\mathrm{C}-RI,$$
$$E_\mathrm{el}=\tfrac12 C U_\mathrm{C}^2,\quad E_\mathrm{mag}=\tfrac12 LI^2,\quad E=E_\mathrm{el}+E_\mathrm{mag}.$$

Die dargestellte normierte Rückkopplungsspannung ist $U_\mathrm{ind}=\sigma L\dot I=\sigma(U_\mathrm{C}-RI)$, mit $\sigma=+1$ (Mitkopplung), $0$ (aus) oder $-1$ (Gegenkopplung). Die reale Induktionsspannung/Basisänderung hätte zusätzlich einen wicklungs- bzw. schaltungsabhängigen Faktor. Die Rückführungsrichtung ist im Meißner-Prinzip durch Wicklungspunkte und in der Dreipunktschaltung durch die AC-Abgriffphase erläutert.

Für die effektive positive Speisestromstärke wird das Signal auf die entsprechende Ladungsphase begrenzt:
$$g=\min\{\max[\sigma(U_\mathrm{C}-RI),0],\,\max(\sigma U_\mathrm{C},0)\},$$
$$I_\mathrm{zu}=\frac{2RG}{Z_0^2(1+E/E_\mathrm{sat})}g,\qquad Z_0=\sqrt{L/C},\quad E_\mathrm{sat}=\tfrac12 C(1\,\mathrm{V})^2.$$

$G$ ist die dimensionslose einstellbare Rückkopplungsstärke. Die Begrenzung ist ein didaktisches Modell für die wirksame Speisung in einer Ladungshalbwelle. Sie sorgt bei Mitkopplung für $P_\mathrm{zu}=U_\mathrm{C}I_\mathrm{zu}\ge0$ ausschließlich in der positiven Ladungsphase; bei falscher Polung führt der gleichgerichtete Speisestrom zu negativer Nettoarbeit am LC-Kreis. Dies bedeutet Energieentnahme durch den idealisierten aktiven Zweig, **nicht** das physische Aufladen der Gleichspannungsquelle. Der positive Energiezufluss sinkt relativ zur Amplitude mit wachsendem $E$ (Sättigung), sodass genügend kräftige Mitkopplung bei schwacher Dämpfung die Verluste ausgleichen kann. Zu kleine Verstärkung erhält die Schwingung nicht. Bei sehr schwachen Verlusten kann der eingeschwungene Zustand innerhalb der dargestellten 16 Perioden noch nicht erreicht sein.

Die kleine Anfangsspannung 0,08 V (bei $I=0$) repräsentiert eine selbstangeregte Anfangsstörung; der Nullzustand ohne Störung bleibt exakt Null. **Es gibt keinen externen periodischen Antrieb oder zeitabhängigen Schaltgeber.** Das Signal und die Speiseimpulse entstehen ausschließlich aus dem aktuellen Zustand des Schwingkreises. Die ideale Thomson-Periodendauer $T_0=2\pi\sqrt{LC}$ wird angezeigt; die tatsächliche Schwingungsperiode kann durch Dämpfung und Rückführung geringfügig davon abweichen.

Momentan gilt
$$\dot E=P_\mathrm{zu}-P_R,\qquad P_R=RI^2.$$
Die aufsummierte Arbeit wird nach Richtung getrennt: $W_\mathrm{zu}=\int\max(P_\mathrm{zu},0)dt$, $W_\mathrm{ab}=\int\max(-P_\mathrm{zu},0)dt$, $W_R=\int P_Rdt$. Damit $E=E_0+W_\mathrm{zu}-W_\mathrm{ab}-W_R$. Angezeigt werden die physikalischen Größen in V, mA, ms, µJ und mW.

Numerik: RK4 mit 256 Integrationsschritten je idealer Periode und zustandsabhängiger Rückführung, normiert mit $\tau=t/\sqrt{LC}$ und $Z_0I$; 4097 Stützstellen über 16 ideale Perioden. Die drei Arbeitsintegrale werden im selben RK4-Schritt integriert.

## Tatsächlich ausgeführte Prüfungen

- **11/11 Modelltests** (Log `tests/model-tests.log`): Anfangswerte, Phasenbezug der Induktion, Speisebegrenzung, Nullzustand ohne externe Erregung, Energiebilanz, Abklingen ohne Rückkopplung, falsche Polarität, Wachstum/Sättigung, zu schwache Rückkopplung, Thomson-Grenzfall und Modellgleichheit beider Prinzipschaltungen.
- **12 unabhängige DOP853-Referenzfälle**, je 4097 Zeitpunkte, insgesamt 49.164 Vergleichszeitpunkte. Adaptiver SciPy-Integrator in SI-Einheiten mit enger Toleranz als unabhängige Referenz. Maximaler absoluter Spannungsfehler 7,335 · 10⁻⁵ V, Stromfehler 6,409 · 10⁻⁴ mA, Arbeitsfehler 4,263 · 10⁻⁵ µJ; maximaler Energiebilanzrest 1,604 · 10⁻⁷ µJ. Log `tests/reference-tests.log`.
- **40/40 tatsächliche Tk-GUI-Prüfgruppen** (Log `tests/gui-tests.log`): native Regler und Eingaben der fünf Parameter, ungültige Werte, beide Schaltungsarten und drei Rückkopplungszustände, Anfangsphase, progressive Diagramme, Phasenansicht, Zeitregler, Start/Pause, Tempoerhalt, automatisches Ende, Anfang, vollständiger Reset und keine Callback-Ausnahmen.
- **Acht echte Bildschirmaufnahmen** (1320 × 716, 1000 × 645 und 1800 × 950) auf einem virtuellen Linux/X11-Desktop aufgenommen, persönlich visuell kontrolliert. Stromachse rechts statt anfänglicher Überlagerung links, kompakte Diagrammbeschriftungen und Zwei-Perioden-Phasenansicht nach Sichtprüfung ergänzt und vollständig erneut getestet. Phasenbild zeigt Speisestromimpulse nahe positiver Kondensatoraufladung und Induktionsspannung etwa in Phase mit $U_\mathrm{C}$, während $I$ etwa um eine Viertelperiode versetzt ist.

## Grenzen und ausstehende Prüfungen

Nicht vorgegeben werden reale Transistorkennlinie, Schwellspannung, Kopplungsfaktor, Wicklungszahl, mechanische Leitungsverluste, Koppelkondensator-Übertragungsfunktion und reale Hochfrequenzparasiten. Schaltbilder sind didaktische Prinzipdarstellungen, keine quantitativ validierten Schaltungsmodelle. Die Versorgung liefert nur im Zustand passender Rückführung Stromimpulse; Energiearbeit wird auf Ebene des Schwingkreises bilanziert, nicht als vollständiger Versorgungsstromverbrauch. Persönlicher Windows-Praxistest ausstehend. HTML-Entwicklung erst nach persönlicher Python-Freigabe.

## Reproduzierbarkeit

`python rueckkopplung.py --test`, `python tests/test_reference.py` (zusätzlich SciPy). Für die GUI-Prüfung in echter oder virtueller X11-Umgebung: `python tests/test_gui.py`. Abhängigkeiten siehe README. Ausgeführte GUI-Prüfung verwendete Xvfb (1920 × 1080) und Pillow zur tatsächlichen Fensteraufnahme.
