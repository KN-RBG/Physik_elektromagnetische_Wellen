# Testbericht – EW11 Amplituden- und Frequenzmodulation

**Datei:** 11_AM_FM.py  
**SHA-256:** 48f459a94d9a856b134bf388ef1f85727c1a6d32a9846632f30d006343b1dbd7  
**Status:** Python-Testversion, persönliche Freigabe ausstehend.

## Tatsächlich durchgeführt

| Prüfung | Ergebnis |
|---|---|
| Integrierte analytische Modelltests | 7/7 |
| Unabhängige numerische Vergleichsfälle mit SciPy/NumPy | 282/282 |
| Tatsächliche Tk-GUI-Interaktionen | 43/43 |
| Start der unveränderten Standalone-Datei über python | Erfolgreich, Tk-Fenster nachgewiesen |
| Grafische Sichtprüfung echter Tk/X11-Fenster | 7 Screenshots visuell geprüft |

Die Referenz prüft AM/DSB-SC-Seitenbänder, Hüllen und Nullmodulation sowie FM über numerische Phasenableitung und unabhängige Bessel-Reihenentwicklung. Bei kleinem Trägerverhältnis und großem β werden auch die Beiträge der negativen Frequenzkomponenten korrekt berücksichtigt. Maximaler absoluter Unterschied zum FFT-Sollwert: 8,27·10⁻¹⁴ V; Momentanfrequenz: 8,20·10⁻⁸ Hz; Hülle: 0 V.

GUI-Prüfungen: sämtliche Slider/Eingabefelder und Eingabevalidierung, drei Modi einschließlich Nullmodulation, Hüllenumschaltung, Zeitfenster, Vollansicht, Start/Pause/Anfang/Startwerte und Fortschritt, Spektrum und Aktuelldiagramm, Achsen- und Bedienelementgrenzen, keine Tk-Callback-Ausnahmen. Die erste Sichtprüfung zeigte bei kompakter Fenstergröße teilweise abgeschnittene Erläuterungen. Modusabhängige Eingaben und kürzere, korrekt umbrochene Erläuterungen lösten das; anschließend wurden sämtliche Prüfungen wiederholt und alle sieben finalen Aufnahmen visuell geprüft.

Screenshots: je eine vollständige Standardansicht AM, DSB-SC und FM (1366×768), zwei zusätzliche Standardansichten FM-Beispiel und optionaler Trägervergleich, kompakt (1000×690) und breit (1920×1080). Diagramme, Achsenbeschriftungen und Steuerelemente sind sichtbar. Die Notation nutzt MathText (kursiv gesetzte Größen, aufrechte Textindizes und Einheiten) sowie Dezimalkomma.

## Korrektur: FM sichtbar machen

Das vollständige einperiodige Lehrbeispiel mit f_T/f_N=6 und β=4 (bei f_N=2 Hz: f_T=12 Hz, Δf=8 Hz, f_i=4–20 Hz) macht die unterschiedlichen echten Periodenlängen sichtbar. Bei unveränderten Standardparametern aktiviert die erste FM-Auswahl das Beispiel direkt; ansonsten bleiben gewählte Parameter erhalten. „FM-Beispiel“ aktiviert es jederzeit, „Träger dazu“ schaltet eine mathematisch unveränderte Referenzwelle zu. Farbregionen markieren exakt das Vorzeichen von f_i−f_T und nur bereits dargestellte Zeiten. Bei β=0 fehlen die Markierungen. Kein Signal wird visuell gestreckt oder physikalisch verfälscht.

Acht zusätzliche GUI-Prüfungen kontrollieren das Beispiel, die exakten Kurven, Frequenzgrenzen, umschaltbare Referenz, erneute Beispielwahl, Nullhub und Ausblendung der FM-spezifischen Bedienelemente in AM. Die erste kompakte Ansicht hatte eine abgeschnittene Toolbar-Beschriftung; kürzere Bezeichnungen lösen dies. AM, DSB-SC, FFT und realistisches Zahlenbeispiel bleiben unverändert.

## Theoretische Prüfung und Abgrenzung

Die FM-Phase wird integriert, nicht durch Multiplikation einer zeitabhängigen Frequenz mit t gebildet. Bei m=0 ist gewöhnliche AM der unmodulierte Träger, beim reinen Produkt ist das Signal null. FM mit β=0 ergibt ebenfalls den unmodulierten Träger. Die Beschränkung 0≤m≤1 vermeidet Übermodulation. Das ganzzahlige Trägerverhältnis sichert kohärente Spektren. Realfrequenzbeispiele (1 MHz bzw. 100 MHz/440 Hz) sind ausdrücklich keine Abtastfrequenzen des Lehrmodells.

## Noch ausstehend / Einschränkungen

Keine Windows-Testumgebung verfügbar: getestet wurden tatsächliche Linux-Tk-Fenster unter virtuellem Display, nicht Windows-spezifische Schrift-/DPI-Einstellungen. Audio, Empfänger/Demodulation, Übermodulation und Übertragungskanal sind bewusst nicht enthalten. Keine HTML-Implementierung, kein GitHub-Schreibvorgang und keine Portaländerung.

**Empfohlener nächster Schritt:** persönliche Prüfung und Freigabe dieses Python-Prototyps zur HTML-Umsetzung.
