# HTML-Testbericht EW11 – Amplituden- und Frequenzmodulation

**Freigegebener Python-Prototyp (SHA-256):** 48f459a94d9a856b134bf388ef1f85727c1a6d32a9846632f30d006343b1dbd7  
**HTML-Datei (SHA-256):** 0b93073a71e761ffcdc4e40a5b35fb0f5897375809f1851a0cc078db9938d24d  
**Status:** HTML getestet, persönliche HTML-Prüfung ausstehend. Nicht veröffentlicht.

## Tatsächlich durchgeführt

| Prüfung | Resultat |
|---|---|
| Vergleich der Python-Datei mit der freigegebenen SHA-256 | Bestanden |
| Python-HTML-Parität an 282 Parameterkombinationen (je 8193 FFT-Bins und 101 Zeitproben) | 282/282 |
| Unabhängige AM/DSB-/Bessel-/FM-Frequenzprüfung | 282/282 |
| Tatsächliche Offline-Chromium-Prüfungen inklusive aggregierter Modellprüfungen | 63/63 |
| Echte Browser-Screenshots, visuell kontrolliert | 11/11 |

Maximaler absoluter Unterschied zum Python-FFT-Resultat: 5,08·10⁻¹³ V; Zeitwerte 3,49·10⁻¹³ (jeweilige Größe). Unabhängige Referenz: konventionelle AM-Seitenbänder und Hülle, reines Trägerprodukt, Bessel-Reihe der realen FM einschließlich Überlagerung positiver und negativer Frequenzkomponenten; max. FFT-Abweichung 5,08·10⁻¹³ V. Numerische Phasenableitung gegen analytische Momentanfrequenz: max. 7,33·10⁻⁸ Hz. Nullmodulation, Parametergrenzen und 120 zufällige Fälle enthalten.

Tatsächliche Interaktionen: Offline-Aufruf, alle Eingabefelder und Schieberegler, Kommaeingabe und ungültige Werte, Moduswechsel, FM- und AM-spezifische Bedienelemente, korrekte Anzahl der sichtbaren Spektrallinien in AM/DSB und Nullmodulation, Hüllen, Zeitskalen, FM-Erstwechsel, FM-Beispiel erneut aufrufen, farbige Bereiche einschließlich Nullhub, Referenzträger, Wiedergabe/Pause/Anfang und vollständiger Reset. Kein JavaScript-Fehler, keine externe Ressource beim lokalen Offline-Aufruf.

Ansichten: 1024×768, 1366×768, 1920×1080; DPR 1/1,25/1,5/2, plus 390×844 mit bewusst vertikalem Scrollen. Live-Resize stabil; auf PC-Ansichten vollständige Höhe ohne horizontales Scrollen. Die erste Sichtprüfung zeigte zwar technisch korrekte, aber schwer zu lesende Achsenteilungen (z. B. 16,48 Hz). Gerundete, gleichmäßige Haupttickwerte wurden eingebaut und sämtliche Tests wiederholt. Visuell wurden alle elf finalen Browser-Screenshots geprüft.

## Vergleich zu Python und theoretische Abgrenzung

Modellgleichungen, Parametergrenzen, Phasensignal, Zeitverlauf, FM-Beispiel, echte Regionsgrenzen und Trägervergleich unverändert. Browser statt Tkinter/Matplotlib: responsive SVG-Diagramme mit nativen HTML-Steuerelementen. SVG-ViewBox wird aus aktuellen CSS-Abmessungen bestimmt, unabhängig von DPR; kein Pixelpuffer-Aufblähen. JavaScript-Radix-2-FFT statt NumPy-FFT, rechnerisch gleichwertig und mit unabhängiger Referenz überprüft. Achsentickpositionen und native Darstellung unterscheiden sich geringfügig, nicht das physikalische Modell.

## Ausstehend / Einschränkungen

Persönlicher Windows-Test und weitere Browser (Firefox, Safari) nicht durchgeführt; realer Chromium-Browser unter Linux getestet. Kein Audio, keine Empfänger-/Demodulationssimulation, keine Übermodulation oder realer Übertragungskanal, wie in der freigegebenen Python-Version. Keine GitHub-, QR- oder Portaländerungen.

**Empfohlener nächster Schritt:** persönliche Freigabe der eigenständig lauffähigen HTML-Testversion.
