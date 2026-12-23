# Testbericht – 05 Hertzscher Dipol: Ladungs- und Stromverteilung

23.12.2026 · Python-Prototyp zur persönlichen Freigabe

## Fachliche Prüfung
Die Simulation folgt §1.2–1.3 des Unterrichtsskripts (PDF 27–29). Der ideale offene dünne Drahtresonator mit Gesamtlänge L bildet die Grundmode und zwei ungerade zentrumsgekoppelte höhere Moden ab. I(x,t) und λ_q(x,t) erfüllen die Kontinuitätsgleichung ∂λ_q/∂t = −∂I/∂x, besitzen Stromknoten bzw. Ladungsbäuche an den Drahtenden und sind zeitlich in Quadratur. Integrierte Ladungen auf den beiden Hälften sind entgegengesetzt, der Gesamtleiter neutral. Ladung pro Länge in nC/m und Ladung in nC werden bewusst nicht als Spannung interpretiert; keine absoluten E-/B-Feldstärken abgeleitet.

Der Empfängerdipol besitzt näherungsweise f_R = c/(2L_R). Eine Lorentzkurve mit festem Q_R = 8 und relativer Polarisationsprojektion cos² α zeigt ein qualitatives normiertes Lampenmaß. Die schematisch nebeneinander angeordneten Symbole sind nicht als räumliche Axialanordnung gemeint. Keine realen absoluten Empfangswerte, Nahfeldkopplung, Funkenschaltung, Hochspannung oder praktische Hardwareauslegung.

## Tatsächlich durchgeführt

| Prüfung | Ergebnis |
|---|---:|
| Selbsttests der physikalischen Gleichungen, Randbedingungen, Quadratur, Ladungskontinuität, Resonanz und Parametergrenzen | 10/10 |
| Unabhängige numerische Finite-Differenzen-, Gauss-Quadratur- und Empfänger-Referenzfälle | 331/331 |
| Reale Tkinter-/Matplotlib-GUI-Prüfgruppen unter Xvfb | 39/39 |
| Direkter Start der zur Prüfung bereitgestellten stand-alone Python-Datei | 1/1 |

Die 331 unabhängigen Referenzfälle umfassen Extremlängen, drei Eigenmoden, Stromamplituden, Empfängerorientierungen und 250 zufällig deterministisch erzeugte Parameterkonstellationen. Maximaler absoluter numerischer Rest der Kontinuitätsprüfung 1,62 · 10⁻⁸ A/m; maximales Ladungsintegral-Differenz 2,45 · 10⁻²³ C; maximaler dimensionsloser Empfängerreferenzfehler 1,12 · 10⁻¹⁵. In sämtlichen Fällen bestanden.

Die tatsächlich bediente GUI wurde überprüft: Startparameter, vier räumliche/zeitliche Diagramme ohne vorausgezeichnete Zeitdaten, Strom- und Ladungsphase, Regler, direkte Zahleneingaben mit Dezimalkomma/Minuszeichen, ungültige Werte, Empfänger-Abstimmung auf Grund- und höhere Sendermode, Orientierungsprojektion 0°/45°/90°, Viertel-/Halb-/Dreiviertelperioden-Vorwahl, Amplitudenhüllen, Messpunktregler und tatsächlicher Diagrammklick, Empfänger-/Messpunktänderung ohne Senderphasenverlust, Zeitfenster, drei Moden, Start/Pause/Anfang und vollständige Startwerte, Wiedergabetempo. Keine ungefangenen Tk-Callback-Ausnahmen. Die X-Achsenbeschriftungen wurden als tatsächlich gerenderte Textflächen auf Lage innerhalb des Diagramms getestet.

Sechs tatsächliche GUI-Screenshots: Grundmode/Start, Ladungsbauch bei T/4, dritte Eigenmode, senkrechter Empfänger, kompakte 1000×690 und breite Darstellung 1920×1080 (Clientfenster 1880×1020), Standard 1366×768 (Clientfenster 1326×722). Während der visuellen Prüfung festgestellte kompakte Überdeckung von Diagrammtiteln, Messwerten, abgeschnittener Schema-Legende und Standard-X-Achsenbeschriftung wurden korrigiert, numerische und GUI-Prüfungen vollständig wiederholt.

## Bekannte Einschränkungen / ausstehend

- Schulmodell des idealen resonanten Drahts (λ/2-Eigenmode), kein infinitesimal kurzer Dipol, keine Endkorrektur, Dämpfung oder reale spannungs-/stromabhängige Antennenimpedanz.
- Empfangsmaß ist auf das qualitative Fernfeld-Polarisations-/Resonanzmodell bei gleicher Senderamplitude normiert. Keine Aussage über die reale Helligkeit einer Lampe, Strahlungsenergie, Richtdiagramme oder Nahfeld. Qualitative Nachweiswerte am Messpunkt sind kein tatsächlicher Glimmlampentest.
- Tatsächlich geprüft unter Linux/Tk/Xvfb. Persönlicher Windows-Praxistest steht aus; keine HTML- oder Portaländerungen.

SHA-256 der getesteten Python-Datei: `71c686463e166ebf6d315eff490bc59364995cc1103d1e3f90533865b0e2db45`.

Testbelege: model-tests.log, reference-tests.log, gui-tests.log, gui-results.json, entrypoint-tests.log. Reproduzierbar mit den beigefügten Python- und Shell-Testprogrammen. Keine zusätzliche SciPy-Abhängigkeit.

**Empfohlener nächster Schritt:** Persönlicher Windows-Praxistest und Python-Freigabe; erst anschließend die HTML-Umsetzung.
