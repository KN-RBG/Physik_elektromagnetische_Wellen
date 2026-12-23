# 02 – Exkurs: Der Transistor als Schalter und Verstärker

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Grundlage: Unterrichtsskript *Elektromagnetische Wellen*, § 1.1, PDF-Seiten 16–17 (Arbeitsblatt „Funktionsweise Transistor“); NPN-Bipolartransistor in Emitterschaltung.

## Start

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter:

```bash
python -m pip install numpy matplotlib pillow
python transistor.py
```

Eigenständig lauffähige Datei ohne Netzwerkverbindung.

## Zwei Betriebsarten

- **Schalter:** Eingangsspannung, Versorgung, Basiswiderstand, Lampen-Ersatzwiderstand und Stromverstärkungsfaktor per Regler oder Zahleneingabe. „Sperren / Aus“ und „Schalten / Ein“ schalten die Lampe. Die normierte Helligkeit ist eine schematische Darstellung der Lastleistung $P_\mathrm{L}=R_\mathrm{L}I_\mathrm{C}^2$ bezogen auf die maximale Lastleistung, kein quantitatives Lampen- oder Lichtmodell. Laststrom durch Transistor wird mit kleinem Basisstrom gesteuert.
- **Verstärker:** Eingangsquelle mit sinusförmigem Signal $U_\mathrm{ein}(t)=U_\mathrm{AP}+\hat u_\mathrm{ein}\sin(2\pi t/T)$; einstellbarer Arbeitspunkt und Amplitude. „Arbeitspunkt mittig“ setzt die Eingangsspannung zwischen Schwell- und Sättigungsgrenze. Eingang und Ausgang (Kollektor gegen Emitter) erscheinen als fortschreitende Zeitdiagramme. Im aktiven Bereich ist der Ausgang invertiert und verstärkt. Sperre/Sättigung begrenzen den Ausgang auf $U_0$ bzw. 0,20 V (farbig markierte Übersteuerungsintervalle). Gestrichelt: linear fortgesetzte Ausgangskennlinie, falls der Arbeitspunkt aktiv ist. Anzeige der aktiven Kleinsignalsteigung, des tatsächlichen Hubverhältnisses (Spitze-Spitze) und der Sperr-/Sättigungs-Zeitanteile. Tempo, Phasenregler, Start/Pause, Anfang und automatischer Stopp nach drei Perioden.
- Bisherige statische Strom- und Spannungskennlinien, automatische Vergrößerung schmaler aktiver Bereiche, gesamte 0–10-V-Skala und anklickbarer Arbeitspunkt bleiben verfügbar; im Verstärkermodus die Option „Kennlinien“ aktivieren. Dann ist der statische markierte Arbeitspunkt die DC-Vorspannung, während die Schaltung den aktuellen Sinuszustand anzeigt.
- Technische Stromrichtung oder Elektronenfluss wählbar; das NPN-Schaltsymbol bleibt unverändert. „Startwerte“ setzt alle Parameter, Betriebsart, Anzeige und Zeit zurück.

## Fachphysikalisches Modell

Stückweise lineares NPN-Modell mit idealer Gleichspannungsquelle und ohmscher Last. Einheiten V, kΩ, mA und mW sind konsistent. Die Größen $U_\mathrm{BE}$ und $U_\mathrm{CE}$ werden stets vom zuerst genannten Anschluss gegen Emitter gemessen.

- Sperre: $U_\mathrm{ein}\le 0{,}70\,\mathrm{V}$; $I_\mathrm{B}=I_\mathrm{C}=I_\mathrm{E}=0$, $U_\mathrm{CE}=U_0$.
- Basisstrom bei Leitung: $I_\mathrm{B}=(U_\mathrm{ein}-0{,}70\,\mathrm{V})/R_\mathrm{B}$. Aktiver Bereich: $I_\mathrm{C}=\beta I_\mathrm{B}$.
- Sättigung bei $I_{\mathrm{C,max}}=(U_0-0{,}20\,\mathrm{V})/R_\mathrm{C}$. Damit $I_\mathrm{C}=\min(\beta I_\mathrm{B},I_{\mathrm{C,max}})$.
- Knotengleichung $I_\mathrm{E}=I_\mathrm{B}+I_\mathrm{C}$; $U_\mathrm{CE}=U_0-R_\mathrm{C}I_\mathrm{C}$; Lastleistung $P_{R_\mathrm{C}}=R_\mathrm{C}I_\mathrm{C}^2$ (im Schaltermodus $R_\mathrm{L}=R_\mathrm{C}$).
- Im aktiven Bereich $v_{\mathrm{u,aktiv}}=\Delta U_\mathrm{CE}/\Delta U_\mathrm{ein}=-\beta R_\mathrm{C}/R_\mathrm{B}$. In Sperre und Sättigung ist die idealisierte Spannungsverstärkung null; bei Übersteuerung gilt kein einheitlicher linearer Faktor. Hubverhältnis $=U_{\mathrm{CE,pp}}/(2\hat u_\mathrm{ein})$ für positive Wechselamplitude.
- Modellgrenzen: vereinfachte konstante Schwell- und Sättigungsspannungen, keine exponentielle Basis-Emitter-Kennlinie, kein Early-Effekt, keine Temperatur-, Zeit-/Frequenz-, Durchbruch-, Lampen-Thermik- oder Belastungsmodellierung. Der Verstärker wertet den statischen Arbeitspunkt zu jedem Zeitpunkt erneut aus (quasistatische, idealisierte Emitterschaltung). Frequenz und Leistung sind nicht für reale Bauteildimensionierung geeignet.

## Tests

```bash
python transistor.py --test
python tests/test_reference.py
python tests/test_gui.py  # grafische Sitzung
```

- [Schalter – Lampe ein](tests/EW02_Saettigung_1366x768.png)
- [Verstärker ohne Übersteuerung](tests/EW02_Verstaerker_1366x768.png)
- [Verstärker mit Übersteuerung](tests/EW02_Clipping_1366x768.png)
- [Testbericht](TESTBERICHT.md).

**Testergebnis:** 9/9 interne Modell-, 3/3 unabhängige Referenz- und 53/53 tatsächliche GUI-Prüfgruppen bestanden. Zwölf Bildschirmbelege (darunter zwei aktualisierte Aliasdateien) und fünf Fenstergrößen visuell überprüft. Persönlicher Windows-Praxistest steht aus.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/02_transistor/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/02_transistor/transistor.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/02_transistor/transistor.py)
