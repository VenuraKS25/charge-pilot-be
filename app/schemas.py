from typing import List, Optional
from pydantic import BaseModel

class BatteryData(BaseModel):
    v: float      # Changed from str to float
    c: float      # Changed from str to float
    soc: int
    temp: float   # Changed from str to float
    diff: float   # Changed from str to float
    bal: bool
    cells: List[float] # Changed from List[str] to List[float]

class SystemData(BaseModel):
    st: int
    w: int

class InverterData(BaseModel):
    bulk: float   # Changed from str to float
    float: float  # Changed from str to float
    mode: str     # Keep as str ("00", "02")

class TelemetryPacket(BaseModel):
    bat: BatteryData
    sys: SystemData
    inv: InverterData