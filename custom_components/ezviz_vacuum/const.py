"""Constants for the EZVIZ Robot Vacuum integration."""

DOMAIN = "ezviz_vacuum"
DEFAULT_URL = "apiieu.ezvizlife.com"
SCAN_INTERVAL_SECONDS = 60

CONF_URL = "url"
CONF_SERIAL = "serial"
CONF_NAME_DEVICE = "device_name"

RESOURCE = "SweepingRobot"
LOCAL_INDEX = "0"

# Wartosci enum z opisu urzadzenia (CurrentTask.taskState)
TASK_CLEANING = {"clean", "inspect", "remoteControl", "fixedMotion"}
TASK_PAUSED = {"cleanPause", "inspectPause"}
TASK_RETURNING = {"cleanDoneRecharge", "inspectDoneRecharge"}
TASK_DOCKED = {"standby", "dryingMop", "continueCharging", ""}

SWEEP_MOP_MODES = ["sweepAndMop", "sweepThenMop", "sweep", "mop"]

CONF_ROOM_NAMES = "room_names"


# Kody wyjatkow robota (CurrentTask.exception) -> opis po polsku; nieznane kody opisuje exception_text()
EXCEPTIONS_PL = {
    "CR_CleanWaterBoxLow": "Mało wody w zbiorniku czystej wody",
    "CR_CleanWaterBoxEmpty": "Pusty zbiornik czystej wody",
    "CR_CleanWaterBoxMissing": "Brak zbiornika czystej wody",
    "CR_DirtyWaterBoxFull": "Pełny zbiornik brudnej wody",
    "CR_DirtyWaterBoxMissing": "Brak zbiornika brudnej wody",
    "DustBoxFull": "Pełny pojemnik na kurz",
    "DustBoxMissing": "Brak pojemnika na kurz",
    "MopMissing": "Brak nakładki mopa",
    "WheelStuck": "Zablokowane koło",
    "MainBrushStuck": "Zablokowana szczotka główna",
    "SideBrushStuck": "Zablokowana szczotka boczna",
    "BumperStuck": "Zablokowany zderzak",
    "CliffSensor": "Czujnik upadku – robot nad krawędzią",
    "LaserBlocked": "Zasłonięty czujnik lasera",
    "LowBattery": "Niski poziom baterii",
    "Trapped": "Robot utknął",
    "ChargeError": "Błąd ładowania",
}
_WORDS_PL = {"clean": "czysta", "water": "woda", "dirty": "brudna", "box": "zbiornik", "low": "mało", "full": "pełny", "empty": "pusty",
             "missing": "brak", "dust": "kurz", "mop": "mop", "brush": "szczotka", "main": "główna", "side": "boczna", "wheel": "koło",
             "stuck": "zablokowane", "battery": "bateria", "sensor": "czujnik", "error": "błąd", "charge": "ładowanie", "filter": "filtr"}


def exception_text(code):
    """Opis wyjatku po polsku (znane kody wprost, pozostale skladane ze slow kodu)."""
    if not code:
        return None
    if code in EXCEPTIONS_PL:
        return EXCEPTIONS_PL[code]
    import re
    words = re.findall(r"[A-Z][a-z]+|[a-z]+", str(code).split("_", 1)[-1])
    pl = [_WORDS_PL.get(w.lower()) for w in words]
    if words and all(pl):
        return ("Problem: " + " ".join(pl)).capitalize()
    return f"Błąd urządzenia ({code})"
