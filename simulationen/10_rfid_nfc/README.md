# 10 – RFID und NFC

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

## Unterrichtsbezug

Skript „Elektromagnetische Wellen“, Abschn. 1.8, PDF S. 36–39 bzw. Skript 1-30 bis 1-33. Die Simulation zeigt berührungslose Energieübertragung durch magnetisch gekoppelte Schwingkreise, Bedeutung von Abstand, Orientierung und Resonanz, optional eine verständliche Demonstration der passiven Lastmodulation mit frei erfundenen Beispielbits. RFID ist ein Sammelbegriff für unterschiedliche Funkidentifikationsverfahren; NFC verwendet hier die Trägerfrequenz 13,56 MHz. Ein einfaches passives RF-Label veranschaulicht einen resonanten Schwingkreis; es wird keine reale Identifikation, Sicherheitsfunktion oder Hardwarekommunikation simuliert.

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

## Optionale Lastmodulation

Standardmäßig wird ausschließlich die Energieübertragung mit Leistungsbilanz gezeigt. Die Zusatzdarstellung und die Beispielfolge erscheinen erst, wenn „Lastmodulation anzeigen (Zusatz)“ aktiviert wird. Zwei abstrakte Lastzustände entsprechen den frei erfundenen Beispielbits 0 bzw. 1 (R_L bzw. 2R_L); der passive Transponder ändert seine Last und der Sender erkennt die daraus resultierende Änderung der Leistungsaufnahme. Die veränderte rückwirkende Impedanz ändert bei konstantem Primärstrom die Quellenwirkleistung. Eine ideale Auswertung unterscheidet die beiden bekannten Modellwerte; bei fehlendem Kontrast wird „–“ angezeigt. Pro Bit wird ein 200-Perioden-Block abstrahiert; dargestellt sind jeweils die ersten vier rekonstruierten Perioden des stationären HF-Fensters. Das vereinfachte Rücksignaldiagramm zeigt zwei gekennzeichnete Leistungspegel und den ideal erkannten Abschnitt der Beispielfolge, keinen tatsächlichen Kommunikationszeitmaßstab. Beim Abwählen der Zusatzdarstellung kehrt die Leistungsbilanz zurück; die physikalischen Einstellungen bleiben erhalten. Keine Einschwingtransienten, keine Störsignale oder Empfangsempfindlichkeit, kein reales Protokoll und keinerlei Zugriff auf echte Tags, UIDs oder Daten.

## Bedienung

Standardmäßig Energieübertragung; Lastmodulation über das optionale Kontrollkästchen aktivierbar. Modellabstand 0–10 cm, Winkel 0–90°, Empfänger-Eigenfrequenz 10–18 MHz, Last 2–20 Ω, Tempo 0,25–2. Regler und Eingaben synchron, „Abstimmen“ setzt f₀,₂ exakt auf 13,56 MHz. „Sender aktiv“ schaltet die Quelle, bei aktivierter Zusatzdarstellung drei frei erfundene Beispielfolgen, Start/Pause, Zum Anfang, Startwerte. Parameteränderung beginnt einen neuen Versuch, Tempoänderung dagegen nicht.

## Ausführung

Python 3, Tkinter, NumPy, Matplotlib und Pillow. Installation bei Bedarf: `python -m pip install numpy matplotlib pillow`.
`python rfid_nfc.py` (bzw. lokaler Name `10_RFID_NFC.py`).

Selbsttest: `python rfid_nfc.py --test`. Unabhängiger Test mit SciPy: `python tests/reference_test.py`. GUI-Test: `python tests/test_gui.py` auf sichtbarem Desktop bzw. `bash tests/run_gui_tests.sh` (Xvfb).

## Testergebnisse

6/6 Modelltests, 162 unabhängige komplexe Matrix-/HF-Quadraturfälle (max. 1,16 · 10⁻¹⁵ A und 2,43 · 10⁻¹⁴ V; Leistungsabweichung 2,78 · 10⁻¹⁷ W), 74/74 reale GUI-Prüfgruppen und neun finale, einzeln visuell geprüfte Screenshots bei drei PC-Fenstergrößen (1366×768, 1000×660, 1600×900). Keine native Windows-Prüfung.

## Prüfunterlagen

- [Python-Prototyp](rfid_nfc.py)
- [Testbericht](Testbericht.md), [PDF](tests/EW10_Testbericht.pdf)
- [Energieübertragung](tests/EW10_Energie_1366x768.png), [entkoppelte Spulen](tests/EW10_Entkoppelt_1366x768.png), [Zusatz Lastmodulation](tests/EW10_Lastmodulation_1366x768.png), [Start der Zusatzdarstellung](tests/EW10_Lastmodulation_Start_1366x768.png), [kompaktes PC-Fenster](tests/EW10_Lastmodulation_1000x660.png)

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/10_rfid_nfc/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/10_rfid_nfc/rfid_nfc.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/10_rfid_nfc/rfid_nfc.py)
