# Testbericht – EW01 Exkurs: Halbleiter und pn-Übergang (überarbeitet)

## Was wurde geändert?

Hauptansicht ist jetzt die interaktive Diodenkennlinie mit Arbeitsgerade, Arbeitspunkt, einstellbarer Quellspannung und Last. Die gesonderte Sperrstrom-Lupe zeigt auch sehr kleine negative Ströme; gleichzeitig sind Teilchenbild/Raumladungszone und Potenzialbarriere sichtbar. Die ursprünglichen Festkörperdarstellungen und optionalen Raumladungs-/E-Feldprofile wurden erhalten. Ein neuer Versuch demonstriert Einweggleichrichtung (Quell- und Lastspannung, Schaltung, Momentanwerte, Stromrichtung und progressiver Zeitverlauf).

## Tatsächlich durchgeführte Modellprüfungen

- **15/15 Modelltests:** frühere Prüfungen zu intrinsischer Ladungsträgerdichte, Ladungsneutralität, Massenwirkungsgesetz, Raumladungsbreite, Poisson-Feld, fixen Ionengitterkoordinaten und Eingabegrenzen; zusätzlich Gleichgewicht, Sperrstrom/Durchlassstrom, Lastgleichung, Temperatur-/Lastabhängigkeit, numerische Stabilität in Extremfällen, Schutz vor quantitativer RLZ-Auswertung oberhalb 0,25 V, Potenzialintegral, positive/negative Halbwellen und Nullamplitude.
- **875 unabhängige Referenzfälle:** 50-stellige Decimal-Referenz und Quadratur mit 125 Raumladungs- sowie 750 Dioden-/Lastkombinationen (Temperatur/Dotierung/Quellspannung/Widerstand). Maximal normierte Stromabweichung 6,09·10⁻¹⁵ (Normierung durch max(|I_ref|,10⁻¹² A)); maximale Spannungsbilanzabweichung ≤ 2,49·10⁻¹⁴ V; maximale relative Abweichung der numerisch differenzierten Poisson-Beziehung 6,46·10⁻¹². Keine Abweichung des Vorzeichens, keine unendlichen Werte.
- **Sollwerte für 300 K, N=10¹⁵ cm⁻³, R=1 kΩ:** bei U_q=0: U_D=0, I=0; bei U_q=−3 V: U_D≈−3 V, I=−0,1 nA, U_R=−10⁻⁷ V; bei U_q=+3 V: U_D≈0,658 V, I≈2,342 mA, U_R≈2,342 V. Die positive Halbwelle bei Û_q=3 V liefert einen Lastspannungspeak ≈2,342 V; in der negativen Halbwelle bleibt nur der sehr kleine Sperrstrom. Bei 250 K und hoher Dotierung wird im Sperrstrom-Diagramm auf fA skaliert.
- In gültiger Raumladungsnäherung bei Gleichgewicht: U_bi≈0,595 V, w≈1,241 µm; Sperren bei U_q=−3 V: Barriere≈3,595 eV, w≈3,049 µm. In hoher Vorwärtspolarisation keine berechnete Raumladungsbreite.

## Tatsächlich durchgeführte GUI-Prüfungen

**109/109 Prüfschritte bestanden, keine Tk-Callback-Ausnahmen.** Reale Tkinter-GUI über X11/Xvfb. Moduswechsel, Direkteingaben (Dezimalkomma), Schieberegler einschließlich logarithmischer Dotierung/Last, ungültige Werte, Presets, Temperatur, Last, Sperrstrom-/Arbeitsdiagramm, feste Ionengitterkoordinaten, quantitative/qualitative RLZ, Profilumschaltung, Start/Pause, Anfang, Startwerte, Gleichrichter-Zeitfortschritt, progressive Kurven, Nullamplitude und Ende-Stopp. Mehrere tatsächliche Bildschirmgrößen 1330×722, 1000×660, 1600×900. Korrigiert wurden beim Testen die Platzierung von Legende und Sperrstrom-Lupe, Texte im kompakten Fenster, Beschriftungen der Momentanwerte sowie zu grobe Rundung kleiner Sperrspannungsabfälle. Testprotokoll und 20 finale Screenshots liegen separat vor. Die neue Darstellung wurde in den drei getesteten Größen visuell kontrolliert.

## Grenzen

Repräsentative Shockley-Diode mit η=1,5 und angenommenen I_s=10⁻¹⁰ A bei 300 K/N₀, nicht aus gemessener Kennlinie abgeleitet. Last begrenzt den Strom; kein Durchbruch, keine Sperrschichtkapazität, Ladungsspeicherung, Bauteilerwärmung oder dynamische Rekombination. Die Raumladungsnäherung ist nur für U_D≤0,25 V und positive Barriere aktiviert; bei höherer Vorwärtsspannung ausdrücklich rein qualitative Darstellung. Ladungsträgersymbole und Bewegungen sind nicht maßstäblich, keine individuellen Teilchenbahnen. Keine native Windows-/macOS-Prüfung, keine HTML-/Browsertests. Keine offizielle Veröffentlichung.

Empfohlener nächster Schritt: Persönliche Prüfung des überarbeiteten Python-Prototyps.
