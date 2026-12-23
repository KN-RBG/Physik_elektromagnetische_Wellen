# EW08 – HTML-Testbericht

**Verbindliche Python-Grundlage:** SHA-256 `7b247512e74be0bb6dfac2a49ab7fb1b8577ae9db51c928d991f6d629ed6f24a`, unverändert. **Geprüfte HTML-Datei:** SHA-256 `e72476080cc95d46837b2745b19946d74c0593562c8cb5e11e3df23f2912c4e7`.

**Tatsächlich durchgeführt:** 32/32 Prüfgruppen mit Chromium/Playwright unter Linux, direkter lokaler Dateiaufruf mit deaktiviertem Netzwerk. 10 Fresnel-Kombinationen mit unabhängigen Erhaltungs-/Kontinuitätsbedingungen, 450 Feldvergleiche aller vier Komponenten (einschließlich Metall und Grenzfläche), 105 Stehwellen-Vergleiche mit analytischer Referenz, 900 Prismen-Geometrie- und Snellius-Vergleiche (346 Fälle Totalreflexion). Toleranz 2 · 10⁻¹⁰ absolut, alle bestanden. Kein externer Ressourcenabruf, keine JS-Laufzeitfehler.

**Browser-Interaktionen:** direkte Eingabe und Regler, ungültige Zahl, Frequenz und Material, Start/Pause, Zeitlupe und manuelle Phase, Anfang, Moduswechsel, Detektorklick und -eingabe, A/B-Messung, Löschen, Frequenzwechsel mit Begrenzung/Löschen, statisches Prisma und Totalreflexion, vollständige Rücksetzung. Test der drei Modi bei 1024 × 768 und 1920 × 1080 ohne Scrollgrenzen; Standardgröße 1366 × 768 und zusätzlich DPR 2. Zwölf reale Screenshots wurden erzeugt; repräsentative Aufnahmen aller Modi und drei Auflösungen visuell geprüft. Gefundene geringe Seitenüberhöhe bei großen Browserfenstern durch flexibles Layout korrigiert, vollständiger Retest 32/32.

**Modell/Abweichungen:** Die gleichen idealisierten Fresnel-, Stehwellen- und Snellius-Modelle mit identischen Startwerten, Parametergrenzen, Phasen- und Resetverhalten werden verwendet. Die Darstellung ist eigenständig per SVG statt Matplotlib; Farben, Legenden, Kurvenarten und Anordnung orientieren sich an der Python-Version sowie der bisherigen HTML-Oberfläche. Browserzeit mittels requestAnimationFrame statt Tk-Timer. Geometrie im Strahlenmodus gleichmaßstäblich, Normalen gestrichelt, Winkel im Ergebnisfeld auch dann numerisch verfügbar, wenn im Strahlenbild wegen räumlicher Enge kein Winkelname gesetzt wird. Keine zusätzlichen physikalischen Modelle. Dezimalkomma, kursiv gesetzte Größen, aufrechte Einheiten, tief- und hochgestellte Zeichen.

**Grenzen/ausstehend:** Ideale Verluste-freie Medien, perfekter Leiter; Detektor zeigt normiertes zeitgemitteltes E² statt Netto-Poynting-Fluss; Strahlenmodell ohne Diffraktion, Absorption und weiteren Strahlverlauf nach nächster Fläche bei Totalreflexion. Kein Test auf persönlichem Windows-Unterrichts-PC oder anderen Browser-Engines durchgeführt. Keine offizielle Veröffentlichung.

**Reproduzierbarkeit:** `tests/test_browser.py` mit Playwright, Python-Referenz und Chromium (optional `CHROMIUM_PATH`); vollständiger Lauf in `tests/browser-tests.log`.

**Empfohlener nächster Schritt:** Persönliche HTML-Prüfung.
