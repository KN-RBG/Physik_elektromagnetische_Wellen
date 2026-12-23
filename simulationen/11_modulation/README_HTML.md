# 11 – Amplituden- und Frequenzmodulation – HTML-Version (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal speichern und in einem modernen Browser öffnen. Keine Installation oder Netzwerkverbindung erforderlich. Nur bei Anklicken des Portal-Links wird ein Internetzugriff benötigt.

## Didaktische Nutzung und Bedienung

- AM mit Träger, reines AM-Produkt (DSB-SC) und FM vergleichen. Bei DSB-SC ist der Träger unterdrückt; die Betragshülle ist nicht das vorzeichenbehaftete Nutzsignal.
- Nutzfrequenz, ganzzahliges Trägerverhältnis, Trägeramplitude, Modulationsgrad bzw. FM-Modulationsindex und Tempo über Schieberegler oder Zahlenfelder ändern.
- Die fünf Diagramme zeigen normiertes Nutzsignal, Träger, moduliertes Signal, echtes FFT-Spektrum sowie Amplitudenfaktor bzw. Momentanfrequenz.
- Zeitfenster 1, 2 oder 4 Perioden; Start/Pause, Anfang, Startwerte sowie „Ganzes Zeitfenster zeigen“ (pausiert nach Darstellung des kompletten gewählten Fensters). Die Zeitbilder wachsen synchron; Tempo 1 bedeutet eine Nutzperiode in zwei realen Sekunden.
- Beim ersten FM-Wechsel aus unveränderten Standardparametern erscheint das anschauliche einperiodige FM-Beispiel (Trägerverhältnis 6, β = 4). „FM-Beispiel“ stellt diese Ansicht jederzeit wieder her, ohne Nutzfrequenz oder Trägeramplitude zu ändern.
- Grün kennzeichnet verdichtete Wellenabschnitte mit Momentanfrequenz über der Trägerfrequenz, Orange die gedehnten Abschnitte darunter. „Träger dazu“ blendet den unveränderten Referenzträger ein. Nullhub hat keine farbigen Markierungen.
- Die bewusst kleinen Frequenzen und ganzzahligen Trägerverhältnisse sind ein Lehrmodell. Das separate reale Zahlenbeispiel verwendet typische Trägerfrequenzen, ohne schnelle Schwingungen tatsächlich abzutasten.

## Modell

AM: u=Û_T[1+m cos(ω_N t)]cos(ω_T t), 0≤m≤1.  
DSB-SC: u=Û_T m cos(ω_N t) cos(ω_T t).  
FM: u=Û_T cos(ω_T t+β sin(ω_N t)), f_i=f_T+βf_N cos(ω_N t).

FFT: tatsächlich berechnete Radix-2-FFT aus 16384 gleichmäßig verteilten Abtastwerten über 8 vollständige Nutzperioden; Endpunkt ausgeschlossen; Rechteckfenster, einseitiges lineares Spannungsspektrum (Innenbins verdoppelt, DC/Nyquist nicht). Frequenzauflösung f_N/8. Angezeigt werden Spektrallinien ab 0,00001 V; Berechnung aller FFT-Bins. Das Spektrum wird unabhängig vom fortschreitenden Zeitbild berechnet und bei unveränderten Parametern zwischengespeichert.

## Prüfung und Reproduktion

`tests/test_html.py` mit NumPy, SciPy, Playwright, Chromium und freigegebenem Python-Prototyp ausführen. Beispiel aus der Arbeitsablage:

```bash
CHROMIUM_PATH=/pfad/zu/chromium python kapitel-em-wellen/html11/tests/test_html.py
```

Der Referenzcode liegt im benachbarten Python-Ordner bzw. kann unter `am_fm.py` oder dem ursprünglichen Dateinamen neben die HTML-Datei gelegt werden. Er wird bytegenau per SHA-256 überprüft. Weitere Informationen in TESTBERICHT_HTML.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/11_modulation/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/11_modulation/11_AM_FM.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/11_modulation/11_AM_FM.py)
