# 01 – Exkurs: Halbleiter und pn-Übergang

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

## Unterrichtsbezug

Skript „Elektromagnetische Wellen“, Exkurs zu Abschn. 1.1, PDF-Seiten 8–15 bzw. Skript 1-2 bis 1-9. Die Simulation verbindet Eigenleitung, n- und p-Dotierung, Bändermodell und die Diode. Die Rückmeldung zur ersten Prüffassung („außer der unterschiedlich breiten Raumladungszone ...“) wird durch die neue Diodenkennlinie mit Arbeitspunkt und eine Anwendung als Einweggleichrichter aufgegriffen. n-Seite links, p-Seite rechts; positive Diodenspannung U_D = V_p − V_n, positiver technischer Strom von p nach n.

## Bedienung

- Startansicht **pn-Übergang**: Spannung der Quelle U_q von −5 … +5 V, Serienlast R = 100 … 10 000 Ω, Temperatur T = 250 … 350 K, logarithmisch einstellbare symmetrische Dotierung N = 10¹⁴ … 10¹⁶ cm⁻³. Schieberegler und direkte Zahleneingaben; Presets Sperren (−3 V), 0 V und Leiten (+3 V).
- Die blaue Diodenkennlinie und orange Arbeitsgerade schneiden sich im grünen Arbeitspunkt; Strom, Diodenspannung U_D und Lastspannung U_R sind gemeinsam sichtbar. Separater vergrößerter Sperrstrom-Plot mit passender fA/pA/nA/µA-Skala; kleine Lastspannungsabfälle werden in Zehnerpotenzschreibweise dargestellt.
- Gleichzeitig: Teilchenbild mit ortsfesten Donator-/Akzeptorionen, Mehrheits- und Minderheitsträgern, Raumladungszone und Richtung des Feldes; qualitative Stromanimation. Rechts: Elektronen-Potenzialbarriere. Bei hoher Vorwärtspolarisation sind Raumladungszone und Barriere **nur qualitativ** dargestellt, keine numerische Extrapolation. Die ursprünglichen Raumladungs- und Feldprofile sind über die Checkbox abrufbar, bei ungültigem Modellbereich werden sie ausdrücklich nicht berechnet.
- **Einweggleichrichter**: Wechselquelle mit f = 1 Hz, Amplitude 0 … 5 V, gleicher Diode und Last. Synchroner, progressiver Aufbau der Quell- und Lastspannung (0 … 2 Perioden), Momentanwerte und Stromrichtung im Schaltbild; kein Glättungskondensator. Manuell wählbarer Zeitfortschritt 0 … 200 %, Start/Pause, Anfang, Startwerte und Wiedergabetempo (Tempo 1: Periode in 5 s Bildschirmzeit).
- Eigenleitung und n-/p-Dotierung bleiben als eigene Modi mit Bändermodell, Ladungsträgerdichten und animierten Teilchensymbolen erhalten. Die Symbolanzahl ist qualitativ, nicht maßstäblich oder proportional zur tatsächlichen Ladungsträgerdichte.

## Physikalisches Modell

### Silizium und Dotierung

Boltzmann-Näherung, näherungsweise konstante Bandlücke E_g = 1,12 eV. Intrinsische Dichte n_i bei 300 K = 10¹⁰ cm⁻³, Näherung n_i(T) = n_i(300 K) (T/300 K)^(3/2) · exp[−E_g/(2 k_B) · (1/T−1/(300 K))]. E_g und k_B werden in konsistenten Einheiten verwendet. Elektronen und Löcher entstehen paarweise; vollständig ionisierte, flache Donatoren/Akzeptoren. In neutralem n-dotiertem Material n−p=N, in p-dotiertem Material p−n=N, zudem n·p=n_i². Donatorionen sind positiv, Akzeptorionen negativ; die Ionen sind ortsfest.

### Diode und Lastkreis

Repräsentatives idealisiertes Shockley-Modell mit U_T = k_B T/q, empirischem Idealitätsfaktor η = 1,5 und I_s = 10⁻¹⁰ A bei 300 K, N = 10¹⁵ cm⁻³. Vereinfacht I_s(T,N) = I_s(300 K,N_0) (n_i(T)/n_i(300 K))² · N_0/N; Geometrie, Diffusionsparameter und Lebensdauer ansonsten konstant. Keine Messdaten oder bauteilspezifische Kalibrierung.

    I = I_s · [exp(U_D/(η U_T)) − 1]
    U_q = U_D + R I
    U_R = R I

Die monotone Lastgleichung wird numerisch durch Bisektion gelöst, daher kein unphysikalisch unbegrenzt ansteigender Strom im realisierten Lastkreis. Die Kennlinie besitzt keine harte Schwellspannung. Bei −3 V ergibt sich ein kleiner negativer Sperrstrom; bei +3 V und 1 kΩ im Standardmodell etwa 2,342 mA und U_D≈0,658 V. Der Quellspannungsbereich ist ±5 V, der Lastwiderstand stets mindestens 100 Ω. Der Gleichrichter löst dieselbe Lastgleichung für U_q(t) = Û_q sin(2πft), f=1 Hz.

### Raumladungszone und Barriere

Beim abrupten, symmetrisch dotierten pn-Übergang gelten in Raumladungsnäherung **ausschließlich für U_D ≤ +0,25 V und U_bi − U_D > 0**:

    U_bi = 2(k_BT/q) ln(N/n_i)
    U_RLZ = U_bi − U_D
    w = √[4 ε U_RLZ/(q N)]
    ρ = +qN auf −w/2 < x < 0; ρ = −qN auf 0 < x < w/2
    E_x = (qN/ε) · max(0, w/2 − |x|)

In SI-Formeln N in m⁻³; ε = 11,7 ε₀. Feld von n nach p. Die relative Elektronen-Potenzialenergie (in eV) ist das Integral von E_x über x; sie wächst um U_RLZ in eV von n nach p. Drift und Diffusion kompensieren sich im Gleichgewicht; technische Stromrichtung p→n in Durchlassrichtung und n→p in Sperrrichtung. Bei U_D > 0,25 V wird die Raumladungsnäherung bewusst nicht fortgesetzt; es wird weder eine negative RLZ-Breite noch eine quantitativ vorhergesagte Restbarriere dargestellt. Das qualitative Bild hat keine maßstäblichen Achsen. Shockley-Modell ohne Durchbruch, Sperrschichtkapazität, Serienbahnwiderstand, Ladungsspeicherung, Erwärmung oder dynamische Rekombination; keine quantitative Aussage über ein reales Bauteil. Für den anschaulichen langsamen Gleichrichter sind diese Näherungen bewusst gewählt.

## Ausführung

Python 3, Tkinter, NumPy, Matplotlib, Pillow (für MathText-Labels).
`python halbleiter_pn_uebergang.py` (bzw. lokaler Name `01_Halbleiter_pn_Uebergang.py`).

Selbsttest: `python halbleiter_pn_uebergang.py --test`. Unabhängige Prüfung mit SciPy: `python tests/reference_test.py`. GUI-Test: `python tests/test_gui.py` auf sichtbarem Desktop oder `bash tests/run_gui_tests.sh` (Xvfb).

## Testergebnisse

15/15 Modelltests, 875 unabhängige Referenzfälle, 109/109 reale Tk-GUI-Prüfgruppen und 20 Screenshots bei drei Fenstergrößen. Keine native Windows-/macOS-Prüfung.

## Prüfunterlagen

- [Python-Prototyp](halbleiter_pn_uebergang.py)
- [Testbericht](Testbericht.md), [PDF](tests/EW01_Testbericht.pdf)
- [Diodenkennlinie Durchlass](tests/EW01_pn_Durchlass_1366x768.png), [Sperrrichtung](tests/EW01_pn_Sperrrichtung_1366x768.png), [Gleichgewicht](tests/EW01_pn_Gleichgewicht_1366x768.png)
- [Einweggleichrichter](tests/EW01_Gleichrichter_1366x768.png), [kompaktes PC-Fenster](tests/EW01_Gleichrichter_1000x660.png)
- [Eigenleitung](tests/EW01_Eigenleitung_1366x768.png), [n-Dotierung](tests/EW01_n_Dotierung_1366x768.png), [p-Dotierung](tests/EW01_p_Dotierung_1366x768.png)

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/01_halbleiter_pn_uebergang/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/01_halbleiter_pn_uebergang/halbleiter_pn_uebergang.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/01_halbleiter_pn_uebergang/halbleiter_pn_uebergang.py)
