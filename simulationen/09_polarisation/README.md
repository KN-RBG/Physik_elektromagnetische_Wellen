# 09 – Polarisation elektromagnetischer Wellen

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Skriptbezug: Kapitel 1.7, Polarisation, S. 1-28/29 (PDF-Seiten 34–35). Frequenz 9,46 GHz, wie im Skriptversuch.

Die neue Schrägansicht zeigt die Gitterstäbe räumlich, einfallende und durchgelassene E-Feldwellen entlang der x-Achse sowie die optionalen gestrichelten reflektierten Wellen. Beide Gitter sind mit der Maus durch Ziehen auf der Gitterfläche drehbar (weißer Griff). Winkelregler und Zahleneingaben bleiben erhalten und synchronisiert. Die bisherige transversale y-z-Feldzerlegung ist über Frontalansicht zuschaltbar und ebenfalls per Maus drehbar. Blick dort entlang der Welle in +x-Richtung. Winkel α (E-Feld der einfallenden Welle) und β₁, β₂ (Drahtrichtungen) werden vom positiven y-Schenkel zum positiven z-Schenkel gemessen. Direkte Winkelvorgaben für 0° und 90° relativ zur Drahtrichtung des ersten Gitters ermöglichen die Grenzfallbeobachtung.

Beim ideal leitenden, eng gegenüber der Wellenlänge beabstandeten Gitter wird die E-Komponente parallel zu den Drähten reflektiert (inklusive Phasenumkehr um π), die senkrechte transmittiert. $\vec E_\mathrm{T}=\vec E_\perp$, $\vec E_\mathrm{R}=-\vec E_\parallel$; am Gitter gilt $\vec E_\mathrm{ein}+\vec E_\mathrm{R}=\vec E_\mathrm{T}$. Die Ausbreitungsrichtungen sind +x für die einfallende/durchgelassene und −x für die reflektierte Welle. Die B-Richtung ist in der jeweiligen Ausbreitungsrichtung senkrecht zu E ($c\vec B=\hat k\times\vec E$). Gezeichnet wird cB, damit beide Feldvektoren vergleichbar skaliert sind.

$T_1=\sin^2(\alpha-\beta_1)$, $R_1=\cos^2(\alpha-\beta_1)$ und $T_1+R_1=1$. Bei optionalem zweitem Gitter (Analysator) folgt $T_2=T_1\cos^2(\beta_2-\beta_1)$, $R_2=T_1-T_2$ und $R_1+R_2+T_2=1$. Alle Anteile sind relativ zur ursprünglichen einfallenden Intensität und zeitlich gemittelt. Die Balken des zweiten Gitters stellen die beiden Anteile am zweiten Einzelübergang dar, nicht zusätzliche unabhängige Anteile von $I_0$.

Das Modell behandelt zwei aufeinanderfolgende Einzelübergänge; Rückkopplung, Mehrfachreflexionen, Gitterabstand, reale Absorption und Beugung werden nicht modelliert. Die räumliche Schrägansicht zeigt eine ideale stationäre Welle mit dem Faktor $\cos(2\pi(t/T-x/\lambda))$ nach +x bzw. rückläufiger Phase nach −x. Aus Darstellungsgründen liegen die beiden Gitter im Abstand 2 λ, sodass die lokale Phase an beiden Gitterebenen identisch ist. Keine Einschaltfront und kein Laufzeitexperiment mit veränderlicher Distanz; die räumlich rücklaufende Welle des zweiten Gitters wird am ersten Gitter nicht weiter verarbeitet. Feldpfeile sind auf die ursprüngliche Eingangsamplitude normiert und orthografisch projiziert; ihr scheinbarer Winkel in der Schrägansicht ist nicht der reale Gitterwinkel. Im Zeitdiagramm sind die Feldkomponenten vorzeichenbehaftet entlang ihrer jeweiligen definierten Achse dargestellt (einfallend: α; transmittiert: β+90°; reflektiert: β). Die Winkeländerung aktualisiert das stationäre Modell bei beibehaltener Phase.

- [Python-Prototyp](polarisation.py)
- [Testbericht](tests/TESTBERICHT.md)
- [Screenshot Frontalansicht](tests/EW09_Frontal_1366x768.png)
- [Screenshot 45°](tests/EW09_Start_1366x768.png)
- [Screenshot parallele Drähte](tests/EW09_Parallel_1366x768.png)
- [Screenshot senkrechte Drähte](tests/EW09_Senkrecht_1366x768.png)
- [Screenshot zwei Gitter](tests/EW09_ZweiGitter_1366x768.png)

Python 3 mit NumPy, Matplotlib, Tkinter und Pillow; keine Netzwerkverbindung erforderlich. Start: Datei ausführen, z. B. `python polarisation.py`. Prüfungen: `python polarisation.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

**Testergebnis:** 6/6 interne Modell-, 4/4 unabhängige Referenz- und 47/47 tatsächliche GUI-Prüfgruppen bestanden. Acht Screenshots bei drei Fenstergrößen visuell überprüft; persönliche Windows-Prüfung steht aus.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/09_polarisation/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/09_polarisation/polarisation.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/09_polarisation/polarisation.py)
