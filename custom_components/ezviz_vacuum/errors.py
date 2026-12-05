"""Kody bledow robota EZVIZ (CurrentTask.exception) z tlumaczeniami."""
from __future__ import annotations

import re


# kod -> (polski, angielski)
ERRORS: dict[str, tuple[str, str]] = {
    'CR_SixAxisGyroInitErr': ('Błąd inicjalizacji żyroskopu 6-osiowego', 'Six-axis gyroscope initialization failed'),
    'CR_LidarInitErr': ('Błąd inicjalizacji lidaru', 'Lidar initialization failed'),
    'CR_LidarReadErr': ('Nieprawidłowe dane z lidaru', 'Lidar data error'),
    'CR_LineLaserLFInitErr': ('Błąd inicjalizacji lasera liniowego (lewy przód)', 'Line laser (front left) initialization failed'),
    'CR_LineLaserLFReadErr': ('Nieprawidłowe dane z lasera liniowego (lewy przód)', 'Line laser (front left) data error'),
    'CR_LineLaserRFInitErr': ('Błąd inicjalizacji lasera liniowego (prawy przód)', 'Line laser (front right) initialization failed'),
    'CR_LineLaserRFReadErr': ('Nieprawidłowe dane z lasera liniowego (prawy przód)', 'Line laser (front right) data error'),
    'CR_LineLaserRInitErr': ('Błąd inicjalizacji lasera liniowego (prawy bok)', 'Line laser (right side) initialization failed'),
    'CR_LineLaserRReadErr': ('Nieprawidłowe dane z lasera liniowego (prawy bok)', 'Line laser (right side) data error'),
    'CR_IMUInitErr': ('Błąd inicjalizacji czujnika IMU', 'IMU initialization error'),
    'CR_IMUReadErr': ('Nieprawidłowe dane z czujnika IMU', 'IMU data error'),
    'CR_IMUNotCalib': ('Czujnik IMU nieskalibrowany', 'IMU not calibrated'),
    'CR_BatNotCalib': ('Napięcie baterii nieskalibrowane', 'Battery voltage not calibrated'),
    'CR_MaterialInitErr': ('Błąd inicjalizacji czujnika rodzaju podłoża', 'Floor material sensor initialization failed'),
    'CR_MaterialReadErr': ('Nieprawidłowe dane z czujnika rodzaju podłoża', 'Floor material sensor data error'),
    'CR_CameraInitErr': ('Błąd inicjalizacji kamery RGB', 'RGB camera initialization failed'),
    'CR_CameraReadErr': ('Błąd strumienia kamery RGB', 'RGB camera stream error'),
    'CR_USARTErr': ('Błąd komunikacji szeregowej (USART)', 'Serial (USART) communication error'),
    'CR_SPIErr': ('Błąd komunikacji SPI', 'SPI communication error'),
    'CR_MemoryErr': ('Błąd alokacji pamięci', 'Memory allocation failed'),
    'CR_AppErr': ('Błąd oprogramowania', 'Software error'),
    'CR_VoltameterInitErr': ('Błąd inicjalizacji miernika baterii', 'Battery gauge initialization error'),
    'CR_VoltameterReadErr': ('Błąd odczytu miernika baterii', 'Battery gauge read error'),
    'CR_BatHighTempIn': ('Zbyt wysoka temperatura baterii podczas ładowania', 'Battery too hot while charging'),
    'CR_BatLowTempIn': ('Zbyt niska temperatura baterii podczas ładowania', 'Battery too cold while charging'),
    'CR_BatHighTempOut': ('Zbyt wysoka temperatura baterii podczas rozładowania', 'Battery too hot while discharging'),
    'CR_BatLowTempOut': ('Zbyt niska temperatura baterii podczas rozładowania', 'Battery too cold while discharging'),
    'CR_DockSolenoidValveErr': ('Awaria zaworu elektromagnetycznego stacji', 'Dock solenoid valve fault'),
    'CR_DockHeaterErr': ('Awaria grzałki stacji', 'Dock heater fault'),
    'CR_DockElectromagnetErr': ('Awaria elektromagnesu stacji', 'Dock electromagnet fault'),
    'CR_SixGyroCalibErr': ('Kalibracja żyroskopu nieudana', 'Gyroscope calibration failed'),
    'CR_RTCErr': ('Błąd zegara RTC', 'RTC error'),
    'CR_MopInstallErr': ('Nie udało się zamontować tarczy mopa', 'Mop pad failed to install'),
    'CR_MopUninstallErr': ('Nie udało się zdjąć tarczy mopa', 'Mop pad failed to detach'),
    'CR_DockTrayMotorStall': ('Zablokowany silnik tacy stacji', 'Dock tray motor stalled'),
    'CR_WaterBoxPumpStall': ('Zablokowana pompa zbiornika wody w robocie', 'Robot water tank pump stalled'),
    'CR_DockWaterPumpStall': ('Zablokowana pompa uzupełniania wody w stacji', 'Dock refill pump stalled'),
    'CR_DockCleanPumpStall': ('Zablokowana pompa czyszcząca stacji', 'Dock cleaning pump stalled'),
    'CR_DockDirtyPumpStall': ('Zablokowana pompa brudnej wody stacji', 'Dock dirty water pump stalled'),
    'CR_DockDryFanStall': ('Awaria wentylatora suszącego stacji', 'Dock drying fan fault'),
    'CR_DockPumpSewageFail': ('Nie udało się odessać brudnej wody w stacji', 'Dock failed to pump out dirty water'),
    'CR_DockAppErr': ('Błąd oprogramowania stacji', 'Dock software error'),
    'CR_FanOverCurrent': ('Przeciążenie wentylatora ssącego', 'Suction fan overcurrent'),
    'CR_WaterBoxCommErr': ('Błąd komunikacji ze zbiornikiem wody', 'Water tank communication error'),
    'CR_MopMotorOverHeat': ('Przegrzanie silnika mopa', 'Mop motor overheated'),
    'CR_MopMotorOverCurrent': ('Przeciążenie prądowe silnika mopa', 'Mop motor overcurrent'),
    'CR_MopMotorOverSpeed': ('Przekroczona odchyłka prędkości silnika mopa', 'Mop motor speed deviation exceeded'),
    'CR_MopTryOverload': ('Przeciążenie tarczy mopa', 'Mop pad overloaded'),
    'CR_MopTryLock': ('Zablokowana tarcza mopa', 'Mop pad stuck'),
    'CR_EdgeBrushTrapped': ('Szczotka boczna jest owinięta', 'Side brush is tangled'),
    'CR_RollBrushTwine': ('Szczotka główna jest owinięta', 'Main brush is tangled'),
    'CR_RollBrushUpStuck': ('Szczotka główna zablokowana w górze', 'Main brush stuck in raised position'),
    'CR_RollBrushDownStuck': ('Szczotka główna zablokowana na dole', 'Main brush stuck in lowered position'),
    'CR_WheelTrapped': ('Koło napędowe jest zablokowane (owinięte)', 'Drive wheel is tangled'),
    'CR_MopMotorStall': ('Zablokowany silnik mopa (owinięty)', 'Mop motor stalled (tangled)'),
    'CR_DustBoxOrBagUnset': ('Brak pojemnika lub worka na kurz', 'Dust bin or bag not installed'),
    'CR_WheelSuspended': ('Koło napędowe uniesione', 'Drive wheel lifted'),
    'CR_DustBoxUncover': ('Pokrywa pojemnika na kurz otwarta', 'Dust bin cover open'),
    'CR_RollBrushUnsetup': ('Brak szczotki głównej', 'Main brush not installed'),
    'CR_CleanWaterBoxUnsetup': ('Brak zbiornika czystej wody', 'Clean water tank not installed'),
    'CR_CleanWaterBoxEmpty': ('Zbiornik czystej wody jest pusty', 'Clean water tank is empty'),
    'CR_CleanWaterBoxLow': ('Mało wody w zbiorniku czystej wody', 'Clean water tank is low'),
    'CR_DirtyWaterBoxUnsetup': ('Brak zbiornika brudnej wody', 'Dirty water tank not installed'),
    'CR_DirtyWaterBoxFull': ('Zbiornik brudnej wody jest pełny', 'Dirty water tank is full'),
    'CR_CollisionBarErr': ('Awaria zderzaka', 'Bumper fault'),
    'CR_VirtualBumpErr': ('Błąd wirtualnego zderzenia', 'Virtual bump error'),
    'CR_LidarShieldErr': ('Awaria osłony lidaru', 'Lidar cover fault'),
    'CR_CliffErr': ('Zabrudzony czujnik krawędzi (przeciwupadkowy)', 'Cliff sensor dirty'),
    'CR_MopTryDrop': ('Tarcza mopa odpadła', 'Mop pad fell off'),
    'CR_RightLidarCover': ('Zasłonięty czujnik boczny', 'Side sensor blocked'),
    'CR_LidarCoverErr': ('Zasłonięty lidar', 'Lidar blocked'),
    'CR_MicInitErr': ('Błąd inicjalizacji mikrofonu', 'Microphone initialization failed'),
    'CR_MicReadErr': ('Nieprawidłowe dane z mikrofonu', 'Microphone data error'),
    'CR_VoiceReadWriteErr': ('Błąd odczytu/zapisu modułu głosowego', 'Voice module read/write error'),
    'CR_Trapped': ('Robot utknął', 'Robot is stuck'),
    'CR_FailToReturnDock': ('Nie udało się wrócić do stacji', 'Failed to return to dock'),
    'CR_LocationFailure': ('Nie udało się ustalić położenia', 'Relocalization failed'),
    'CR_DockCommErr': ('Błąd komunikacji ze stacją', 'Dock communication error'),
    'CR_AllWaterBoxUnsetup': ('Brak obu zbiorników (czystej i brudnej wody)', 'Both water tanks not installed'),
    'CR_DockPairErr': ('Nie udało się sparować robota ze stacją', 'Failed to pair robot with dock'),
}


def error_key(code: str) -> str:
    """CR_LidarInitErr -> cr_lidar_init_err (klucz tlumaczenia)."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", code)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return s.lower()


ERROR_OPTIONS = ["none", "unknown", *(error_key(c) for c in ERRORS)]


def error_text(code: str | None, language: str) -> str | None:
    """Opis bledu w jezyku HA (pl/en); nieznany kod zwraca bez zmian."""
    if not code:
        return None
    pair = ERRORS.get(code)
    if pair is None:
        return code
    return pair[0] if str(language).startswith("pl") else pair[1]
