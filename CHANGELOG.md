# Changelog / Historia zmian

## 0.3.0b1 – 2026-12-05

**PL**
- Kamera robota: zdjęcie (robione w tle – chmura EZVIZ często potrzebuje ponad 10 s) i podgląd na żywo po zapisaniu klucza kamery w opcjach.
- Klucz kamery: kod weryfikacyjny z e-maila albo wpisany ręcznie (kod z naklejki na robocie); przy błędzie widać odpowiedź chmury EZVIZ.
- Opcjonalny lżejszy podstrumień; poprawione tłumaczenia opcji.

**EN**
- Robot camera: snapshot (taken in the background – the EZVIZ cloud often needs more than 10 s) and live view after saving the camera key in the options.
- Camera key: verification code by email or entered manually (code from the robot label); on failure the EZVIZ cloud response is shown.
- Optional lighter substream; fixed option translations.

## 0.2.0b1 – 2026-12-05

**PL**
- Moc ssania, ilość wody do mopowania i liczba przejść (1–3).
- Czujnik błędu (przetłumaczony) oraz ok. 80 kodów błędów robota po polsku i angielsku (atrybut `error`).
- Przetłumaczone komunikaty, gdy chmura EZVIZ odrzuci polecenie.

**EN**
- Suction power, mopping water level and number of passes (1–3).
- Translated error sensor and ~80 robot error codes in Polish and English (`error` attribute).
- Translated messages when the EZVIZ cloud rejects a command.

## 0.1.0b1 – 2026-12-04

**PL**
- Pierwsza wersja beta: start, pauza, stop, powrót do stacji, znajdź; tryb sprzątania; bateria i części eksploatacyjne; sprzątanie wybranych pokoi (`ezviz_vacuum.clean_rooms`) z nazwami pokoi w opcjach. Testowane na EZVIZ RS2 (chmura EU).

**EN**
- First beta: start, pause, stop, return to dock, locate; cleaning mode; battery and consumables; cleaning selected rooms (`ezviz_vacuum.clean_rooms`) with room names in the options. Tested on EZVIZ RS2 (EU cloud).
