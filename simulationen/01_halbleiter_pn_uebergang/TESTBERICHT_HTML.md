# Testbericht – EW01 HTML-Prüffassung

Vergleich mit der persönlich freigegebenen Python-Datei (SHA-256 `7a6f875eec50d479b1bb536d463ab5b4c674dddb3f2b5f44733d659cd644fd86`). HTML ist eigenständig lauffähig. Keine offizielle Veröffentlichung.

## Tatsächlich durchgeführte Modell- und Vergleichsprüfungen

Reales Chromium im Offline-Kontext mit lokal geöffneter HTML-Datei; die tatsächlich vom Browser geladenen JavaScript-Modellfunktionen wurden gegen die exakte Python-Referenz und unabhängige Sollwerte verglichen.

- **750 Dioden-/Lastparameterkombinationen:** fünf Temperaturen × fünf Dotierstoffdichten × zehn Quellspannungen × drei Lastwiderstände; zusätzlich unabhängige 50-stellige Decimal-Bisektionslösung der Shockley-Lastgleichung. Maximale normierte Abweichung des Stroms zu Python 5,36·10⁻¹⁵, zur Decimal-Referenz 6,09·10⁻¹⁵ (normiert durch max(|I_ref|,10⁻¹² A)); maximale Spannungsbilanzabweichung 2,49·10⁻¹⁴ V.
- **125 Raumladungsfälle** mit je sieben E-/Potenzialvergleichspunkten sowie ρ-Kontrollpunkten auf beiden Seiten des Übergangs. An idealisierten ρ-Sprungstellen werden die einseitigen Werte nicht irrtümlich gleichgesetzt. Zusätzlich Gültigkeitsgrenze, Unterdrückung quantitativer Profile und Nullstelle geprüft.
- **1404 Gleichrichter-Zeitwerte:** 108 Kombinationen aus Temperatur, Dotierstoffdichte, Last und Amplitude × 13 Zeitpunkte, positive/negative und Null-Halbwellen sowie Lastkreis-Spannungsbilanz. Maximale absolute Abweichung aller vier berechneten Größen zu Python 2,05·10⁻¹⁴.
- **27 Materialmodellfälle:** Ladungsträgerdichten und schematische Symbolanzahl der drei Materialmodi in einem Temperatur-/Dotierungsraster. Die Zahlenwerte sowie Modellumschaltung stimmen mit Python überein.

Prüfwerte 300 K, N=10¹⁵ cm⁻³ und 1 kΩ: bei U_q=0 ist I=0; bei −3 V I≈−0,1 nA und U_R≈−10⁻⁷ V; bei +3 V I≈2,342 mA und U_D≈0,658 V. Gleichrichter bei 3 V Scheitelwert: Lastspannung bei positiver Spitze ≈2,342 V, negative Spitze nur −10⁻⁷ V. Bei 250 K und hoher Dotierung wird im Sperrstrom-Plot auf fA skaliert.

## Tatsächlich durchgeführte Browserprüfungen

**78/78 Prüfgruppen bestanden** (einschließlich der numerischen Vergleichsgruppen oben).

- Startansicht Gleichgewicht, drei Presets, Arbeitsgerade/Arbeitspunkt und Sperrstrom-Vergrößerung, statischer Ionengitterkoordinaten-Vergleich (18 ortsfeste Ionen), quantitative/qualitative RLZ und Profilumschaltung.
- Direkte Eingaben einschließlich Dezimalkomma und mathematischem Minus; ungültige Zahlen/Bereiche verworfen. Regler für Temperatur, logarithmische Dotierung und Last, Quellspannung, Gleichrichteramplitude, Zeitfortschritt und Tempo, Synchronisierung und Reset.
- Eigenleitung/n-/p-Dotierung, Donator-/Akzeptorniveau, mobile Symbolanimation, Pause, ortsfeste Ionen. Gleichrichter mit Start/Pause/Anfang und Stopp bei 200 %, fortschreitendem Kurvenaufbau, positiver/negativer Halbwelle, Nullamplitude; keine Restgrafik des vorherigen Modus.
- Geometrie aller sichtbaren Steuerelemente, Panels und SVG-Textbeschriftungen bei 1024×768, 1366×768 und 1920×1080 sowie 1366×768 bei DPR 2. Die finale visuelle Prüfung umfasste 28 reale Browser-Screenshots.
- Keine externen Laufzeit-Netzwerkanfragen, keine Browser- oder JavaScript-Fehler.

### Gefundene und behobene Darstellungsfehler

Anfängliche vertikale Desktop-Abweichung (805 statt 768 Dokumentpixel) durch festes flexibles Bildschirmhöhenlayout korrigiert. Die Sperrstrom-Lupe bleibt separat und überlagert die Arbeitsgerade nicht. SVG-Momentanwertpanel des Gleichrichters blendet alte Grafiken aus früheren Betriebsarten zuverlässig aus; physikalische Gitterpositionen statt gerundeter Pixelwerte für Ortsfestigkeit geprüft. Der qualitative Warnhinweis liegt separat oberhalb der Kurve, nicht auf den Datenlinien.

## Bekannte Einschränkungen / nicht geprüfte Fälle

Idealisiertes Shockley-Modell, keine realen Diodenkennlinien, Hochinjektion, Durchbruch, Kapazität oder Erwärmung. Die quantitative Raumladungsnäherung ist bewusst auf U_D ≤ 0,25 V bei positiver Barriere begrenzt; qualitative Darstellung ohne maßstäbliche Folgerungen außerhalb dieses Bereichs. Mobilsymbole sind schematisch. Keine native Safari-/Firefox-/Windows-Installation und keine physische Unterrichtserprobung getestet. Ausschließlich HTML-Testversion, keine Änderungen am freigegebenen Python oder am offiziellen Portal.

## Wiederholung / Belege

`tests/test_html.py` mit Playwright, Python, NumPy und Chromium ausführen; die exakte freigegebene Python-Datei ist als Vergleichsreferenz erforderlich. Protokolle `tests/html-tests.log` und `tests/html-tests.json`; die Screenshots befinden sich im selben Verzeichnis.
