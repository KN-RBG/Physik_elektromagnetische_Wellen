# Testbericht – EW10 RFID und NFC (überarbeiteter Python-Prototyp)

## Überarbeitung nach persönlicher Rückmeldung

Die zusätzliche Lastmodulation wird erst über das Kontrollkästchen „Lastmodulation anzeigen (Zusatz)“ aktiviert. In der Standardansicht sind Beispielfolge und Rücksignalgrafik vollständig ausgeblendet; stattdessen wird unverändert die Leistungsbilanz der induktiven Energieübertragung dargestellt. Die frei erfundenen Beispielbits werden als zwei Lastzustände erklärt: 0 = Grundlast, 1 = doppelte Last. Deren unterschiedliche Quellenwirkleistung wird im Rücksignal sichtbar und ideal ausgewertet. Das Schaltbild zeigt den tatsächlichen gewählten Lastzustand, die erkannten Bits werden separat ausgewiesen. Ein fehlender Leistungskontrast wird ausdrücklich als nicht unterscheidbares Signal angezeigt. Kein tatsächliches RFID-/NFC-Protokoll.

## Unterrichtsbezug und Modell

Skript Abschnitt 1.8, PDF S. 36–39. Zwei magnetisch gekoppelte Serien-LC-Kreise bei 13,56 MHz. Idealer Primärstrom, passiver Empfänger, illustrative Kopplungsfunktion Abstand/Winkel mit |M| ≤ √(L₁L₂). Komplexe Effektivwerte, induzierte Spannung, Empfängerstrom, Verlust-/Nutzleistung, Energieerhaltung. Relative LED-Anzeige. Die physikalische Modellrechnung, Zeitbasis und Energieübertragungs-/Kopplungs-/Verstimmungsfunktionen wurden nicht verändert.

## Tatsächlich durchgeführte Prüfungen

- 6/6 Modelltests: Nullkopplung, Ausrichtung, Abstand, Sender aus; Energieerhaltung über 162 Rand- und Standardkombinationen; Resonanz, komplexe Kirchhoff-Gleichungen, mittlere HF-Leistung, Bitrückkanal und kein Kontrast bei M=0, Zeitbasis.
- Unabhängige komplexe Matrixlösung und numerische HF-Leistungsquadratur: 162 Parameter-/Bitkombinationen. Max. absolute Abweichungen: I₂ 1,16 · 10⁻¹⁵ A, U₁ 2,43 · 10⁻¹⁴ V, U_ind exakt gleich, Lastleistung und Quellenleistung 2,09 · 10⁻¹⁷ W, Energiebilanz 2,78 · 10⁻¹⁷ W.
- Finaler GUI-Test: 74/74 Prüfgruppen bestanden. Reale Tk-Interaktionen: fünf Regler, direkte Eingaben, ungültige Werte, Abstimmen, Sender ein/aus, Start/Pause/Fortsetzen, Anfang/Startwerte, progressiver Kurvenaufbau, echte Bitgrenze, Endabschaltung, fehlender Kontrast, Ein-/Ausblenden der Zusatzdarstellung und Beispielfolge, sichtbare/ausgeblendete Erklärung, beide tatsächlich gezeichneten Lastzustände, Rückkehr zur Leistungsbilanz und Reset ohne Zusatzdarstellung.
- Neun tatsächliche Screenshots (1366×768, 1000×660, 1600×900) einzeln visuell geprüft. Überlauf der zunächst zu langen optionalen Erklärung und Überlappung der Spulen-/doppelten Lastbeschriftung im kompakten PC-Fenster behoben. Anschließend sämtliche Modell-/GUI-Prüfungen wiederholt, einschließlich Layout auch bei fehlendem Rücksignal.

## Grenzen und offene Prüfungen

Keine quantitative Antennen- oder Reichweitenberechnung, keine Fernfeldstrahlung, kein reales HF-Bauteil oder NFC-Protokoll. Idealer konstanter Senderstrom, stationäre HF-Fenster, keine Schalttransienten, nichtlineare LED-Kennlinie nicht modelliert. Pro Bit wird ein 200-Perioden-Block abstrahiert; dargestellt sind jeweils vier stationäre HF-Perioden. Keine UID-/Tag-Zugriffe. Keine native Windows-GUI-Prüfung; tatsächlich auf Linux/Xvfb bedient. HTML, Portal und Veröffentlichung nicht begonnen.

Geprüfte Python-Datei SHA-256: eb26417a4b54e98a4a920ccfa7cc226ef67f61a1f370aadec4a2031dab700ecc.

Empfohlener nächster Schritt: Persönliche Prüfung und Python-Freigabe.
