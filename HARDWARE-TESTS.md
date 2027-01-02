# Space Taxi Ultimate r5: Testliste für echte Hardware

Dateien: `Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25/SpaceTaxi-Ultimate.d64` (1541) und `.d81` (1581).
Ein Programm, das Spiel lädt danach nichts nach. Start: `LOAD"*",8,1` und `RUN`.

## Vor dem Test bitte notieren

- C64-Modell und Board (z. B. Brotkasten 250407, C64C 250469), PAL oder NTSC
- SID: 6581 oder 8580
- Laufwerk: 1541, 1541-II, 1571, 1581, SD2IEC, Pi1541, Ultimate/1541U, Kung Fu Flash o. ä., mit Firmware
- Steckmodule oder Speeder (JiffyDOS, Action Replay, Final Cartridge): besser ohne testen, sonst angeben
- Joystick in Port 2

Jede Zeile: **OK**, **Fehler** (was genau, ab welchem Bildschirm) oder **nicht getestet**.
Bei Fehlern hilft ein Handyfoto vom Bildschirm und die Angabe, ob ein Neustart mit
ausgeschaltetem Laufwerk hilft. Zum Speichern eine **beschreibbare Kopie** der Diskette nehmen,
nie das einzige Exemplar.

## 1. Laden und Menü

- [ ] Laden bis zum Startmenü, PAL und NTSC
- [ ] Menütasten F1 bis F7, L, F, C, Q, P, K, I, E, S, V, C=, ← schalten je einmal pro Druck
- [ ] O wechselt auf Seite 2, B zurück
- [ ] D: alle sechs Anleitungsseiten, zurück mit RETURN, D, RUN/STOP, ← oder Feuer

## 2. Spiel

- [ ] Ohne Trainer ein Spiel bis Game Over, Sprachausgabe ("Hey taxi", "Pad 1 please") gut verständlich
- [ ] Mit Trainern: im Spiel schalten F1, F3, F5, F7 (kleines Taxi), Q usw. mit grünem/rotem Rahmen
- [ ] C= tankt einmal voll, ← beendet das Level (beide im Menü erlaubt)
- [ ] Laufwerk während des Spiels aus: Spiel läuft weiter

## 3. Speichern (beschreibbare Kopie)

- [ ] Ohne Trainer einen Highscore eintragen, nach Aus/An und Neuladen noch da
- [ ] Mit Trainer kein Eintrag (so gewollt)
- [ ] Seite 2: Highscores zurücksetzen
- [ ] Eine eigene Demo aufnehmen (geheimes Menü), sie wird als TAXI-DEMO-x gespeichert und läuft ab

## 4. Sonderfälle

- [ ] Seite 2: SID-Sprachmodus für 6581 und 8580 umschalten, Sprache klingt jeweils sauber
- [ ] `LOAD"TAXI DOCS",8,1` und `RUN`: lange Anleitung lesbar
- [ ] SD2IEC oder Pi1541: Laden und Speichern

## EasyFlash-Modul

Datei: `Releases/SpaceTaxi-Ultimate-TrainerKit-r5-EasyFlash-2027-01-02/SpaceTaxi-Ultimate-EasyFlash.crt`. Auf einem EasyFlash 3 in einen EasyFlash-Slot schreiben, auf einem EasyFlash mit EasyProg.
Bitte Modultyp, C64-Modell und PAL oder NTSC notieren.

- [ ] Schreiben und Prüfen mit EasyProg ohne Fehler
- [ ] Einschalten: Trainermenü erscheint ohne Laufwerk, Bild ruhig
- [ ] D zeigt die Anleitung, alle Seiten lesbar, Rücksprung ins Menü
- [ ] Eine Schicht spielen, Sprache und Geräusche normal
- [ ] Highscore eintragen: Nach dem Aus- und Einschalten ist er noch da
- [ ] RUN/STOP im Titel startet das Modul neu
- [ ] C=, Q oder RUN/STOP beim Einschalten gedrückt: normaler C64
