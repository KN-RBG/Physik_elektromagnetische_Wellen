# 11 – Amplituden- und Frequenzmodulation (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

## Start

Datei `11_AM_FM.py` herunterladen und mit Python 3 starten. Benötigt NumPy, Matplotlib sowie Tkinter (unter Linux ggf. separat zu installieren). Keine Netzwerkverbindung, keine weiteren Projektdateien.

```bash
python 11_AM_FM.py
```

## Didaktische Nutzung

- Vergleiche zunächst AM mit Träger und FM bei gleicher Träger- und Nutzfrequenz. In FM bleibt die Amplitude konstant.
- Ändere den Modulationsgrad bei AM. Das Spektrum zeigt den Träger und die beiden Seitenbänder bei f_T ± f_N.
- Der eigene Modus „AM-Produkt (DSB-SC)“ zeigt das reine Produkt aus dem Skript: Der Träger wird unterdrückt. Die Betragshülle ist nicht das vorzeichenbehaftete Nutzsignal; am Nulldurchgang wechselt die Phase des Trägers.
- FM ist beim ersten Wechsel aus unveränderten Startwerten direkt im anschaulichen Beispiel geöffnet: Trägerverhältnis 6, β = 4, eine ganze Nutzperiode. „FM-Beispiel“ stellt diese Ansicht jederzeit wieder her, ohne Nutzfrequenz oder Trägeramplitude zu ändern. Grün kennzeichnet die dichten Abschnitte mit Momentanfrequenz über der Trägerfrequenz, Orange die weiten Abschnitte darunter. „Träger dazu“ blendet wahlweise die tatsächliche unmodulierte Referenz zeitgleich ein. Bei Nullhub entfällt die Markierung.
- Ändere β bei FM und beobachte den Frequenzhub Δf = β f_N, die Momentanfrequenz und die zusätzlichen Seitenbänder.
- Die Zeitdiagramme wachsen während des Abspielens synchron. „Ganzes Zeitfenster zeigen“ pausiert und zeigt alle Kurven im gewählten Fenster. „Anfang“ setzt die Zeit zurück; „Startwerte“ setzt sämtliche Einstellungen zurück.
- Die bewusst kleinen Frequenzen und ganzzahligen Trägerverhältnisse sind ein Lehrmodell. Das separate reale Zahlenbeispiel verwendet typische Trägerfrequenzen, ohne die schnellen Schwingungen tatsächlich abzutasten.

## Fachliches Modell

Nutzsignal n(t)=cos(ω_N t); Träger u_T(t)=Û_T cos(ω_T t).
Konventionelle AM: u=Û_T[1+m n(t)]cos(ω_T t), 0≤m≤1.
DSB-SC: u=Û_T m n(t)cos(ω_T t).
FM: u=Û_T cos(ω_T t+β sin(ω_N t)); f_i=f_T+β f_N cos(ω_N t).

FFT: 8 vollständige Nutzperioden, 16384 gleichmäßig verteilte Werte ohne doppelten Endpunkt, kohärentes Rechteckfenster, einseitiges lineares Spannungsspektrum (Innenbins verdoppelt, DC/Nyquist nicht). Frequenzauflösung f_N/8. Das Spektrum wird unabhängig vom fortschreitenden Zeitbild berechnet; dargestellt werden Spektrallinien ab 0,00001 V. Das Modell stellt keine Leistungsdichtespektren, Übertragungskanäle oder Empfänger dar.

## Prüfungen

`python 11_AM_FM.py --test` (7 Sollwerttests; siehe auch `model-tests.log`).
`python test_reference.py` (zusätzlich SciPy nötig; 282 Fälle).
`bash run_gui_tests.sh` (Linux-Testumgebung, virtuelles Display; 43 GUI-Prüfungen).
`bash test_entrypoint.sh` (direkter Start unter virtuellem Display).
Details: TESTBERICHT.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/11_modulation/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/11_modulation/11_AM_FM.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/11_modulation/11_AM_FM.py)
