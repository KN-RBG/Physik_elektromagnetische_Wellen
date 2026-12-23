# Testbericht – EW01 Exkurs: Halbleiter und pn-Übergang

## Unterrichtsbezug und Modell
Skript PDF-Seiten 8–15, S. 1-2 bis 1-9. Eigenleitung, Dotierung, Bändermodell und symmetrischer abrupter Silizium-pn-Übergang. Temperaturabhängige Nichtentartungs-Näherung; vollständig ionisierte, ortsfeste Donatoren und Akzeptoren. Ladungsneutralität im neutralen Material, n·p=n_i². Raumladungsnäherung und analytische Lösung der Poisson-Gleichung; n links, p rechts, U_pn = V_p−V_n. Sperrstrom qualitativ klein, nicht null; Durchlassstrom qualitativ, keine behauptete Schwellspannung oder vollständige Barrierebeseitigung.

## Tatsächlich durchgeführte Prüfungen
- 6/6 Modelltests: thermische Eigendichte und Temperaturabhängigkeit einschließlich endlicher Eigendichte bei niedrigster Temperatur; Ladungsneutralität und Massenwirkungsgesetz in beiden Dotierarten; Raumladungsbreite bei unterschiedlichen Temperaturen, Dotierstoffdichten und Spannungen; Vorzeichen der Raumladung, Feldrichtung, Integral der Feldstärke; feste Ionen und bewegliche Symbole; Eingabegrenzen und wissenschaftliche Notation.
- Unabhängige 50-stellige Dezimalreferenz und numerische Quadratur: 125 Kombinationen aus fünf Temperaturen, fünf Dotierstoffdichten und fünf Spannungen. Max. relative Abweichung aller statischen Größen ≤ 3,78 · 10⁻¹⁵; Integral der Feldstärke (Barriere) ≤ 7,78 · 10⁻¹⁶; numerisch differenzierter Gauss-Zusammenhang ≤ 7,27 · 10⁻¹². Neutralitätsintegral der Raumladung im numerisch geprüften Modell null.
- GUI-Erstlauf erkannte im kompakten Fenster abgeschnittene Achsentitel. Layout korrigiert, Symbolneutralität in den neutralen Bereichen explizit hergestellt, Diagrammtitel gekürzt und Pfeiltexte vom Raumladungsbereich getrennt. Zusätzliche kompakte Prüfungen sämtlicher Zustände.
- Finaler GUI-Test: 68/68 Prüfgruppen bestanden. Reale Tk-Interaktionen: Moduswahl, aktive/inaktive Kontrollen, Regler, Direkteingaben, ungültige Werte, Presets, Animation/Pause, Startwerte, Ionenpositionen bei Animation und Bias, physikalische Richtung und Feldbreite, Darstellungsprüfung bei 1366×768 virtuellem Desktop und 1000×660 Fenster. Zwölf finale Screenshots (alle sechs Zustände bei beiden Fenstergrößen) einzeln visuell geprüft.
 
## Modellgrenzen und offene Prüfungen
Die Symbolanzahl ist nicht proportional zur realen Ladungsträgerdichte; die Animation veranschaulicht Bewegung, keine individuellen physikalischen Bahnen oder Reaktionsraten. Die Raumladungsnäherung vernachlässigt mobile Ladungsträger innerhalb der Zone; die thermische Restdichte bleibt im Realmodell endlich. Kein quantitativer I-U-Verlauf, keine hohe Injektion, kein Durchbruch, kein reales Bauteil geprüft. Spannungsbereich −1 bis +0,25 V bewusst beschränkt. Keine native Windows-GUI-Prüfung; tatsächlich auf Linux/Xvfb bedient. HTML, Portal und Veröffentlichung nicht begonnen.

Empfohlener nächster Schritt: Persönliche Prüfung des Python-Prototyps.
