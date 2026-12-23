# EW01 – Exkurs: Halbleiter und pn-Übergang (HTML-Prüffassung)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

## Start

Die Datei [simulation.html](simulation.html) direkt lokal in einem aktuellen Browser öffnen. Keine Installation, externen Bibliotheken, Schriftdateien, Server oder Netzwerkverbindungen notwendig. Die Verlinkung zum zentralen Portal ist lediglich Navigation, keine Laufzeitabhängigkeit.

## Bedienung

- Startansicht **pn-Übergang**: Spannung der Quelle −5 bis +5 V, Last 100 bis 10 000 Ω, Temperatur 250–350 K und symmetrische Dotierung (logarithmischer Regler, 10¹⁴ bis 10¹⁶ cm⁻³). Schieberegler und direkte Zahleneingaben mit Dezimalkomma oder Dezimalpunkt. Presets Sperren (−3 V), 0 V, Leiten (+3 V).
- Diodenkennlinie, Arbeitsgerade und Arbeitspunkt; eigene vergrößerte Sperrstromanzeige mit fA/pA/nA/µA-Skala; gleichzeitiges Teilchenbild und Potenzialbarriere. Kleine Lastspannungen werden in physikalisch sinnvoller wissenschaftlicher Schreibweise dargestellt. Quantitative Raumladungs- und Feldprofile über die Checkbox, nur im gültigen Modellbereich.
- Bei hoher tatsächlicher Diodenvorwärtsspannung, U_D > 0,25 V, wird keine quantitative Raumladungsbreite oder Restbarriere extrapoliert. Die Teilchen- und Barrierendarstellung ist dann ausdrücklich schematisch; zugehörige quantitative Profile sind gesperrt.
- Eigenleitung, n-Dotierung und p-Dotierung: Teilchenbild, Bändermodell, Ladungsträgerdichten und Animationsfunktion erhalten.
- Einweggleichrichter: Quell- und Lastspannung, Schaltung, synchrone Momentanwerte und Stromrichtung; Amplitude und Last einstellbar. Zeitregler 0–200 % und fortschreitender Kurvenaufbau. Tempo 1 bedeutet 5 s Bildschirmzeit je Periode. Start/Pause, Anfang und Startwerte.

## Physikalische Gleichungen

Die zugrunde gelegten Gleichungen und Parameterbereiche entsprechen der freigegebenen Python-Fassung. Repräsentatives idealisiertes Shockley-Modell mit Idealitätsfaktor η = 1,5, I_s(300 K,N₀) = 10⁻¹⁰ A; I_s(T,N) = I_s(300 K,N₀) (n_i(T)/n_i(300 K))² · N₀/N. Der Strom ergibt sich durch gemeinsame numerische Lösung von:

    I = I_s [exp(U_D / (η U_T)) − 1]
    U_T = k_B T / q
    U_q = U_D + R I

Positive Diodenspannung U_D = V_p−V_n, positiver technischer Strom von p nach n. Der Einweggleichrichter verwendet dieselbe Lastgleichung für U_q(t) = Û_q sin(2πft), f = 1 Hz. Der kleine Sperrstrom wird weder im Modell noch in der Wertausgabe künstlich auf null gesetzt.

Das Coulomb-/Poisson-Raumladungsmodell für den symmetrischen Silizium-pn-Übergang verwendet U_bi = 2 U_T ln(N/n_i), w = √[4 ε (U_bi−U_D)/(qN)] (N in m⁻³) sowie E_x = (qN/ε) max(0,w/2−|x|). Die Elektronen-Potenzialbarriere entspricht dem räumlichen Integral der Feldstärke (in eV). Die Näherung wird ausschließlich für U_D ≤ 0,25 V und positive Barriere genutzt.

## Abgrenzung

Keine reale Bauteilmessung oder Kalibrierung, kein Durchbruch, keine Sperrschichtkapazität/Erwärmung, keine dynamische Rekombination/Ladungsspeicherung. Die Ladungsträgersymbole und ihre Bewegungen sind didaktisch-schematisch, nicht maßstäblich und keine individuellen physikalischen Bahnen.

## Abweichungen zur Python-Darstellung

- SVG und responsives Browserlayout anstelle Tk/Matplotlib. Die Sperrstrom-Vergrößerung wurde als eigenes benachbartes Diagramm umgesetzt, damit Arbeitsgerade und Diodenkennlinie nicht verdeckt werden. Die mathematischen Gleichungen und die tatsächlichen Betriebsarten sind unverändert.
- Physikalische Größen in kursiver Schrift, Einheiten aufrecht, echte Indizes und Dezimalkommas; geometrische Teilchensymbole.
- Bildschirmanpassung, Zeichen- und Animationsrate sind browserabhängig. Die Zeitwerte nutzen weiterhin die gleiche normierte Zeit/Tempo-Konvention.

Python-Referenz: SHA-256 `7a6f875eec50d479b1bb536d463ab5b4c674dddb3f2b5f44733d659cd644fd86`. **78/78 Prüfgruppen bestanden**, einschließlich 28 tatsächlicher Screenshots. Prüfergebnisse siehe [TESTBERICHT_HTML.md](TESTBERICHT_HTML.md).

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/01_halbleiter_pn_uebergang/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/01_halbleiter_pn_uebergang/halbleiter_pn_uebergang.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/01_halbleiter_pn_uebergang/halbleiter_pn_uebergang.py)
