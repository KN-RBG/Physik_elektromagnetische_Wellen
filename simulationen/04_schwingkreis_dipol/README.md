# 04 – Vom geschlossenen Schwingkreis zum Dipol

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Skriptbezug: Kapitel 1.1, S. 1-18 bis 1-20 (PDF-Seiten 24–26).

Sechs direkt anwählbare Stufen visualisieren den Übergang: klassischer LC-Schwingkreis, Reduktion der Spule auf eine Windung, größerer Plattenabstand, maximaler Plattenabstand, kleinere Platten, offener Stabdipol. Die gezeichneten Geometrien und Feldpfeile sind ausdrücklich schematisch. Das Modell unterscheidet den phasenverschobenen lokalen Feldwechsel von der elektromagnetischen Strahlungswelle.

- Im konzentrierten, verlustfreien LC-Modell: $Q=\hat Q\cos(\omega t)$, $I=\dot Q=-\omega\hat Q\sin(\omega t)$, $E_\mathrm{el}=Q^2/(2C)$, $E_\mathrm{mag}=LI^2/2$, $E_0=\frac12 C\hat U_\mathrm{C}^2$. Ladung der oberen Platte und positive Stromrichtung in diese Platte sind konsistent. Die lokalen Feldmaxima treten zeitlich versetzt auf; beide Felder können zugleich ungleich null sein.
- Beispielhafte konzentrierte Schaltkreiswerte in den ersten drei Stufen, keine Geometrieberechnung: 1 μH/100 pF, 0,25 μH/100 pF, 0,25 μH/25 pF. Thomsonsche Formel $f=1/(2\pi\sqrt{LC})$ nur bei konzentriert modellierten Stufen; ab maximaler Öffnung keine künstlichen L-/C- oder LC-Energieangaben.
- Idealer dünner Halbwellendipol: $\lambda\approx 2l$, $f\approx c/(2l)$; Länge einstellbar. Lokale Endladung und Mittelstrom sind normierte Phasenmarken, keine quantitative räumliche Ladungs- oder Stromverteilung. Der reale Dipol strahlt und verliert Energie bzw. benötigt Anregung.
- Strahlungsfernfeld nur als qualitative normierte, periodische Fernwelle entlang eines Strahls. Für die positive Ausbreitungsrichtung gilt $E_y/\hat E= cB_z/\hat E=\cos(2\pi(t/T-r/\lambda))$. Die retardierte Zeit entspricht $t-r/c$; die Welle besteht bereits vor dem animierten Start. E und B sind in Phase, stehen senkrecht zueinander und zur Ausbreitungsrichtung; Poynting-Vektor zeigt nach außen. Der Betrag ist am jeweiligen Beobachtungsort normiert, keine Aussage über Feldstärke, Antennengewinn, Strahlungsleistung, Nahfeld-Raumverteilung oder Abstrahldiagramm.

- [Python-Prototyp](vom_schwingkreis_zum_dipol.py)
- [Testbericht](tests/TESTBERICHT.md)
- [Screenshot LC](tests/EW04_LC_Phase_1366x768.png)
- [Screenshot Öffnung](tests/EW04_Plattenabstand_1366x768.png)
- [Screenshot Dipol und Fernfeld](tests/EW04_Dipol_1366x768.png)
- [Screenshot B-Feld: Punkt und Kreuz](tests/EW04_B_Feld_Punkt_Kreuz_1366x768.png)

**Darstellungskorrektur:** Die B-Richtung wird mit geometrischen Kreisen, Punkt und Kreuz statt Schriftzeichen dargestellt. Die Symbole bleiben rund und sind bei Feldnullen ausgeblendet. Das physikalische Modell ist unverändert.

Python 3 mit NumPy, Matplotlib, Tkinter und Pillow; keine Netzwerkverbindung erforderlich. Start: Datei ausführen, z. B. `python vom_schwingkreis_zum_dipol.py`. Prüfungen: `python vom_schwingkreis_zum_dipol.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

**Testergebnis:** 6/6 interne Modell-, 2/2 unabhängige Referenz- und 46/46 tatsächliche GUI-Prüfgruppen bestanden. Elf Screenshots bei drei Fenstergrößen visuell überprüft; persönliche Windows-Prüfung steht aus.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/04_schwingkreis_dipol/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/04_schwingkreis_dipol/vom_schwingkreis_zum_dipol.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/04_schwingkreis_dipol/vom_schwingkreis_zum_dipol.py)
