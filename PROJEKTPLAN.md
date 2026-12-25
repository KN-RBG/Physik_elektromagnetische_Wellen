# Projektplan – Elektromagnetische Wellen

Plan persönlich freigegeben am 23.12.2026. Grundlage: *Phy_Kurs_5std_G8 - 06_Elektromagnetische_Wellen_Lehrer_KI.pdf*, Kapitel 1.1–1.9 (Skriptseiten 1-1 bis 1-36; PDF 42 Seiten). Kursstufe JG1/JG2 (G8). 01 und 02 sind ausdrücklich Exkurse als Wiederholung; das Hauptthema beginnt mit 03. Das Lehrerskript bleibt privat.

**Stand 23.12.2026:** Alle elf Simulationen (01/02 Exkurse, 03–11 Kernkapitel) persönlich freigegeben und offiziell veröffentlicht. [HTML und Python](README.md#unterrichtsreihenfolge).

## Unterrichtsreihenfolge

| Nr. | Simulation | Skript | Didaktisches Ziel |
|---|---|---|---|
| 01 | Exkurs – Halbleiter und pn-Übergang | 1.1 (1-1 bis 1-9) | Eigenleitung, n-/p-Dotierung, Elektronen und Löcher, Raumladungszone und Diode in Durchlass-/Sperrrichtung. Qualitatives Modell, kein falsches quantitatives Mikrobild. |
| 02 | Exkurs – Der Transistor als Schalter und Verstärker | 1.1 (1-10 bis 1-11) | NPN-Transistor mit Basisspannung, Basis-/Kollektorstrom, Sperren, aktiver Bereich, Sättigung; Stromrichtung und Last. |
| 03 | Elektromagnetische Schwingungen durch Rückkopplung | 1.1 (1-12 bis 1-17) | Meißner- und Dreipunktschaltung, richtige/falsche Rückkopplungsrichtung, Energiezufuhr und Schwingungserhaltung; klare Abgrenzung externer erzwungener Schwingung. |
| 04 | Vom geschlossenen Schwingkreis zum Dipol | 1.1 (1-18 bis 1-20) | Schematische Stufenfolge LC zu offenem Dipol; L/C und Frequenz, E/B Nahfeld und Fernfeld eindeutig getrennt; keine unzulässig quantitative Antennen-LC-Formel. |
| 05 | Hertzscher Dipol: Ladungs- und Stromverteilung | 1.2–1.3 (1-21 bis 1-23) | Ladungs-/Stromverteilung, Strombauch Mitte, Ladungsbauch Enden; Kontinuitätsgleichung, Sender/Empfänger-Dipol und qualitative Resonanz/Lampenhelligkeit. |
| 06 | Zeitlich veränderliche Felder und Maxwellgleichungen | 1.4 (1-23 bis 1-25) | Faraday und Ampère-Maxwell, Wirbelfelder, statische Quellen, Verschiebungsstrom am Kondensator, anschauliche vier Gleichungen. |
| 07 | Ausbreitung elektromagnetischer Wellen | 1.5–1.6 (1-26 bis 1-27) | Ebene EM-Welle E ⟂ B ⟂ c, Gleichphasigkeit, E/B-Zusammenhang, Energiefluss, εr/µr, Medium-Wechsel und konstante Frequenz. |
| 08 | Mikrowellenversuche: Reflexion, Transmission und Brechung | 1.5–1.7 (1-26 bis 1-29) | Reflexion/Transmission, stehende Wellen vor perfekter Reflexionswand, virtuelle c-Bestimmung durch Maximaabstand, Brechung am Prisma. |
| 09 | Polarisation elektromagnetischer Wellen | 1.7 (1-28 bis 1-29) | Drehbarer Drahtgitterpolarisator, Vektorzerlegung, Transmission 0/1 Grenzfälle, Intensität und optional zweites Gitter. |
| 10 | RFID und NFC | 1.8 (1-29 bis 1-33) | Induktiv gekoppelte Kreise, Energie passiver Tags, Abstand/Ausrichtung und Resonanz, abstrakte Lastmodulation mit fiktiven Daten; keine Sicherheitsumgehung. |
| 11 | Amplituden- und Frequenzmodulation | 1.9 (1-34 bis 1-36) | Konventionelle AM und exakt integrierte FM, Träger/Signal, Modulationsgrad/Hub, Hülle und Spektrum, optional einfache Demodulation. |

## Abgrenzung und fachliche Vorgaben

- Kein vorhandenes eigenständiges EM-Wellen-Modell; Vorhandenes zu freien/gedämpften/erzwungenen Schwingkreisen, Induktion, statischen Feldern, stehenden Wellen, Interferenz und Fourier als Anknüpfung, nicht neu entwickeln. 48 Repositories und 19 verwandte Portalangebote geprüft; 57/57 HTTPS und 19/19 QR erfolgreich.
- Im LC-Nahfeld alternieren elektrische/magnetische Energie; bei fortschreitender ebener EM-Welle sind E/B gleichphasig, c₀ ≈ 3,00 · 10⁸ m/s im Vakuum. Modelle für homogene, verlustfreie Medien als solche kennzeichnen; εr bei Wasser frequenzabhängig (81 nicht universell).
- UKW-Beispielbereich 87,5–108 MHz. Klassische AM enthält Trägeranteil; FM-Phase aus integrierter Momentanfrequenz, nicht durch bloße Multiplikation der Momentanfrequenz mit der Zeit. RFID/NFC idealisierte induktive Kopplung, keine echte Kartenkommunikation oder Sicherheitsumgehung.
- Alle Simulationen gemäß vereinbartem Layout in deutscher Sprache, Dezimalkomma, wissenschaftliche Potenzen, korrekte Indizes/Einheiten, Schieberegler plus direkte Zahlenfelder wenn sinnvoll, Zeitsteuerung und progressiver Kurvenaufbau. Lokale numerische, tatsächliche GUI- und später Browserprüfungen, mehrere PC-Auflösungen, konsistente Dokumentation.
- Entwicklung direkt auf main; Python zuerst, persönliche Freigabe vor HTML, offizielle Veröffentlichung erst nach persönlicher HTML-Freigabe. Frühere Simulationen und Portal bleiben bis dahin unverändert.

**Pflegehinweis 25.12.2026:** EW06 V1.1 persönlich freigegeben; Polbeschriftung des Kugelmagneten rot/grün. Keine Änderung der fachlichen Modelle, der Unterrichtsreihenfolge oder der URLs.
