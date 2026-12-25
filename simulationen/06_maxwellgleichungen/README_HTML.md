# EW06 – Zeitlich veränderliche Felder und Maxwellgleichungen (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal im Browser öffnen; keine Installation, aktive Netzwerkverbindung oder externe Bibliothek erforderlich. Die vollständigen vier Teilmodelle des freigegebenen Python-Prototyps sind erhalten. Die geometrischen axialen Punkt-/Kreuz-Zeichen sowie das korrigierte exakte Kugelmagnet-Modell sind enthalten.

## Teilmodelle

1. **Elektrisches Gauß-Gesetz:** Punktladung oder statischer Dipol (Abstand 16 cm). Coulomb-Feld, Gauß-Kugel um die erste Ladung, Nettofluss = eingeschlossene Ladung/ε₀. Ladung auf der Kugeloberfläche ist im idealen Punktmodell undefiniert. Grafische Feldpfeillängen qualitativ komprimiert.
2. **Magnetisches Gauß-Gesetz:** Homogen magnetisierte Kugel (Radius 5,5 cm) mit innen homogenem Magnetfeld und außen exaktem Punktdipolfeld. Acht vollständig geschlossene analytische Feldlinien; Außenkurve r = L sin²θ, Innenstück gerade und achsenparallel. Kein numerischer Streamplot. Umpolung kehrt Pole und sämtliche Pfeilrichtungen um. Normalkomponente an der Kugeloberfläche stetig; physikalisch zulässiger Tangentialsprung. Halbkugelflüsse entgegengesetzt, Gesamtfluss null.
3. **Faraday:** Axiales B-Feld im idealisierten Zylinderbereich; elektrisches Wirbelfeld Eφ = −(dBz/dt) min(r,R)²/(2r), U_ind = 2πrEφ, Grenzwert an der Achse null. Positiver Umlauf gegen Uhrzeigersinn beim Blick aus +z.
4. **Ampère-Maxwell:** Quasistatischer Plattenkondensator ohne Randfelder; I_D(r) = ε₀(dE_z/dt)·π min(r,R)², Bφ = μ₀ I_D(r)/(2πr), Achsgrenzwert null. Gesamtverschiebungsstrom gleich Leitungsstrom in Zuleitungen. Achsschnitt zeigt Plattenpolarität, Leitungspfeile und E-Feldrichtung.

Keine vollständige gekoppelte Maxwell-Lösung: keine Wellenausbreitung, Verzögerung, Strahlung, Rand- oder Materialeffekte. Ein konstantes Feld lässt nur den zeitlichen Ableitungsterm des betreffenden Teilmodells verschwinden, nicht andere mögliche Quellen. Die HTML-Version verwendet responsive SVG-Diagramme und echte HTML-Mathematiknotation.

## Bedienung

Vier Maxwellgleichungen, Einzelladung/Dipol bzw. Sinus/Konstant/lineare Rampe. Synchronisierte Regler und direkte Zahleneingaben mit Bereichsbegrenzung. Start/Pause, Anfang, Startwerte, Zeitfortschritt 0–200 % und Wiedergabetempo. Tempo 1 bedeutet 5 s Bildschirmzeit je Periode. Änderungen der Frequenz behalten den normierten Zeitfortschritt. Rampe von minus nach plus innerhalb einer Periode, anschließend konstant, rechtsseitige Ableitung am Knick. Progressive Zeitdiagramme, geometrische Kreise mit Punkt oder diagonalen Kreuzlinien, grüne gestrichelte Kontur.

## Prüfung und Dateien

128/128 tatsächliche Offline-Chromium-Prüfgruppen bestanden. 26 Browser-Screenshots visuell geprüft.

HTML SHA-256 (historische V1.0, obige Tests): 88796aa290fab02462740bdbf8d845ba05b31fe57f1c8af74e867c7257c97fb6

- [HTML-Version](simulation.html)
- [HTML-Testbericht](TESTBERICHT_HTML.md), [PDF](tests/EW06_HTML_Testbericht.pdf), [Testprotokoll](tests/html-tests.log)
- [Faraday](tests/EW06_HTML_Faraday_1366x768.png), [Ampère-Maxwell](tests/EW06_HTML_Ampere_1366x768.png), [Dipol](tests/EW06_HTML_Dipol_1366x768.png), [Kugelmagnet](tests/EW06_HTML_Magnetisch_1366x768.png), [Umpolung](tests/EW06_HTML_Magnetisch_Umpolung_1366x768.png)

Test reproduzieren: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html.py` (optional CHROMIUM_EXECUTABLE für vorhandenes Chromium; --html, --python und --output).

Offizielle Veröffentlichung am 23.12.2026 freigegeben.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/06_maxwellgleichungen/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/06_maxwellgleichungen/maxwellgleichungen.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/06_maxwellgleichungen/maxwellgleichungen.py)

## V1.1 – Farbstandard der Magnetpole (25.12.2026)

Persönlich zur Veröffentlichung freigegeben. Nordpol bleibt rot, Südpol-Beschriftung des Kugelmagneten grün (#21815e); die graue Kugel, blauen Feldlinien, elektrischen Farben, Modelle, Bedienung und URLs bleiben unverändert. 18/18 tatsächliche Offline-Chromium-Prüfgruppen bei 1920 × 1080, 1366 × 768 und 1024 × 768 bestanden (beide Polungen, Nullfeld, blaue Feldlinien, keine JS-Ausnahmen). Die vorherigen Screenshots und Prüfberichte dokumentieren V1.0.

Aktuelle HTML SHA-256 V1.1: 5105a2dc32db2d80d5fa68e4ccd0825eec6984c8715240ab8278e4a5ae1ecd33
