# 02 – Exkurs: Der Transistor als Schalter und Verstärker

**Entwicklungsstand:** Python getestet; persönliche Prüfung und Freigabe ausstehend. Noch keine HTML-Version und keine offizielle Veröffentlichung.

Grundlage: Unterrichtsskript *Elektromagnetische Wellen*, § 1.1, PDF-Seiten 16–17 (Arbeitsblatt „Funktionsweise Transistor“); NPN-Bipolartransistor in Emitterschaltung.

## Start

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter:

```bash
python -m pip install numpy matplotlib pillow
python transistor.py
```

Eigenständig lauffähige Datei ohne Netzwerkverbindung.

## Bedienung und Unterrichtseinsatz

- Eingangsspannung, Versorgung, Basis- und Kollektorwiderstand sowie Stromverstärkungsfaktor per Regler oder Zahleneingabe verändern. Die Eingangsgröße ist auch in kleinen Schritten (1 mV) direkt einstellbar. Startwerte: Eingang 0 V, Versorgung 5 V, Basiswiderstand 10 kΩ, Kollektorwiderstand 1 kΩ, Stromverstärkung 100.
- Die Schaltung zeigt die drei Anschlussströme und den gemeinsamen Emitterbezug. Technische Stromrichtung (positive Referenzströme) oder Elektronenfluss wählbar; das NPN-Schaltsymbol bleibt unverändert. Der Laststrombalken zeigt den prozentualen Anteil am maximal möglichen Laststrom, keine reale LED.
- Die beiden Diagramme zeigen den Kollektorstrom und die Ausgangsspannung (Kollektor gegen Emitter) als Funktion der Eingangsspannung. Farbflächen kennzeichnen die drei Betriebsbereiche. Der Arbeitspunkt ist durch Punkt und gestrichelte Vertikale markiert; auch per Klick ins Diagramm änderbar.
- „Sperren“, „Schalten“ und „Verstärker-Arbeitspunkt“ stellen anschauliche Betriebspunkte ein. Im aktiven Bereich lässt sich die umgekehrte Spannungsverstärkung unmittelbar an der fallenden Kennlinie erkennen. Falls die gewählten Widerstände und Stromverstärkung keine Sättigung bis 10 V erlauben, wird dies angezeigt und der Schalter setzt die maximal zulässige Eingangsspannung.
- Die Kennlinien skalieren automatisch (auch für schmale aktive Bereiche) oder zeigen den ganzen Eingangsbereich 0–10 V. „Startwerte“ setzt Parameter, Stromrichtung und Skalierungswahl zurück.

## Fachphysikalisches Modell

Stückweise lineares NPN-Modell mit idealer Gleichspannungsquelle und ohmscher Last. Einheiten V, kΩ, mA und mW sind konsistent. Die Größen U_BE und U_CE werden stets vom zuerst genannten Anschluss gegen Emitter gemessen.

- Sperre: U_ein ≤ 0,70 V; I_B = I_C = I_E = 0, U_CE = U_0.
- Basisstrom bei Leitung: I_B = (U_ein − 0,70 V)/R_B. Aktiver Bereich: I_C = β·I_B.
- Sättigung bei I_C,max = (U_0 − 0,20 V)/R_C. Damit I_C = min(β·I_B, I_C,max). Der Kollektorstrom kann wegen des Lastwiderstands nicht beliebig mit dem Basisstrom anwachsen.
- Knotengleichung I_E = I_B + I_C; U_CE = U_0 − R_C·I_C; Lastleistung P_RC = R_C·I_C².
- Im aktiven Bereich ΔU_CE/ΔU_ein = −β R_C/R_B. In Sperre und Sättigung ist die idealisierte Spannungsverstärkung null.
- Modellgrenzen: vereinfachte konstante Schwell- und Sättigungsspannungen, kein exponentielles Basis-Emitter-Verhalten, kein Early-Effekt, keine Temperatur-, Zeit-, Frequenz-, Durchbruch- oder Bauteilbelastungsmodellierung. Die Simulation dient der Unterrichtsanschauung und nicht der realen Bauteildimensionierung.

## Tests

```bash
python transistor.py --test
python tests/test_reference.py
python tests/test_gui.py  # grafische Oberfläche; mindestens 1920 × 1080 für alle Screenshots
```

Siehe [TESTBERICHT.md](TESTBERICHT.md).
