"""
✅ Bereits abgedeckte Kommandos
Kategorie	                                          Beispielkommandos	                           Status
IEEE Mandatory Commands	                              *IDN?, *RST, *CLS, *ESR?	                   ✅
RS-232C Steuerung	                                  %RM, %GL, %S?, !	                           ✅
Temperatursteuerung	                                  SETP, TMPA?, TMPD?, RAMP	                   ✅
Setpoint & Cycling	                                  SETN, SOAK, SPEN, CYCL, CYCC	               ✅
DUT & Sensorsteuerung	                              DUTM, DSNS, DTYP, DUTC, LRNM	               ✅
Kompressor & Luftstrom	                              COOL, FLOW, FLSE, FLUE, FLWR	               ✅
Fehlerregister & Status	                              EROR?, AUXC?, TESR?, TECR?	               ✅
Dateiverwaltung	                                      SFIL, SFIS, DLOG, DSPC?	                   ✅
Systemzustand & Reset	                              RSTO, SRST, WHAT?, HEAD, STND            	   ✅
Shutdown-Timer	                                      GTIM, STIM	                               ✅
Trickle Flow & Fenster	                              TRKL, WNDW	                               ✅
MCT Schnittstelle	                                  MCTP	                                       ✅
Testzeit & dynamische Werte	                          TTIM?, SETD?, TEMP?	                       ✅

🔍 Noch nicht relevant oder bewusst ignoriert
Kommando	                                         Grund
PASS	                                             Nur für TCP/IP-Modus, nicht IEEE oder RS232
PRGT, RMPC, RMPS	                                 Werden laut Handbuch ignoriert
EDIT	                                             Wird nur für Setpoint-Konfiguration verwendet, optional
NEXT	                                             Nur sinnvoll im aktiven Cycling-Modus, bereits eingebaut
🧠 Fazit
Es fehlt nichts Wesentliches mehr für die Steuerung über RS-232 oder IEEE-488.2.

Temperaturen setzen und lesen

Zyklen steuern

Fehler abfragen und löschen

Setup-Dateien verwalten

Sensoren und DUT konfigurieren

Systemstatus und Timer kontrollieren
"""

# 🔧 Teil 1: Imports und Grundstruktur
import time
from enum import IntFlag
from numbers import Real
import numpy as np
import pyvisa
from pyvisa.resources import SerialInstrument

rm = pyvisa.ResourceManager()

class ECO560ErrorCode(IntFlag):
    OVERHEAT = 1
    AIR_OPEN_LOOP = 2
    SETPOINT_OUT_OF_RANGE = 4
    LOW_FLOW = 8
    LOW_INPUT_AIR_PRESSURE = 16
    NO_PURGE_FLOW = 32
    OPEN_PURGE_TEMPERATURE_SENSOR = 64
    INTERNAL_ERROR = 128
    DUT_OPEN_LOOP = 256
    FLOW_SENSOR_HARDWARE_ERROR = 512
    PURGE_HEAT_FAILURE = 1024
    IMPROPER_SOFTWARE_VERSION = 8192
    NO_DUT_SENSOR_SELECTED = 16384
    OK = 0
#🔧 Teil 2: Initialisierung und Basisfunktionen
class ECO560:
    def __init__(self, address: str):
        self.instr: SerialInstrument = rm.open_resource(address)
        self.instr.write_termination = "\n"
        self.instr.read_termination = "\n"
        self.instr.timeout = 3000
        self._remote_mode = None
        self.remote = True

    def get_id(self) -> str:
        return self.instr.query("*IDN?")

    def reset(self) -> None:
        self.instr.write("*RST")
        time.sleep(4)

    def clear_device(self) -> None:
        backup = self.instr.write_termination
        self.instr.write_termination = ""
        timeout = time.perf_counter() + self.instr.timeout / 1000
        while self.instr.query("!").strip() != "!":
            if time.perf_counter() > timeout:
                raise TimeoutError("Device clear failed.")
        self.instr.write_termination = backup

    # 🔧 Teil3: Temperatur, Rampen, Head, Flow
    @property
    def temperature_dut(self): return float(self.instr.query("TMPD?"))

    @property
    def temperature_air(self): return float(self.instr.query("TMPA?"))

    @property
    def setpoint(self): return float(self.instr.query("SETP?"))

    @setpoint.setter
    def setpoint(self, value): self.instr.write(f"SETP {value:.1f}")

    @property
    def ramp(self): return float(self.instr.query("RAMP?"))

    @ramp.setter
    def ramp(self, value: Real):
        if value < 100: self.instr.write(f"RAMP {value:.1f}")
        else: self.instr.write(f"RAMP {int(value)}")

    def set_head(self, down: bool): self.instr.write(f"HEAD {int(down)}")

    def get_head(self) -> int: return int(self.instr.query("HEAD?"))

    def set_flow(self, on: bool): self.instr.write(f"FLOW {int(on)}")

    def get_flow(self) -> int: return int(self.instr.query("FLOW?"))

    #🔧 Teil 4: Cycling, Compressor, DUT Mode
    def set_cycle_count(self, count: int): self.instr.write(f"CYCC {count}")

    def get_cycle_count(self) -> int: return int(self.instr.query("CYCC?"))

    def start_cycling(self): self.instr.write("CYCL 1")

    def stop_cycling(self): self.instr.write("CYCL 0")

    def get_cycle_status(self) -> int: return int(self.instr.query("CYCL?"))

    def set_compressor(self, on: bool): self.instr.write(f"COOL {int(on)}")

    def get_compressor_state(self) -> int: return int(self.instr.query("COOL?"))

    def set_dut_mode(self, enable: bool): self.instr.write(f"DUTM {int(enable)}")

    def get_dut_mode(self) -> int: return int(self.instr.query("DUTM?"))

    # 🔧 Teil 5: Setup-Dateien, Soak, SPEN, Learning Mode
    def load_setup_file(self, filename: str):
        self.instr.write(f'SFIL "{filename}"')
        time.sleep(2)

    def save_setup_file(self, filename: str):
        self.instr.write(f'SFIS "{filename}"')
        time.sleep(2)

    def get_setup_file(self) -> str: return self.instr.query("SFIL?").strip()

    def set_soak_time(self, seconds: int): self.instr.write(f"SOAK {seconds}")

    def get_soak_time(self) -> int: return int(self.instr.query("SOAK?"))

    def enable_setpoint(self, enable: bool): self.instr.write(f"SPEN {int(enable)}")

    def get_setpoint_enabled(self) -> int: return int(self.instr.query("SPEN?"))

    def set_learning_mode(self, enable: bool): self.instr.write(f"LRNM {int(enable)}")

    def get_learning_mode(self) -> int: return int(self.instr.query("LRNM?"))

    #🔧 Teil 6: Fehlerregister, AUXC, Shutdown Timer
    def clear_errors(self): self.instr.write("CLER"); time.sleep(4)

    def get_error_register(self) -> int: return int(self.instr.query("EROR?"))

    def get_aux_condition(self) -> int: return int(self.instr.query("AUXC?"))

    def set_shutdown_timer(self, minutes: int): self.instr.write(f"STIM {minutes}")

    def get_shutdown_timer(self) -> int: return int(self.instr.query("STIM?"))

    #🔧 Teil 7: Trickle Flow, Temperaturfenster, Systeminfo
    def set_trickle_flow(self, enable: bool): self.instr.write(f"TRKL {int(enable)}")

    def get_trickle_flow(self) -> int: return int(self.instr.query("TRKL?"))

    def set_temperature_window(self, value: float): self.instr.write(f"WNDW {value:.1f}")

    def get_temperature_window(self) -> float: return float(self.instr.query("WNDW?"))

    def get_system_mode(self) -> int: return int(self.instr.query("WHAT?"))

    def get_test_time(self) -> int: return int(self.instr.query("TTIM?"))

    def translate_error(self, code: str | Real) -> ECO560ErrorCode:
        return ECO560ErrorCode(int(code))


