# Testbericht – EW10 RFID und NFC

## Unterrichtsbezug und Modell
Skript Abschnitt 1.8, PDF S. 36–39. Zwei magnetisch gekoppelte Serien-LC-Kreise bei 13,56 MHz. Idealer Primärstrom, passiver Empfänger, illustrative Kopplungsfunktion Abstand/Winkel mit |M| ≤ √(L₁L₂). Komplexe Effektivwerte, induzierte Spannung, Empfängerstrom, Verlust-/Nutzleistung, Energieerhaltung. Relative LED-Anzeige. Passive Lastmodulation ausschließlich über synthetische Modellbits, idealer Nachweis der Quellenwirkleistungsänderung. Keine Hardwarekommunikation.

## Tatsächlich durchgeführte Prüfungen
- 6/6 Modelltests: Nullkopplung, Ausrichtung, Abstand, Sender aus; Energieerhaltung über 162 Rand- und Standardkombinationen; Resonanz, komplexe Kirchhoff-Gleichungen, mittlere HF-Leistung, Bitrückkanal und kein Kontrast bei M=0, Zeitbasis.
- Unabhängige komplexe Matrixlösung und numerische HF-Leistungsquadratur: 162 Parameter-/Bitkombinationen. Max. absolute Abweichungen: I₂ 1,16 · 10⁻¹⁵ A, U₁ 2,43 · 10⁻¹⁴ V, U_ind exakt gleich, Lastleistung 2,08 · 10⁻¹⁷ W, Quellenleistung und Energiebilanz 2,78 · 10⁻¹⁷ W.
- GUI-Erstlauf: visuelle Überlagerung von LED-Indikator und Kondensatorbeschriftung erkannt, Leistungslegende platziert sowie Zeitfenster des realen Bitgrenzen-Tests verlängert. Bitbeschriftungen verbessert und zusätzliche 1600×900-Prüfung ergänzt. Danach alle Modell- und GUI-Prüfungen wiederholt.
- Finaler GUI-Test: 57/57 Prüfgruppen bestanden. Reale Tk-Interaktionen: beide Auswahllisten, fünf Regler, direkte Eingaben, ungültige Werte, Abstimmen, Sender ein/aus, Start/Pause/Fortsetzen, Anfang/Startwerte, progressiver Kurvenaufbau, reale Bitgrenze, Endabschaltung, fehlender Kontrast, Layout bei 1920×1080 virtuellem Desktop, 1330×722, 1000×660 und 1600×900 Fenstern. Acht finale Screenshots bei drei Fenstergrößen (1330×722, 1000×660, 1600×900) einzeln visuell geprüft.

## Grenzen und offene Prüfungen
Keine quantitative Antennen- oder Reichweitenberechnung, keine Fernfeldstrahlung, kein reales HF-Bauteil oder NFC-Protokoll. Idealer konstanter Senderstrom, stationäre HF-Fenster, keine Schalttransienten, nichtlineare LED-Kennlinie nicht modelliert. Bitfolge ausschließlich synthetisch; kein UID-/Tag-Zugriff. Keine native Windows-GUI-Prüfung; tatsächlich auf Linux/Xvfb bedient. HTML, Portal und Veröffentlichung nicht begonnen.

Empfohlener nächster Schritt: Persönliche Prüfung des Python-Prototyps.
