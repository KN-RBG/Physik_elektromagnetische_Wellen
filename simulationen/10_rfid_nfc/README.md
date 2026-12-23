# 10 – RFID und NFC

**Status:** Python-Prototyp entwickelt und getestet; persönliche Freigabe ausstehend. HTML und Veröffentlichung stehen aus.

## Unterrichtsbezug

Skript „Elektromagnetische Wellen“, Abschn. 1.8, PDF S. 36–39 bzw. Skript 1-30 bis 1-33. Die Simulation zeigt berührungslose Energieübertragung durch magnetisch gekoppelte Schwingkreise, Bedeutung von Abstand, Orientierung und Resonanz, sowie passive Lastmodulation mit auswählbaren **synthetischen Modellbits**. RFID ist ein Sammelbegriff für unterschiedliche Funkidentifikationsverfahren; NFC verwendet hier die Trägerfrequenz 13,56 MHz. Ein einfaches passives RF-Label veranschaulicht einen resonanten Schwingkreis; es wird keine reale Identifikation, Sicherheitsfunktion oder Hardwarekommunikation simuliert.

## Physikalisches Modell

Zwei lineare Serien-LC-Kreise, Sender bei 13,56 MHz und ideal festgehaltener Effektivstromstärke, Empfänger mit einstellbarer Eigenfrequenz und passivem Lastwiderstand. Die Spulen- und Verlustwerte sind illustrative Modellwerte, nicht die Auslegung eines realen Lesegeräts oder Tags. Der normierte Kopplungsgrad ist
    k = 0,25 cos(θ) / [1 + (d/(3 cm))²]^(3/2),
    M = k √(L₁ L₂).
Die Funktion ist eine didaktische Illustration, keine quantitative Nahfeld-, Antennen- oder Reichweitenberechnung. Bei θ = 90° ist M im idealisierten Modell exakt null. Es gilt stets |M| ≤ √(L₁ L₂).

Komplexe Effektivwerte bei ω = 2π f:
    Z₂ = R₂ + R_L + j(ωL₂ − 1/(ωC₂)),
    U_ind = −j ω M I₁,
    I₂ = U_ind / Z₂,
    U₁ = (Z₁ + (ωM)²/Z₂) I₁.
Der ideale Stromregler muss U₁ bei Änderung der Belastung anpassen. Die Empfängerleistung ist P_L = |I₂|² R_L; die Quellenwirkleistung entspricht exakt der Summe aus Senderverlust, Empfängerverlust und Lastleistung. Auch bei entkoppelten Spulen nimmt der eingeschaltete Sender Verlustleistung auf. Der LED-Indikator bildet ausschließlich eine relative Lastleistung ab, keine reale LED-Kennlinie oder Schaltung. In der Zeitlupe werden stationäre sinusförmige Größen mit physikalischer HF-Zeitachse in ns progressiv dargestellt. Einschwingvorgänge sind nicht modelliert.

## Synthetische Lastmodulation

Zwei abstrakte Lastzustände entsprechen Modellbit 0 bzw. 1 (R_L bzw. 2R_L). Die veränderte rückwirkende Impedanz ändert bei konstantem Primärstrom die Quellenwirkleistung. Eine ideale Auswertung unterscheidet die beiden bekannten Modellwerte; bei fehlendem Kontrast wird „–“ angezeigt. Pro Bit wird ein 200-Perioden-Block abstrahiert; dargestellt sind jeweils die ersten vier rekonstruierten Perioden des stationären HF-Fensters. Das Bitdiagramm verwendet die Modellbitnummer, keinen tatsächlichen Kommunikationszeitmaßstab. Keine Einschwingtransienten, keine Störsignale oder Empfangsempfindlichkeit, kein reales Protokoll und keinerlei Zugriff auf echte Tags, UIDs oder Daten.

## Bedienung

Energieübertragung oder Lastmodulation; Modellabstand 0–10 cm, Winkel 0–90°, Empfänger-Eigenfrequenz 10–18 MHz, Last 2–20 Ω, Tempo 0,25–2. Regler und Eingaben synchron, „Abstimmen“ setzt f₀,₂ exakt auf 13,56 MHz. „Sender aktiv“ schaltet die Quelle, drei vorgegebene synthetische Bitfolgen, Start/Pause, Zum Anfang, Startwerte. Parameteränderung beginnt einen neuen Versuch, Tempoänderung dagegen nicht.

## Ausführung

Python 3, Tkinter, NumPy und Matplotlib. Installation bei Bedarf: `python -m pip install numpy matplotlib`.
`python rfid_nfc.py` (bzw. lokaler Name `10_RFID_NFC.py`).

Selbsttest: `python rfid_nfc.py --test`. Unabhängiger Test mit SciPy: `python tests/reference_test.py`. GUI-Test: `python tests/test_gui.py` auf sichtbarem Desktop bzw. `bash tests/run_gui_tests.sh` (Xvfb).

## Testergebnisse

6/6 Modelltests, 162 unabhängige komplexe Matrix-/HF-Quadraturfälle (max. 1,16 · 10⁻¹⁵ A und 2,43 · 10⁻¹⁴ V; Leistungsabweichung 2,78 · 10⁻¹⁷ W), 57/57 reale GUI-Prüfgruppen und acht finale, einzeln visuell geprüfte Screenshots bei drei PC-Fenstergrößen. Keine native Windows-Prüfung.

## Prüfunterlagen

- [Python-Prototyp](rfid_nfc.py)
- [Testbericht](Testbericht.md), [PDF](tests/EW10_Testbericht.pdf)
- [Energieübertragung](tests/EW10_Energie_1366x768.png), [entkoppelte Spulen](tests/EW10_Entkoppelt_1366x768.png), [Modellbits](tests/EW10_Lastmodulation_1366x768.png), [kompaktes PC-Fenster](tests/EW10_Lastmodulation_1000x660.png)
