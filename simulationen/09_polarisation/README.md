# 09 – Polarisation elektromagnetischer Wellen

**Entwicklungsstand:** Python-Prototyp zur persönlichen Prüfung, noch nicht als HTML umgesetzt oder offiziell veröffentlicht.

Skriptbezug: Kapitel 1.7, Polarisation, S. 1-28/29 (PDF-Seiten 34–35). Frequenz 9,46 GHz, wie im Skriptversuch.

Die linear polarisierte einfallende Welle und die rotierbaren Drahtgitter werden in der transversalen y-z-Ebene dargestellt (Blick entlang der Welle in +x-Richtung). Winkel α (E-Feld der einfallenden Welle) und β₁, β₂ (Drahtrichtungen) werden vom positiven y-Schenkel zum positiven z-Schenkel gemessen. Direkte Winkelvorgaben für 0° und 90° relativ zur Drahtrichtung des ersten Gitters ermöglichen die Grenzfallbeobachtung.

Beim ideal leitenden, eng gegenüber der Wellenlänge beabstandeten Gitter wird die E-Komponente parallel zu den Drähten reflektiert (inklusive Phasenumkehr um π), die senkrechte transmittiert. $\vec E_\mathrm{T}=\vec E_\perp$, $\vec E_\mathrm{R}=-\vec E_\parallel$; am Gitter gilt $\vec E_\mathrm{ein}+\vec E_\mathrm{R}=\vec E_\mathrm{T}$. Die Ausbreitungsrichtungen sind +x für die einfallende/durchgelassene und −x für die reflektierte Welle. Die B-Richtung ist in der jeweiligen Ausbreitungsrichtung senkrecht zu E ($c\vec B=\hat k\times\vec E$). Gezeichnet wird cB, damit beide Feldvektoren vergleichbar skaliert sind.

$T_1=\sin^2(\alpha-\beta_1)$, $R_1=\cos^2(\alpha-\beta_1)$ und $T_1+R_1=1$. Bei optionalem zweitem Gitter (Analysator) folgt $T_2=T_1\cos^2(\beta_2-\beta_1)$, $R_2=T_1-T_2$ und $R_1+R_2+T_2=1$. Alle Anteile sind relativ zur ursprünglichen einfallenden Intensität und zeitlich gemittelt. Die Balken des zweiten Gitters stellen die beiden Anteile am zweiten Einzelübergang dar, nicht zusätzliche unabhängige Anteile von $I_0$.

Das Modell behandelt zwei aufeinanderfolgende Einzelübergänge; Rückkopplung, Mehrfachreflexionen, Gitterabstand, reale Absorption und Beugung werden nicht modelliert. Die Phasenreferenz liegt jeweils an der betrachteten Gitterebene (kein Laufzeitexperiment zwischen Gittern). Im Zeitdiagramm sind die Feldkomponenten vorzeichenbehaftet entlang ihrer jeweiligen definierten Achse dargestellt (einfallend: α; transmittiert: β+90°; reflektiert: β). Die Winkeländerung aktualisiert das stationäre Modell bei beibehaltener Phase.

- [Python-Prototyp](polarisation.py)
- [Testbericht](tests/TESTBERICHT.md)
- [Screenshot 45°](tests/EW09_Start_1366x768.png)
- [Screenshot parallele Drähte](tests/EW09_Parallel_1366x768.png)
- [Screenshot senkrechte Drähte](tests/EW09_Senkrecht_1366x768.png)
- [Screenshot zwei Gitter](tests/EW09_ZweiGitter_1366x768.png)

Python 3 mit NumPy, Matplotlib, Tkinter und Pillow; keine Netzwerkverbindung erforderlich. Start: Datei ausführen, z. B. `python polarisation.py`. Prüfungen: `python polarisation.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

**Testergebnis:** 6/6 interne Modell-, 2/2 unabhängige Referenz- und 40/40 tatsächliche GUI-Prüfgruppen bestanden. Sieben Screenshots bei drei Fenstergrößen visuell überprüft; persönliche Windows-Prüfung steht aus.
