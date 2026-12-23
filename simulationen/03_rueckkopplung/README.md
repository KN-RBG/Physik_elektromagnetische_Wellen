# EW03 – Elektromagnetische Schwingungen durch Rückkopplung

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Bezug: Unterrichtsskript „Elektromagnetische Wellen“, § 1.1, PDF-Seiten 18–23 (Skriptseiten 1-12 bis 1-17), Meißnersche Rückkopplung und Dreipunktschaltung. Veranschaulichung der Überwindung von Schwingkreisdämpfung durch phasenrichtige Rückkopplungsimpulse.

- [Python-Prototyp](rueckkopplung.py)
- [Fach- und Testbericht](TESTBERICHT.md)
- [Meißner – anwachsende, begrenzte Schwingung](tests/EW03_Mitkopplung_1320x716.png)
- [Phasenansicht](tests/EW03_Phase_1320x716.png)
- [Dreipunktschaltung](tests/EW03_Dreipunkt_1320x716.png)
- [Ohne Rückkopplung](tests/EW03_Ohne_Rueckkopplung_1320x716.png)
- [Gegenkopplung](tests/EW03_Gegenkopplung_1320x716.png)
- [Kompaktes Fenster](tests/EW03_Kompakt_1000x645.png)

Die gewählten Schaltbilder zeigen die jeweilige Rückführung (induktiv über zweite Wicklung bzw. über Spulenabgriff und Koppelkondensator), Gleichspannungsquelle, Basisvorspannung und NPN-Transistor. Das Modell ist ein idealisiertes selbstangeregtes LC-System; kein BJT-SPICE-Modell. Das normierte Induktionssignal ist proportional zu $L\dot I=U_\mathrm{C}-RI$. Nur bei passender Polarität und Ladungsphase erhält der Schwingkreis einen positiven Speisestromimpuls. Ohne Rückkopplung klingt er ab; falsche Rückführung entzieht ihm im Modell Energie. Die Amplitudenbegrenzung ist energieabhängig, nicht zeitgesteuert.

Einstellbar: Induktivität, Kapazität, effektiver Verlustwiderstand, Rückkopplungsstärke, Schaltungsprinzip, Rückkopplungspolung und Wiedergabetempo. Optionale Phasenansicht über zwei ideale Perioden; Start/Pause, Anfang, Zeitregler und vollständiges Zurücksetzen. Progressive Diagramme und aktuelle Leistungen sowie Energiearbeit.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Eigenständig lauffähige Python-Datei; Modellselbsttest: `python rueckkopplung.py --test`. Keine externe Datenversorgung.

11/11 Modelltests, 40/40 tatsächliche Tk-GUI-Prüfgruppen und 12 unabhängige adaptive DOP853-Referenzfälle (49.164 Zeitpunkte) bestanden. Die aktuelle HTML-Version ist freigegeben; ein nativer Windows-Test ist nicht durch den automatisierten Linux-Test abgedeckt.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/03_rueckkopplung/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/03_rueckkopplung/rueckkopplung.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/03_rueckkopplung/rueckkopplung.py)
