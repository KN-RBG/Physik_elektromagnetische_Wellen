# 05 – Hertzscher Dipol: Ladungs- und Stromverteilung – HTML-Version

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal speichern und in einem modernen Browser öffnen. Keine Installation oder Netzwerkverbindung erforderlich. Der Portal-Link wird nur bei ausdrücklichem Anklicken aufgerufen.

## Bedienung

- Grundmode und ungerade 3./5. Harmonische auswählen; Senderlänge, Empfängerlänge, Stromamplitude, Empfängerorientierung und relativen Messpunkt über Schieberegler oder Zahlenfelder ändern.
- Die beiden Ortsdiagramme sind anklickbar, um den Messpunkt zu wählen. Zeitdiagramme zeigen dessen synchronen aktuellen Verlauf.
- Amplitudenhüllen ein-/ausblenden; Zeitfenster von 1, 2 oder 4 Perioden wählen. Start/Pause, Anfang, Startwerte und Tempo steuern den fortschreitenden Zeitverlauf; 1 Tempo-Einheit entspricht einer Periode in zwei realen Sekunden.
- T/4, T/2 und 3T/4 springen zum jeweiligen Phasenmoment und pausieren. Senderparameter setzen die Zeit zurück; Änderungen an Messpunkt und Empfänger erhalten die Senderphase.
- „Empfänger abstimmen“ setzt L_R = L/n = λ/2. „Parallel / senkrecht“ wechselt die Ausrichtung. Die Lampenhelligkeit ist eine qualitative normierte Anzeige eines didaktischen Fernfeldmodells (keine reale Leistung, keine räumliche Position des Empfängers).

## Modell

Der ideale dünne lineare Drahtresonator übernimmt dieselben Gleichungen, Parametergrenzen und physikalischen Annahmen wie der freigegebene Python-Prototyp:
k = nπ/L, ω = ck, f = nc/(2L), λ = 2L/n; I(x,t) = Î cos(kx) cos(ωt), λ_q(x,t) = (Î/c) sin(kx) sin(ωt). Die Ladungsdichte ist keine Spannung. Der positive Strom zeigt in positive x-Richtung. Die Ladung der rechten Dipolhälfte ist Q_rechts = Î/ω sin(ωt); links gilt die Gegenladung. Beim idealisierten Empfänger ist die relative Anzeige cos²(α)/[1+(2·8·(f/f_R−1))²] mit f_R=c/(2L_R); bei exakt 90° erlischt die Anzeige. Eine reale Feldverteilung, Rückwirkung und Empfangsleistung werden nicht simuliert.

## Prüfung und Reproduktion

`tests/test_html.py` mit NumPy, Playwright, Chromium und freigegebenem Python-Prototyp ausführen. Beispiel aus der Arbeitsablage:

```bash
CHROMIUM_PATH=/pfad/zu/chromium python kapitel-em-wellen/html05/tests/test_html.py
```

Die Referenz liegt im benachbarten Python-Ordner bzw. kann unter `hertzscher_dipol.py` oder dem ursprünglichen Dateinamen neben die HTML-Datei gelegt werden. Sie wird bytegenau per SHA-256 überprüft. Weitere Informationen in TESTBERICHT_HTML.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/05_hertzscher_dipol/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/05_hertzscher_dipol/05_Hertzscher_Dipol.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/05_hertzscher_dipol/05_Hertzscher_Dipol.py)
