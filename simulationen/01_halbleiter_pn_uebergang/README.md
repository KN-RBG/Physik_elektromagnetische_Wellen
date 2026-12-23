# 01 – Exkurs: Halbleiter und pn-Übergang

**Status:** Python-Prototyp entwickelt und getestet; persönliche Freigabe ausstehend. HTML und Veröffentlichung stehen aus.

## Unterrichtsbezug

Skript „Elektromagnetische Wellen“, Exkurs zu Abschn. 1.1, PDF-Seiten 8–15 bzw. Skript 1-2 bis 1-9. Die Simulation wiederholt Eigenleitung, n- und p-Dotierung, Bändermodell und die Diode. Die n-Seite ist wie im Skript links, die p-Seite rechts. Die positive Diodenspannung ist U_pn = V_p − V_n.

## Physikalisches Modell

Silizium, Temperatur 250–350 K; Boltzmann-Näherung, näherungsweise konstante Bandlücke E_g = 1,12 eV. Intrinsische Dichte n_i bei 300 K = 10¹⁰ cm⁻³, Näherung n_i(T) = n_i(300 K) (T/300 K)^(3/2) · exp[−E_g/(2 k_B) · (1/T−1/(300 K))]. E_g und k_B werden in konsistenten Einheiten verwendet. Elektronen und Löcher entstehen paarweise; bei endlicher Temperatur sind beide vorhanden.

Vollständig ionisierte, flache Donatoren bzw. Akzeptoren, Dichte N = 10¹⁴ bis 10¹⁶ cm⁻³. In neutralem n-dotiertem Material n−p=N, in p-dotiertem Material p−n=N, zudem n·p=n_i². Donatorionen sind positiv, Akzeptorionen negativ; die Ionen sind ortsfest. Mehrheits- und Minderheitsträger werden aus der Ladungsneutralität und dem Massenwirkungsgesetz berechnet.

Beim abrupten, symmetrisch dotierten pn-Übergang gelten in Raumladungsnäherung:

    U_bi = 2(k_BT/q) ln(N/n_i)
    U_RLZ = U_bi − U_pn
    w = √[4 ε U_RLZ/(q N)]
    ρ = +qN auf −w/2 < x < 0; ρ = −qN auf 0 < x < w/2
    E_x = (qN/ε) · max(0, w/2 − |x|)

In den Formeln mit ε, Feld und Länge wird N in m⁻³ umgerechnet. ε = 11,7 ε₀. Das Feld zeigt von der positiven Donatorraumladung (n) zur negativen Akzeptorraumladung (p); elektrische Drift kompensiert im Gleichgewicht die Diffusion. Löcher bewegen sich jeweils entgegengesetzt zu Elektronen. Die Raumladungszone wird bei U_pn > 0 schmaler und bei U_pn < 0 breiter. Technische Stromrichtung ist in Durchlassrichtung von p nach n, in Sperrrichtung von n nach p (kleiner Minderheitsträgerstrom, nicht exakt null). Ein vollständiger Abbau der Raumladungszone wird nicht behauptet. Der Spannungsbereich −1 bis +0,25 V ist bewusst begrenzt, damit die vereinfachte Näherung im ausgewählten Parameterbereich eine positive Barriere behält. Kein quantitatives I-U-Modell, keine Durchbruch-, Rekombinations- oder Transientenberechnung.

## Bedienung

Auswahl Eigenleitung, n-Dotierung, p-Dotierung oder pn-Übergang; Temperatur, logarithmischer Dotierstoffregler mit direkter Zahleneingabe, Diodenspannung und Tempo. Die relevanten Regler werden automatisch aktiviert. Drei Spannungspresets, Animation starten/pausieren, Startwerte. Bändermodell und logarithmische Ladungsträgerdichten in den Materialmodi; Raumladungsdichte und Feldstärke am Übergang. Schematische Teilchensymbole veranschaulichen die Mehrheitsträger, nicht die tatsächlichen Größenverhältnisse oder Teilchenbahnen. Nur mobile Symbolpositionen werden animiert; Ionenpositionen bleiben bei festen Materialparametern konstant. Das Teilchenbild skaliert die Raumladungsbreite bei festen Parametern relativ zur Sperrbreite; die Diagramme verwenden physikalische SI-Einheiten.

## Ausführung

Python 3, Tkinter, NumPy und Matplotlib. Installation bei Bedarf: `python -m pip install numpy matplotlib`.
`python halbleiter_pn_uebergang.py` (bzw. lokaler Name `01_Halbleiter_pn_Uebergang.py`).

Selbsttest: `python halbleiter_pn_uebergang.py --test`. Unabhängige Prüfung mit SciPy: `python tests/reference_test.py`. GUI-Test: `python tests/test_gui.py` auf sichtbarem Desktop oder `bash tests/run_gui_tests.sh` (Xvfb).

## Testergebnisse

6/6 Modelltests, 125 unabhängige 50-stellige Dezimalreferenz-/Quadraturfälle (statische Größen max. relative Abweichung 3,78 · 10⁻¹⁵; numerische Feldableitung 7,27 · 10⁻¹²), 68/68 reale GUI-Prüfgruppen und zwölf finale, einzeln visuell geprüfte Screenshots. Keine native Windows-Prüfung.

## Prüfunterlagen

- [Python-Prototyp](halbleiter_pn_uebergang.py)
- [Testbericht](Testbericht.md), [PDF](tests/EW01_Testbericht.pdf)
- [Eigenleitung](tests/EW01_Eigenleitung_1366x768.png), [n-Dotierung](tests/EW01_n_Dotierung_1366x768.png), [p-Dotierung](tests/EW01_p_Dotierung_1366x768.png)
- [Gleichgewicht](tests/EW01_pn_Gleichgewicht_1366x768.png), [Durchlass](tests/EW01_pn_Durchlass_1366x768.png), [Sperrrichtung](tests/EW01_pn_Sperrrichtung_1366x768.png), [kompaktes PC-Fenster](tests/EW01_pn_Gleichgewicht_1000x660.png)
