# HTML-Testbericht – EW04 Vom geschlossenen Schwingkreis zum Dipol

## Stand
HTML-Testversion basiert auf dem persönlich freigegebenen Python-Modell (sechs Stufen). Die parallel korrigierte Python-Fassung mit geometrischen B-Feld-Symbolen wurde für die finale Paritätsprüfung verwendet. Kein physikalisches Modell geändert; keine offizielle Veröffentlichung.

## Tatsächlich durchgeführte Prüfungen
- 98/98 tatsächliche Offline-Chromium-Prüfgruppen bestanden (Chromium 158, Linux, lokales file:// ohne Netzwerk).
- LC: 57 Kombinationen aus drei konzentrierten Stufen und 19 Spannungen × 301 Zeitpunkte = 17.157 Zeiten. Maximale absolute Python-Abweichung der normierten Ladung/Stromphase 3,55 · 10⁻¹⁵, Energiefelder 2,11 · 10⁻¹⁵, berechnete physikalische Parameter exakt gleich. Unabhängige numerische Ladungsableitung normierte Abweichung 2,72 · 10⁻¹⁰; Energiebilanz 4,44 · 10⁻¹⁶.
- Fernfeld: 992 Kombinationen aus 16 Dipollängen, 31 Messorten und beiden Ausbreitungsrichtungen × 71 Zeitpunkte = 70.432 Zeiten. Python-Parität der normierten E-/B-/Poynting-Werte exakt gleich; unabhängige retardierte Referenz maximal 1,08 · 10⁻¹⁴. Halbwellengesetz und Periodenabweichung 2,23 · 10⁻¹⁶ relativ. Poynting-Vorzeichen geprüft.
- Tatsächliche Browserinteraktionen: alle sechs Stufen, Vor/Zurück, sinnvolle Parameter-Sichtbarkeit, Regler per Tastatur, direkte Eingaben, ungültige Werte, Start/Pause/Fortsetzen, Phasenregler, Anfang/Startwerte, automatische Endabschaltung, unabhängige Feldanzeigen, Messort mit Phasenerhalt und progressiver Kurvenaufbau.
- B-Feld-Symbole explizit geprüft: Kreis mit Punkt genau zwei geometrische Kreise, Kreis mit Kreuz ein Kreis und zwei diagonale Linien, kein Fontglyph; Vorzeichen beider Richtungen, lokales B=0 verborgen, einzelne Fernfeldnullstellen verborgen, Schaltung der Felder. Labelabstände visuell kontrolliert.
- Layout: 1024×768 DPR 1 und 2, 1366×768 DPR 1 und 1,25, 1920×1080/1, 1280×720/1,5 sowie 390×844/2 (mobile Ergänzung). Kein horizontaler Überlauf, PC vollständig ohne Scrollen. 13 finale Screenshots bei sechs Stufen und sieben Auflösungs-/DPR-Kombinationen einzeln visuell geprüft.
- Erste Prüfungen führten zur Korrektur eines Phasen-/Diagrammunterschieds beim Pausieren und zu verbesserten Achsentitelabständen. Lokale B-Beschriftung neben statt auf dem Leiter platziert, S-Vektorpfeil geometrisch ergänzt und vollständige Phasenlegenden dargestellt. Legendenabstände und Fernfeld-Skalierung optisch präzisiert. Danach alle Prüfungen erneut durchgeführt.

## Grenzen und Unterschiede
JavaScript/SVG anstelle von Python/Tk/Matplotlib mit responsiven Karten; keine fachliche oder funktionale Abweichung im geprüften Bereich. Keine quantitative Geometrie- oder Strahlungsberechnung; die periodische Fernwelle ist normiert und besteht vor dem animierten Start. Stufen 3–4 nur schematisch. Keine native Windows-, Firefox- oder Safari-Prüfung; echte Linux-Chromium-Prüfung mit mehreren DPR-Werten. Kein experimenteller Dipolversuch, keine QR-/Portaländerung, kein Live-Deployment.

HTML SHA-256: 547f714b0c3e65af39399d9b0acf9c4860dcd558b3a7145b1a1898043774afe7

Korrigiertes Python SHA-256: 998c283a4c1280978e07fcd403addfd66f58a2697ec8437e3c2b2b668f9e701b

## Reproduktion
`python -m pip install playwright numpy matplotlib`; `python -m playwright install chromium`; `python tests/test_html.py`. Optional CHROMIUM_EXECUTABLE und --html, --python, --output. Testprotokoll und Screenshots unter tests/.

Empfohlener nächster Schritt: Persönliche Prüfung der HTML-Testversion.
