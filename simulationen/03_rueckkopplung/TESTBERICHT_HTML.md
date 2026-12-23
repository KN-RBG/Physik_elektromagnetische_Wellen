# EW03 – HTML-Testbericht

**Verbindliche Python-Grundlage:** SHA-256 `d5ae7969fb48d8a716276552802bd04f3c6732cd9f2d68314253a0e1395da149`, unverändert. **Geprüfte HTML-Datei:** SHA-256 `90709f7138b68d8227ad9c2b2a03069ac709f7f1520db07aad06c7696684451b`.

**Tatsächlich ausgeführte numerische Prüfungen:** 12 Parametersätze mit positiven, negativen und abgeschalteten Rückkopplungen, einschließlich Extremwerten bei L/C/R und Verstärkung. Je 4097 Zeitpunkte: Python und HTML-RK4 ergeben exakt übereinstimmende fünf Zustandsgrößen (49 164 Zeitpunkte). Alle 780 vergleichend ausgewerteten Signalausgaben innerhalb 2 · 10⁻¹² absolut/relativ. Unabhängige SciPy-DOP853-Referenz in physikalischen SI-Einheiten: maximale Differenz der Spannung 7,335 · 10⁻⁵ V, des Stroms 6,409 · 10⁻⁴ mA, der Arbeit 4,263 · 10⁻⁵ µJ; maximaler Bilanzrest 1,604 · 10⁻⁷ µJ. Nullzustand ohne Fremdanregung, phasenrichtige Speiseimpulse, gedämpfte Gegenkopplung, Abschaltung und Wachstum der Mitkopplung bestanden.

**Tatsächliche Browserprüfung:** 33/33 Prüfgruppen im lokalen Chromium/Playwright-Dateiaufruf (Offline-Modus), vollständiger Retest nach Korrektur der gemeinsamen Diagramm-Zeitachsen und Anpassung des Endstopp-Testzeitpunkts an den tatsächlich auswählbaren Reglerschritt. Direkteingaben, Regler, ungültige Zahlen, beide Schaltungen und alle drei Polaritäten, progressive Kurven, Phasenansicht, Zeitschieber, Tempo ohne Phasenverlust, Start/Pause, Ende/Neustart, Anfang und vollständige Rücksetzung geprüft. Keine JS-Laufzeitfehler und keine externen Ressourcenabrufe. Layout 1024 × 768, 1366 × 768 und 1920 × 1080 sowie DPR 2. Elf echte Browser-Screenshots; repräsentative Modi, Phasenansicht und alle drei Größen visuell kontrolliert.

**Parität und Abweichungen:** identischer autonomer RK4-Zustandsraum mit 256 Integrationsschritten je idealer Periode, 16 Perioden, gleiche Startwerte und Parametergrenzen. Speiseimpulse ausschließlich zustandsabhängig, Energiezufuhr und -entzug sowie ohmsche Verluste getrennt. Meißner und Dreipunkt haben dieselbe Modelllösung, unterschiedliche Prinzipschaltbilder. SVG statt Matplotlib; Browserzeit mittels requestAnimationFrame statt Tk-Timer. Formeln, Skalen, Legenden, Dezimalkomma und Darstellung entsprechen den Projektstandards. Keine zusätzlichen physikalischen Annahmen.

**Grenzen/ausstehend:** Kein SPICE- oder reales Transistormodell, keine quantitative Berechnung des Bias oder konkreter Bauteile der Rückkopplungsschaltung. Windows-Unterrichts-PC und weitere Browser-Engines nicht getestet. Keine offizielle Veröffentlichung.

**Reproduzierbarkeit:** `tests/test_browser.py` mit Playwright, Python-Referenz, NumPy/SciPy und Chromium (optional `CHROMIUM_PATH`); vollständiger Lauf in `tests/browser-tests.log`.

**Empfohlener nächster Schritt:** Persönliche HTML-Prüfung.
