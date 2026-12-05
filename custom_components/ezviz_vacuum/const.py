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

# klucz tlumaczenia (male litery) -> wartosc API
SWEEP_MOP_MAP = {
    "sweep_and_mop": "sweepAndMop",
    "sweep_then_mop": "sweepThenMop",
    "sweep": "sweep",
    "mop": "mop",
}
SWEEP_MOP_REVERSE = {v: k for k, v in SWEEP_MOP_MAP.items()}
SWEEP_MOP_MODES = list(SWEEP_MOP_MAP)

CONF_ROOM_NAMES = "room_names"

FAN_MODES = ["quiet", "normal", "strong", "super"]
WATER_LEVELS = ["low", "middle", "high"]

CONF_CAM_KEY = "cam_key"
CONF_LIVE_SUBSTREAM = "live_substream"
