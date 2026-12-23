# HTML-Testbericht EW05 – Hertzscher Dipol

**Freigegebener Python-Prototyp (SHA-256):** 71c686463e166ebf6d315eff490bc59364995cc1103d1e3f90533865b0e2db45  
**HTML-Datei (SHA-256):** 5e817458e45ecb1974d76c1f53875fc8fdb8cb2030d11d9346b7a9d5454eb7ff  
**Status:** HTML getestet, persönliche HTML-Prüfung ausstehend. Nicht veröffentlicht.

## Tatsächlich durchgeführt

| Prüfung | Resultat |
|---|---|
| Vergleich der Original-Python-Datei mit der freigegebenen SHA-256 | Bestanden |
| Python-HTML-Parität an 790 Parameter-/Zeitkombinationen | 790/790 |
| Unabhängige Rand-, Resonanz-, Ladungs- und Kontinuitätsprüfungen | 790/790 |
| Tatsächliche Offline-Chromium-Prüfungen inkl. der aggregierten Modellprüfungen | 58/58 |
| Echte Browser-Screenshots, visuell kontrolliert | 9/9 |

Numerische Parität: maximaler Unterschied beim Strom 0 A; maximal bei der Ladungsdichte 8,28·10⁻²⁵ C/m (Gleitkommaeffekt). Unabhängige Referenz: Eigenfrequenz, Randwerte Stromknoten und gegensinnige Endladungen, integrierte Halbladung, idealisierte Empfangskennlinie und numerisch differenzierte Kontinuitätsgleichung. Die 790 Fälle enthalten Moden 1/3/5, zulässige Grenzwerte sowie zufällige Parameter und Phasen; bei der Kontinuitätsprüfung ist die normierte Residualtoleranz 10⁻⁷.

Interaktion: lokaler Offline-Aufruf, alle sechs Slider und Zahlenfelder, Komma-/Minus-Eingabe, Eingabevalidierung, Wechsel von Moden, alle drei Phasenwahl-Schaltflächen, Abstimmung und Ausrichtung des Empfängers inklusive Erlöschen, Messpunkt-Klick auf beide Ortsdiagramme, Hüllen, Zeitfenster, Start/Pause/Anfang und vollständiger Reset. Senderparameter setzen die Zeit zurück, Messpunkt/Empfänger behalten sie. Mehrfache Pixel-Dichten (1, 1,25, 1,5, 2), Live-Resize und keine externen Ressourcen oder JavaScript-Ausnahmen im Offlinebetrieb.

PC-Ansichten bei 1024×768, 1366×768 und 1920×1080 bleiben ohne vertikales oder horizontales Scrollen vollständig sichtbar. Zusätzlicher 390×844-Test nutzt bewusst vertikales Scrollen. Beim ersten Durchlauf fiel ein Überlauf von zwei Pixeln im Breitbild sowie ein knapper rechter Achsentick-Abstand auf; Höhenformel und Achsenabstände wurden korrigiert und sämtliche Tests wiederholt. Neun finale Screenshots wurden visuell geprüft.

## Vergleich zu Python / theoretische Abgrenzung

Modellgleichungen, Parametergrenzen, Phasenauswahl, Sensor-, Zeit- und Empfängerfunktionen sind unverändert. Browser statt Tkinter/Matplotlib: responsive SVG-Diagramme, gemeinsame HTML-Steuerung und dezimalkommagerechte Ausgabe. SVG-ViewBox wird aus aktuellen CSS-Abmessungen bestimmt, unabhängig von DPR; keine Pixelpuffer-Vervielfachung. Die HTML-Animation wird per AnimationFrame aktualisiert, in Python per Tk-Timer. Unterschiede betreffen nur Rendering, Achsentickpositionen und native Bedienelemente, nicht das physikalische Modell.

## Ausstehend

Persönlicher Test unter Windows und weitere Browser (Firefox und Safari) nicht durchgeführt; getestet wurde Chromium in Linux-Cloud-Umgebung. Kein realer Aufbau, keine Antennenleistungsberechnung. Keine GitHub-, QR- oder Portaländerungen.

**Empfohlener nächster Schritt:** persönliche Freigabe der eigenständig lauffähigen HTML-Testversion.
