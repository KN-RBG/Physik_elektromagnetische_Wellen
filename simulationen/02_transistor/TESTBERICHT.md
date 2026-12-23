# Testbericht – EW02 Exkurs Transistor (Python)

## Durchgeführt

- **6/6 Modelltests:** Sperrung, aktiver Bereich, Sättigung, Übergangskontinuität, Kirchhoffsche Knoten-/Maschengleichungen, Lastleistung und Strom-/Spannungsverstärkung geprüft.
- **8.449 unabhängig berechnete Betriebspunkte × 5 Größen:** 81 Parametersätze aus Versorgung, R_B, R_C und β, je Eingangsbereich 0–10 V samt Schaltschwelle und Sättigungsgrenze. Referenzlösung enumeriert drei lineare Betriebszustände und löst die jeweilige Kirchhoff-Matrix mittels NumPy-LGS; Vergleich von I_B, I_C, I_E, U_BE und U_CE. Maximale absolute Abweichung 5,69·10⁻¹⁴ in den jeweiligen Anzeigeeinheiten.
- **30/30 tatsächliche GUI-Interaktionstests** mit Tkinter/Matplotlib und virtueller X11-Anzeige: Startwerte und Sperre, sichtbare Grafikgrenzen, Verstärker-Arbeitspunkt, fünf Pfeile bei Leitung, korrekter technischer Strom und umgekehrte Elektronenflussanzeige, unveränderte NPN- und Spannungspfeile, Sättigung und Rückkehr zur Sperre, Eingabe- und Reglerprüfungen, Fehler-/Grenzwertbehandlung, Kennlinienbereich, anklickbare Kurven, vollständiger Reset, nicht erreichbare Sättigung bei Extremwerten, automatische Vergrößerung eines schmalen aktiven Bereichs, Sichtbarkeit der Bedienelemente bei 1000×660/1920×1080 auch bei ergänztem Warnhinweis, keine Callback-Fehler, kein Überlappen der Legende.
- Fünf echte Screenshots (Sperre/aktiver Bereich/Sättigung bei 1366×768, zusätzlich 1000×660 und 1920×1080) wurden tatsächlich erstellt und einzeln visuell geprüft. Erkannte Anfangsfehler bei Indizes, zu eng stehenden Beschriftungen, Achsenpräzision und der initialen Diagrammbreite wurden korrigiert und alle Modell-/GUI-Tests anschließend wiederholt.

## Fachlich/theoretisch geprüft

Stromkonvention: positive technische Ströme in Basis und Kollektor hinein, aus Emitter hinaus. Elektronenfluss auf den Leitungen wird umgekehrt dargestellt, das NPN-Symbol (Pfeil vom p- zum n-Gebiet) bleibt unverändert. Spannungspfeil U_CE vom Kollektor gegen Emitter; gemeinsame Masse und beide Spannungsquellen haben korrekte Polung. In Sättigung Begrenzung auf lastabhängigen Kollektorstrom; kein fälschlicher linearer Stromgewinn in Sättigung. Kennlinie U_CE(U_ein) fällt im aktiven Bereich: invertierende Spannungsverstärkung. Die Modellreduktion (feste Schwellspannungen, stationär, ohne reale Grenzwerte) ist explizit dokumentiert.

## Noch ausstehend

Persönlicher Unterrichtstest auf dem Windows-PC, Python-Freigabe; erst dann HTML-Version und Browserprüfungen. Kein Commit, keine Portal- oder QR-Änderung.

## Reproduzierbare Ergebnisse

- `tests/model-tests.log`
- `tests/reference-tests.log` / `tests/test_reference.py`
- `tests/gui-tests.log` / `tests/gui-results.json` / `tests/test_gui.py` / `tests/run_gui_tests.sh`
- `tests/EW02_Sperre_1366x768.png`
- `tests/EW02_Aktiv_1366x768.png`
- `tests/EW02_Saettigung_1366x768.png`
- `tests/EW02_1000x660.png`
- `tests/EW02_1920x1080.png`

Geprüfte Python-Datei SHA-256: `43c60830ffcda271d6eb40a33970760625ae7296888c0b8847787b85e8a9ed8d`.

**Empfohlener nächster Schritt:** persönliche Prüfung und Python-Freigabe.
