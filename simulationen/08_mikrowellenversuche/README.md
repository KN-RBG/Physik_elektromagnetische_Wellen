# EW08 – Mikrowellenversuche: Reflexion, Transmission und Brechung

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Bezug: Unterrichtsskript „Elektromagnetische Wellen“, Abschnitte 1.5–1.7, PDF-Seiten 32–35. Drei miteinander verknüpfte ideale Modelle mit gemeinsamer Mikrowellenfrequenz (Startwert 9,46 GHz) und physikalischen Wellengrößen.

- [Python-Prototyp](mikrowellenversuche.py)
- [Fach- und Testbericht](TESTBERICHT.md)
- [Reflexion und Transmission am Dielektrikum](tests/EW08_Grenzflaeche_1320x716.png)
- [Ideales Metall](tests/EW08_Metall_1320x716.png)
- [Stehende Welle mit virtueller Messung](tests/EW08_Stehwelle_Messung_1320x716.png)
- [Prisma – Brechung an beiden Flächen](tests/EW08_Prisma_1320x716.png)
- [Prisma – Totalreflexion](tests/EW08_Totalreflexion_1320x716.png)

1. Ebene elektromagnetische Welle bei senkrechtem Einfall auf verlustfreies Dielektrikum oder idealen Leiter: Fresnel-Amplituden und Leistungsanteile, Wellenlänge und konstante Frequenz.
2. Stehende Mikrowelle am idealen Leiter mit ortsabhängigem, zeitlich gemitteltem E-Feld-Detektorausschlag: zwei benachbarte Maxima virtuell messen und die Lichtgeschwindigkeit über $c=2\Delta d f$ bestimmen.
3. Geometrisches Strahlenmodell am Prisma: Brechung an beiden Flächen, Winkel zur Normalen, gegebenenfalls Totalreflexion an der zweiten Fläche. Keine Welleninterferenz im Strahlenmodell.

Schieberegler und direkte Zahleneingaben; Start/Pause, Anfang, Zeitregler und Wiedergabetempo in den beiden Wellenmodi; statischer Strahlenmodus; vollständige Rücksetzfunktion. Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Eigenständig lauffähige Python-Datei; Modellselbsttest: `python mikrowellenversuche.py --test`. Keine externe Datenversorgung.

10/10 Modelltests, 40/40 tatsächliche Tk-GUI-Prüfgruppen und je 750 unabhängige Fresnel-, Detektor- und Prisma-Vergleichsfälle bestanden. Die aktuelle HTML-Version ist freigegeben; ein nativer Windows-Test ist nicht durch den automatisierten Linux-Test abgedeckt.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/08_mikrowellenversuche/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_elektromagnetische_Wellen/main/simulationen/08_mikrowellenversuche/mikrowellenversuche.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_elektromagnetische_Wellen/simulationen/08_mikrowellenversuche/mikrowellenversuche.py)
