# 10 – RFID und NFC (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

[simulation.html](simulation.html) herunterladen und direkt per Doppelklick im Browser öffnen. HTML, CSS, SVG und JavaScript befinden sich in einer einzigen Datei ohne externe Bibliotheken. Für die Simulation ist keine Internetverbindung erforderlich. Der optionale Portal-Link ist für den lokalen Betrieb nicht erforderlich.

## Bedienung

- Einstieg: induktive Energieübertragung durch zwei magnetisch gekoppelte Serien-LC-Kreise. Abstand, Orientierung, Eigenfrequenz des Empfängers, Lastwiderstand und Wiedergabetempo per Regler oder direkter Zahleneingabe verändern.
- „Abstimmen“ setzt die Empfänger-Eigenfrequenz exakt auf 13,56 MHz (Trägerfrequenz). „Sender aktiv“ schaltet die Quelle ein/aus. Die Schaltung zeigt die illustrative Kopplung und die relative Lastleistung über die LED-Anzeige. Die berechneten Modellwerte und die Leistungsbilanz erscheinen unmittelbar.
- „Start/Pause“, „Anfang“ und „Startwerte“. Die HF-Kurven werden progressiv mit realen Nanosekunden auf der Achse in Zeitlupe aufgebaut. Änderungen der Versuchseinstellungen beginnen den Verlauf neu, Tempoänderungen lassen die Zeit unverändert.
- **Lastmodulation anzeigen (Zusatz)** ist standardmäßig nicht aktiviert. Erst nach Aktivierung erscheinen eine frei erfundene Beispielfolge und ihr Rücksignal. Bit 0 schaltet den Grundlastwiderstand R_L, Bit 1 die doppelte Last 2R_L. Der passive Empfänger ändert somit die Leistungsaufnahme des Senders; die ideale Auswertung unterscheidet zwei bekannte Quellenleistungspegel. Die erkannten Bits werden fortschreitend angezeigt. Bei fehlendem Leistungskontrast wird ausdrücklich kein unterscheidbares Signal angezeigt. Abwählen blendet die Zusatzdarstellung und Beispielfolge wieder aus und stellt die Leistungsbilanz her.
- Es wird **kein tatsächliches RFID-/NFC-Protokoll**, keine echte Tag-Identifikation und keine Hardwarekommunikation simuliert.

## Modell und Grenzen

Die HTML-Fassung übernimmt das Modell des freigegebenen Python-Prototyps: stationäre komplexe Effektivwerte für zwei gekoppelte Serien-LC-Kreise bei 13,56 MHz, aktive ideale Primärstromquelle, passive Empfängerschaltung, illustrativer Kopplungsgrad in Abhängigkeit von Abstand und Winkel sowie variable Resonanzabstimmung.

Der Quellwirkleistung entsprechen die Summe aus Senderverlust, Empfängerverlust und Nutzlastleistung. Keine quantitative Antennen- oder Reichweitenberechnung, keine Fernfeldstrahlung, keine realen Komponentenkennlinien, keine Schalttransienten. Die LED ist nur ein relativer Indikator der Lastleistung. Auch bei entkoppelten Spulen nimmt der eingeschaltete Sender Verlustleistung auf. Pro Beispielbit wird ein stationäres 200-Perioden-Fenster abstrahiert; dargestellt sind jeweils vier HF-Perioden, nicht der reale Zeitmaßstab eines Kommunikationsprotokolls.

## Prüfungen

Siehe [TESTBERICHT_HTML.md](TESTBERICHT_HTML.md) und [tests](tests/).

Die zugrundeliegende Python-Datei bleibt unverändert. Persönliche Prüfung der HTML-Fassung steht aus.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/10_rfid_nfc/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/10_rfid_nfc/rfid_nfc.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/10_rfid_nfc/rfid_nfc.py)
