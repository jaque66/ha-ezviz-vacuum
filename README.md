# EZVIZ Robot Vacuum for Home Assistant

![status](https://img.shields.io/badge/status-beta-orange) ![HACS](https://img.shields.io/badge/HACS-custom-41BDF5) ![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjaque66%2Fha-ezviz-vacuum%2Fmain%2Fcustom_components%2Fezviz_vacuum%2Fmanifest.json&query=%24.version&label=version&color=0078b8)

> **Beta.** Tested on one device (EZVIZ RS2) with the EU cloud. Other EZVIZ robot vacuums that use the same `SweepingRobot` cloud resource should work, but they have not been checked yet. Please report results in [Issues](https://github.com/jaque66/ha-ezviz-vacuum/issues).

[Polski opis poniżej ↓](#polski)

Custom integration that controls EZVIZ robot vacuums through the EZVIZ cloud (library [pyEzvizApi](https://github.com/RenierM26/pyEzvizApi)). The official EZVIZ integration in Home Assistant supports cameras but not the robot vacuums.

## Features

- `vacuum` entity: start, pause / resume, stop, return to dock, locate; states cleaning / paused / returning / docked / error.
- Attributes: current task, error code (`exception`) with a description in the Home Assistant language (`error`, ~80 known codes in Polish and English), rooms from the current map.
- `select`: cleaning mode (vacuum and mop, vacuum then mop, vacuum only, mop only), suction power (quiet / normal / strong / super), mopping water level (low / middle / high).
- `number`: number of cleaning passes (1–3).
- Error sensor (enum, translated) — easy to use in automations and notifications.
- `camera`: snapshot from the robot camera (refreshed at most every 30 s, taken in the background because the EZVIZ cloud often needs more than 10 s). Live view after saving the camera key once in the integration options (verification code sent by EZVIZ by email); optional lighter substream.
- Sensors: battery, remaining life of the edge brush, main brush, filter and mop, sensor cleaning reminder.
- Service `ezviz_vacuum.clean_rooms`: clean selected rooms by number or by your own name.
- Room names set in the integration options (`86: Kitchen, 87: Living room`).
- Polish and English translations, including error messages.

## Installation

### HACS (custom repository)
1. HACS → ⋮ → **Custom repositories** → add `https://github.com/jaque66/ha-ezviz-vacuum`, type **Integration**.
2. Install **EZVIZ Robot Vacuum** and restart Home Assistant.

### Manual
Copy `custom_components/ezviz_vacuum` to `<config>/custom_components/` and restart Home Assistant.

## Configuration

**Settings → Devices & services → Add integration → EZVIZ Robot Vacuum**

- Sign in with the account you use in the EZVIZ app (e-mail or phone and password).
- API server: for Europe keep `apiieu.ezvizlife.com`.
- If the account has several vacuums, pick one (add the integration again for the next one).

Two-factor authentication (2FA) on the EZVIZ account may block the sign-in. The state is polled every 60 s.

### Room names
Open the integration → **Configure** and enter `number: name` pairs. The room numbers are in the vacuum attributes (`rooms`).

## Service example

```yaml
action: ezviz_vacuum.clean_rooms
target:
  entity_id: vacuum.robot
data:
  rooms: ["Kitchen", 87]
```

## Known limitations

- Cloud only (no local control); commands may take a few seconds.
- No map image yet — only the room list from the map.
- The live view uses one connection per robot and needs the `stream` and `ffmpeg` integrations (loaded automatically).
- The cloud rejects some commands in certain states (e.g. while the mop is drying); the integration then shows a clear message.

## Credits & license

Uses [pyEzvizApi](https://github.com/RenierM26/pyEzvizApi) by RenierM26. Not affiliated with EZVIZ. MIT license.

---

## Polski

> **Wersja beta.** Sprawdzona na jednym urządzeniu (EZVIZ RS2) i chmurze EU. Inne odkurzacze EZVIZ korzystające z tego samego zasobu chmury (`SweepingRobot`) powinny działać, ale nie były testowane. Wyniki zgłaszaj w [Issues](https://github.com/jaque66/ha-ezviz-vacuum/issues).

Integracja do sterowania odkurzaczami EZVIZ przez chmurę EZVIZ (biblioteka [pyEzvizApi](https://github.com/RenierM26/pyEzvizApi)). Oficjalna integracja EZVIZ w Home Assistant obsługuje kamery, ale nie odkurzacze.

### Funkcje

- Encja `vacuum`: start, pauza / wznowienie, stop, powrót do stacji, znajdź; stany sprzątanie / pauza / powrót / w stacji / błąd.
- Atrybuty: bieżące zadanie, kod błędu (`exception`) z opisem w języku Home Assistanta (`error`, ok. 80 znanych kodów po polsku i angielsku), pokoje z aktualnej mapy.
- `select`: tryb sprzątania (odkurzanie i mopowanie, najpierw odkurzanie potem mopowanie, tylko odkurzanie, tylko mopowanie), moc ssania (cicho / standard / mocno / super), ilość wody do mopowania (mała / średnia / duża).
- `number`: liczba przejść (1–3).
- Czujnik błędu (lista wartości, przetłumaczony) – wygodny w automatyzacjach i powiadomieniach.
- `camera`: zdjęcie z kamery robota (odświeżane najwyżej co 30 s, robione w tle, bo chmura EZVIZ często potrzebuje ponad 10 s). Podgląd na żywo po jednorazowym zapisaniu klucza kamery w opcjach integracji (kod weryfikacyjny EZVIZ wysyła e-mailem); opcjonalnie lżejszy podstrumień.
- Czujniki: bateria, pozostały czas szczotki bocznej, głównej, filtra i mopa, przypomnienie o czyszczeniu czujników.
- Usługa `ezviz_vacuum.clean_rooms`: sprzątanie wybranych pokoi po numerze lub własnej nazwie.
- Nazwy pokoi ustawiane w opcjach integracji (`86: Kuchnia, 87: Salon`).
- Tłumaczenie polskie i angielskie, także komunikatów błędów.

### Instalacja

**HACS:** HACS → ⋮ → **Niestandardowe repozytoria** → `https://github.com/jaque66/ha-ezviz-vacuum`, typ **Integracja** → zainstaluj **EZVIZ Robot Vacuum** → restart HA.

**Ręcznie:** skopiuj `custom_components/ezviz_vacuum` do `<config>/custom_components/` i zrestartuj HA.

### Konfiguracja

**Ustawienia → Urządzenia i usługi → Dodaj integrację → EZVIZ Robot Vacuum**, zaloguj się kontem z aplikacji EZVIZ. Dla Europy zostaw serwer `apiieu.ezvizlife.com`. Weryfikacja dwuetapowa (2FA) może blokować logowanie. Stan odświeża się co 60 s.

Nazwy pokoi: integracja → **Konfiguruj** → pary `numer: nazwa`. Numery pokoi są w atrybucie `rooms` odkurzacza.

### Ograniczenia

- Tylko chmura (bez sterowania lokalnego), polecenia mogą dochodzić z kilkusekundowym opóźnieniem.
- Brak obrazu mapy — na razie tylko lista pokoi z mapy.
- Chmura odrzuca część poleceń w niektórych stanach (np. podczas suszenia mopa); integracja pokazuje wtedy czytelny komunikat.

Integracja niezależna, niezwiązana z firmą EZVIZ. Licencja MIT.
