# EW08 – Fach- und Testbericht

## Fachliche und didaktische Grundlage

Das Unterrichtsskript „Elektromagnetische Wellen“, Abschnitte 1.5–1.7, behandelt Ausbreitungsgeschwindigkeit, Medienwechsel, Durchlässigkeit und Brechung am Prisma sowie die Mikrowellenfrequenz 9,46 GHz. Der hier gewählte idealisierte, verlustfreie Ansatz grenzt die tatsächlichen Eigenschaften realer Materialien ausdrücklich ab: Reale Metalle können Verluste haben, reale Dielektrika können teilweise reflektieren und absorbieren. Die virtuelle Messung ist ein Bildschirmexperiment, keine Anleitung für den Betrieb eines Haushaltsgeräts.

### Modus 1 – Wellenmodell an der Grenzfläche

Lineare, ebene, harmonische elektromagnetische Welle im nichtmagnetischen Medium, senkrechter Einfall von Vakuum/Luft ($n_1=1$) auf ein verlustfreies Dielektrikum ($1\le n_2\le4$). Die positive $x$-Richtung zeigt vom einfallenden Medium in das zweite Medium. $c_0=299792458$ m/s, $\lambda_0=c_0/f$, $\lambda_2=\lambda_0/n_2$, $f$ beim Medienwechsel unverändert. Normierte tangentiale E-Feldamplituden:

$$r_E=\frac{1-n_2}{1+n_2},\qquad t_E=\frac{2}{1+n_2},\qquad R=|r_E|^2,\qquad T=n_2|t_E|^2.$$

Die Verhältnisse ergeben sich aus der Stetigkeit der tangentialen E- und H-Komponenten ($1+r_E=t_E$, $1-r_E=n_2t_E$) beziehungsweise aus den Wellenimpedanzen $Z_2=Z_0/n_2$. Negative reflektierte E-Amplitude bedeutet einen Phasensprung um $\pi$. Die Leistungsanteile erfüllen exakt $R+T=1$; beispielsweise bei $n_2=1{,}5$ gelten $r_E=-0{,}2$, $t_E=0{,}8$, $R=4\%$, $T=96\%$. Angezeigt werden die einfallende, reflektierte und transmittierte elektrische Feldkomponente sowie das resultierende Feld gegen $x$ in cm. Die rücklaufende Welle hat die entgegengesetzte räumliche Phase; ihre Ausbreitungsrichtung ist explizit in der Legende angegeben.

Ideal leitende Metallgrenze: $r_E=-1$, $t_E=0$, $R=1$, $T=0$, daher tangentiales Gesamtfeld an der Oberfläche exakt null. Es wird keine Ausbreitung im idealen Leiter behauptet. Reale Leiter sind nicht perfekt und können endliche Skin-Tiefe/Verluste haben.

### Modus 2 – Stehende Welle und virtuelle Messung

$d\ge0$ bezeichnet den Abstand von der ideal leitenden Fläche ($x=-d$). Bei einer einfallenden Welle und gleichstarken gegenläufigen reflektierten Welle mit Phasensprung ist $E/E_0=-2\sin(kd)\sin(\omega t)$, $k=2\pi/\lambda_0$. Der ideale, E-Feld-empfindliche Detektor reagiert auf die zeitlich gemittelte elektrische Feldstärke zum Quadrat, normiert auf das Maximum:

$$D(d)=\frac{\langle E^2\rangle_t}{\langle E^2\rangle_{\max}}=\sin^2(kd).$$

Knoten: $d=m\lambda_0/2$, Bäuche: $d=(2m+1)\lambda_0/4$. Abstand benachbarter Maxima $\Delta d=\lambda_0/2$. Daher $c_\mathrm{mess}=2\Delta d f$. Der Detektorausschlag ist kein gerichteter mittlerer Leistungsfluss; die rein stehende ideale Welle transportiert im Zeitmittel keine Nettoenergie normal zur Fläche. Am Bildschirm lassen sich beliebige Positionen A und B merken; die Gleichung ist nur für benachbarte Maxima gültig. Frequenzwechsel passt den räumlichen Bereich auf vier Wellenlängen an und löscht alte Messwerte. Als Startwert gilt 9,46 GHz.

### Modus 3 – Brechung als Strahlenmodell

Getrenntes geometrisch-optisches Modell eines Dreiecks-Prismas mit Einfallsfläche $x=0$, gerader Austrittsfläche und veränderlichem Prismenwinkel $\gamma$. Die beiden Flächennormalen sind gestrichelt dargestellt; Winkel beziehen sich auf die jeweilige Normale. Snellius an der ersten Fläche: $\sin\alpha_1=n\sin\beta_1$. Mit der gewählten Geometrie ergibt sich $\alpha_2=|\beta_1-\gamma|$. An der zweiten Fläche gilt vorzeichenrichtig $n\sin(\beta_1-\gamma)=\sin\beta_{2,\mathrm{sign}}$. Wenn $n\sin\alpha_2>1$, tritt Totalreflexion auf; der Reflexionswinkel ist gleich dem Einfallswinkel. Das Reflexionssegment wird bis zur nächsten tatsächlich getroffenen Prismafläche gezeichnet; weitere Grenzübergänge werden nicht verfolgt. Die Eintritts- und Austrittspunkte werden aus den tatsächlichen Strahl-/Flächenschnitten berechnet; bei Austritt bleibt die Frequenz gleich. Der Grenzfall $n=1$ ergibt einen ungebrochenen Strahl. Die Darstellung enthält keine Amplituden- oder Polarisations-Fresnelberechnung bei schrägem Einfall, keine Mehrfachreflexionen und keine Welleninterferenz. Die Strahlen sind geometrische, maßstabsfreie Richtungsmodelle.

## Tatsächlich ausgeführte Prüfungen

- **10/10 Modelltests** (Log `tests/model-tests.log`): Fresnel-Bilanz und Randkontinuität, idealer Leiter, Wellenlängenänderung, Knoten/Maxima und Messformel, Zeitmittel, Snellius an beiden Grenzflächen inklusive Reflexionsgesetz und Prisma-Schnittgeometrie, Grenzfall $n=1$, Eingabegültigkeit.
- **Unabhängige numerische Referenzen** (Log `tests/reference-tests.log`): 750 getrennt gelöste lineare Fresnel-Randwertsysteme, 750 zeitintegrierte Detektorwerte mit je 1001 Phasen, 750 vektorielle Prismafälle (401 Totalreflexionen). Maximale Abweichungen: Fresnel 4,44 · 10⁻¹⁶, Detektor 3,33 · 10⁻¹⁶, Snell-/Reflexionsvektor 4,44 · 10⁻¹⁶, Geometrie 8,88 · 10⁻¹⁶.
- **40/40 tatsächliche Tk-GUI-Prüfgruppen** (Log `tests/gui-tests.log`): Startwerte, synchrone Zahleneingaben und Regler, ungültige Werte, Modewechsel, Wiedergabe/Pause, Zeitfortschritt, Zeitregler, Tempoerhalt, Metallgrenze, Messort/Maxima/Positionsspeicherung, Löschen, Frequenzwechsel und Detektorgrenze, Prisma-Brechung/Totalreflexion, Reset und Callback-Fehlerfreiheit.
- **Neun echte Screenshots** bei 1320 × 716, 1000 × 645 und 1800 × 950 im virtuellen Linux/X11-Desktop aufgenommen, persönlich visuell kontrolliert. Überlappungen von Titel und Legende beziehungsweise oberer Achsenbeschriftung und unterem Titel korrigiert; Prismawinkelbögen und deren Beschriftungen angepasst; Materialetiketten aus dem Bereich der Feldmaxima herausgehalten. Danach Modell- und GUI-Tests vollständig wiederholt.

## Grenzen und ausstehende Prüfungen

Die zugrunde gelegten idealen Material- und Strahlenmodelle sind unter den genannten Voraussetzungen fachlich korrekt; komplexe Leitfähigkeit, frequenzabhängige Materialdaten, Absorption, Polarisation bei schrägem Einfall, Beugung und endliche Strahlenbreite wären Erweiterungen. Das Programm ist kein realer Versuchsaufbau. Persönlicher Windows-Praxistest steht aus; HTML wird erst nach persönlicher Python-Freigabe umgesetzt.

## Reproduzierbarkeit

`python mikrowellenversuche.py --test`, `python tests/test_reference.py`. GUI in echter oder virtueller X11-Umgebung: `python tests/test_gui.py`. Die ausgeführten GUI-Tests verwendeten Xvfb (1920 × 1080) und Pillow zur tatsächlichen Fensteraufnahme.
