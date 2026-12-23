# Testbericht EW06 – Maxwellgleichungen

**Stand:** 23.12.2026 · Python-Prüffassung. Kein HTML erstellt, keine offizielle Veröffentlichung.

## Tatsächliche Prüfungen

### Modellprüfung

30 automatisierte Modelltestgruppen mit unabhängigen analytischen Sollwerten und Toleranzen. Direkte Prüfung der Berechnung:

- Sinus, konstantes Feld, lineare Rampe mit definiertem Randverhalten; exakte Sinusnullstellen/-extrema numerisch stabil.
- Faraday: Innen- und Außenbereich, Kontur an R und Achsgrenzwert, Umlaufintegral U_ind=2πr Eφ; Vorzeichenwechsel bei umgekehrter Änderungsrichtung.
- Ampère-Maxwell: Verschiebungsstrom aus ε₀ dE_z/dt und eingeschlossener Fläche; Kontur innen/außen, Achse, Rand und Vorzeichen; 2πr Bφ=μ₀I_D(r). Gesamtstrom gleich Leitungsstrom in den Zuleitungen.
- Elektrisches Gauß-Gesetz: Einzelladung, positive/negative Ladung, Dipol mit einer/beiden Ladungen, singulärer Grenzfall Ladung auf Oberfläche und Null-Ladung; radiale Coulomb-Sollwerte.
- Magnetisches Gauß-Gesetz: Zentrum, Innen-/Außenfeld, stetige Normalkomponente an der magnetisierten Kugeloberfläche, numerisch integrierter Kugelfluss null, Halbkugelfluss gegen analytische Lösung innen und außen, Differenzenprüfung der Divergenzfreiheit, analytische Kurvenschließung, Feldtangenten und Umpolung.
- Extremwerte aller zeitlichen Parameterbereiche und numerisch endliche Ausgaben; Dezimalkomma und Zehnerpotenzformat.

Beispiel-Sollwerte bei Startphase 0:
- Faraday, B₀=50 mT, f=1 Hz, R=10 cm, r=12 cm: dB_z/dt = 314,159 mT/s, U_ind = −9,870 mV, Eφ = −13,090 mV/m. Nach halber Periode Vorzeichenwechsel; bei Viertel-/Dreiviertelperiode Ableitung null.
- Ampère-Maxwell, E₀=100 kV/m, f=5 kHz, R=10 cm, r=12 cm: dE_z/dt = 3,142·10⁹ V/(m s), I_D=0,874 mA (voll eingeschlossen), Bφ≈1,457 nT. Bei r=5 cm nur 1/4 Gesamtstrom eingeschlossen. Bei konstanter E-Feldstärke zeitlicher Ableitungsterm und daraus berechnetes B null.
- Elektrisch: Q=+10 nC innerhalb der Messkugel ergibt Φ_E≈1129,409 N m²/C; bei beiden Ladungen eines gleich starken Dipols null. Magnetisch: B₀=5 mT, r=12 cm: Halbkugelflüsse ±21,778 µWb, Gesamtfluss null (korrigiertes Kugelmodell). Bei r=2 cm innerhalb des Magneten: ±6,283 µWb, Gesamtfluss null.

### Tatsächliche GUI-Prüfung

51 Interaktions-/Darstellungsgruppen mittels realer Tkinter-GUI über X11/Xvfb:
- Moduswechsel, alle vier Maxwellgleichungen, Startwerte.
- Schieberegler, direkte Zahleneingaben für zeitliche Parameter und Zeit/Tempo, Kommas, Bereichsbegrenzung und ungültige Zahl.
- Progressiver Kurvenaufbau, Start/Pause, Reset, Anfang für Moduswechsel, konstante Felder und Rampen.
- Ampère-Phasenwechsel, Radius innen, konstante Eingabe; Dipolgrenzfälle, Vorzeichenwechsel, Nullfluss, magnetische Umpolung, Polbeschriftung, Nullfeld und acht vollständig geschlossene sichtbare Feldlinien.
- Diagramm- und Steuerelementgeometrie, TkAgg-Renderer exakt gleich den tatsächlichen Pixelmaßen, Callback-Ausnahmen.
- Visuelle Prüfung der tatsächlichen Screenshots bei 1336×738, 1000×690 und 1600×900. Bei kompakter Größe bleiben Achsen, Einheiten, Formeltext und Regler sichtbar.

Während der Prüfung erkannte Fehler wurden korrigiert: TkAgg-Skalierungsabweichung mit abgeschnittenem rechten und unteren Bereich; bei schnellem Timer liefen mehrere Zeichenvorgänge unmittelbar nacheinander (Animation nun mit einer eingeplanten Pause zwischen synchronen Rendervorgängen); verkürzte Texte und Schaltflächen für kompakte Fenster; direkte Eingabebestätigung reagiert ausschließlich bei geändertem Wert; Nullfeld und Plattenpolarität werden auch bei exakten Phasenwerten korrekt dargestellt.

## Grenzen / nicht ausgeführte Prüfungen

- Kein dynamischer vollständiger Maxwell-Löser; quasistatische ideale Teilmodelle ohne Strahlung, Randfelder, Materialeffekte oder absolute Feldlinienlängenskalierung.
- Nicht physisch auf einem Windows-/macOS-PC gestartet, keine HTML-/Browsertests (Python-Freigabe steht aus).
- Die Animation passt Zeitfortschritt an verstrichene Bildschirmzeit an; Wiederholrate hängt von Gerät und Figure-Rendering ab, keine Echtzeitgarantie. Der Zeitregler bleibt frei bedienbar.
- Der ideale Kugelmagnet besitzt ein homogenes Innenfeld und ein Dipolfeld außen, nicht die Geometrie eines konkreten Stabmagneten. Der Fluss ist für konzentrische Gauß-Kugeln quantitativ korrekt.

## Korrektur Fall 2 nach persönlichem Feedback
Das ursprüngliche glatte dipolähnliche Modell (Streamplot) erzeugte schwer nachvollziehbare Linien und scheinbare Endpunkte. Das korrigierte, physikalisch geschlossene Kugelmagnet-Modell zeichnet außen exakte Dipolfeldlinien und verbindet sie innerhalb des Magneten ohne Endpunkte. Die Feldlinien sind blaue, geschlossene Pfade; Pfeile liegen tangential auf der Linie und kehren bei negativer Feldstärke um. Der graue Körper ist der Kugelmagnet, der grüne gestrichelte Kreis der Schnitt der Gauß-Kugel. Der Nord-/Südpol ist ausdrücklich Teil desselben Magneten. Die Modellreferenzen für Flüsse wurden an die neue, mathematisch exakte Feldgeometrie angepasst. Gegenüber dem früheren Zahlenwert 16,361 µWb ergeben sich nun bei r=12 cm und B₀=5 mT korrekt 21,778 µWb pro Halbkugel. Faraday und Ampère-Maxwell behalten ihre Modelle; axiale Punkt-/Kreuz-Zeichen sind nun mit geometrischen Kreis-/Linienelementen statt Schriftzeichen gezeichnet.
