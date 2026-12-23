# 02 – Exkurs: Der Transistor als Schalter und Verstärker

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal per Doppelklick öffnen. Alle Grafik-, Style- und Programmteile sind eingebettet; keine Installation, Internetverbindung oder externen Bibliotheken nötig. Optimiert für Unterrichts-PCs; schmale Displays werden vertikal angeordnet.

Verbindliche Python-Referenz `transistor.py`, SHA-256 `32ce776909524acabc08534598fcb1a2e8c641d7f24d9240c5c0d9957b5b73b1`. Das Modell und die Funktionen beider Betriebsarten wurden übernommen:

- **Schalter:** Lampe als ohmsche Ersatzlast im Kollektorkreis. „Sperren / Aus“ und „Schalten / Ein“ wählen Grenzbetriebspunkte; die Leuchtfarbe kennzeichnet die normierte Lastleistung. Eingangsspannung, Versorgung, Basiswiderstand, Lastwiderstand und Stromverstärkungsfaktor sind direkt einstellbar. Strom- und Spannungskennlinie zeigen Sperre, aktiven Bereich und Sättigung; der Arbeitspunkt ist auch anklickbar.
- **Verstärker:** Eingangsquelle mit sinusförmigem Signal und Arbeitspunkt $U_\mathrm{AP}$; Amplitude und Arbeitspunkt einstellbar. „Arbeitspunkt mittig“ setzt die DC-Vorspannung zwischen Schwell- und Sättigungsgrenze. Progressive Ein-/Ausgangs-Zeitdiagramme; der Ausgang ist in der Emitterschaltung invertiert. Sperre/Sättigung sind blau/orange gekennzeichnet, lineare Fortsetzung gestrichelt. Anzeige der aktiven Kleinsignalsteigung, des tatsächlichen Hubverhältnisses und der Zeitanteile der Betriebsgrenzen. Zeitlupe, Phase, Start/Pause/Fortsetzung, Anfang, Startwerte und automatischer Stopp nach drei Perioden.
- Bisherige statische Kennlinien auch im Verstärkermodus zuschaltbar (anklickbarer DC-Arbeitspunkt, automatische Vergrößerung oder 0–10 V). Technische Stromrichtung/Elektronenfluss wählbar; das NPN-Symbol bleibt unverändert. Eingabefelder und Regler synchron, Dezimalkomma, kursive Größen, aufrechte Einheiten und mathematische Indizes, vollständiger Reset.

Das Modell ist idealisiert: $U_\mathrm{BE}=0{,}70\,\mathrm V$ bei Leitung, $U_\mathrm{CE,sat}=0{,}20\,\mathrm V$; $I_\mathrm B=\max(0,(U_\mathrm{ein}-U_\mathrm{BE})/R_\mathrm B)$, $I_\mathrm C=\min(\beta I_\mathrm B,(U_0-U_\mathrm{CE,sat})/R_\mathrm C)$, $I_\mathrm E=I_\mathrm B+I_\mathrm C$, $U_\mathrm{CE}=U_0-R_\mathrm C I_\mathrm C$. Im aktiven Bereich $v_{\mathrm{u,aktiv}}=-\beta R_\mathrm C/R_\mathrm B$. Bei Übersteuerung gilt kein über den gesamten Zyklus konstanter Verstärkungsfaktor. Die ausgewiesene Lampenleistung ist keine quantitative Helligkeits- bzw. Thermikberechnung.

- [HTML-Testbericht](TESTBERICHT_HTML.md)
- [Schalter – Lampe ein](tests/EW02_HTML_Saettigung_1366x768.png)
- [Verstärker ohne Übersteuerung](tests/EW02_HTML_Verstaerker_1366x768.png)
- [Verstärker mit Übersteuerung](tests/EW02_HTML_Clipping_1366x768.png)

Testprogramm `tests/test_html.py` (Python, NumPy, Matplotlib, Playwright, Chromium; die Simulationsdatei selbst benötigt diese **nicht**). Protokolle und Screenshots im Ordner `tests`. Persönlicher Windows-/Unterrichts-PC-Browsertest steht aus; Portal, QR-Code und offizielle Übersicht bleiben unverändert.

**Testergebnis:** 77/77 tatsächliche Offline-Browserprüfgruppen bestanden. 8.449 statische und 30.375 sinusförmige Python-Vergleichsproben, 1.215 Clipping-/Verstärkungsfälle, 64 zusätzliche Layout-Randfälle und 21 tatsächliche Screenshots.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/02_transistor/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/02_transistor/transistor.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/02_transistor/transistor.py)
