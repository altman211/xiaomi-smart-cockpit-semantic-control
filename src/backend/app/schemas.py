from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class UserRole(str, Enum):
    OWNER = "OWNER"
    AUTHORIZED_USER = "AUTHORIZED_USER"
    TEMPORARY_GUEST = "TEMPORARY_GUEST"


class Target(str, Enum):
    DRIVER_WINDOW = "DRIVER_WINDOW"
    SEAT_HEATER = "SEAT_HEATER"
    CLIMATE = "CLIMATE"


class Action(str, Enum):
    OPEN = "OPEN"
    CLOSE = "CLOSE"
    SET_LEVEL = "SET_LEVEL"
    SET_TEMPERATURE = "SET_TEMPERATURE"


class Unit(str, Enum):
    PERCENT = "PERCENT"
    LEVEL = "LEVEL"
    CELSIUS = "CELSIUS"
    NONE = "NONE"


class Decision(str, Enum):
    EXECUTE = "EXECUTE"
    REQUIRE_CONFIRMATION = "REQUIRE_CONFIRMATION"
    REJECT = "REJECT"
    FAILED = "FAILED"


class VehicleState(BaseModel):
    speed_kmh: float | None = None
    current_climate_temperature: float | None = None


class StructuredTask(BaseModel):
    task_id: str
    target: Target
    action: Action
    value: float | int
    unit: Unit
    order: int
    ambiguous: bool = False
    conflict: bool = False


class AnalyzeRequest(BaseModel):
    command: str = Field(min_length=1)
    user_role: UserRole
    vehicle_state: VehicleState
    device_faults: list[Target] = Field(default_factory=list)


class TaskDecision(BaseModel):
    task_id: str
    decision: Decision
    reason: str
    matched_rule: str


class AnalyzeResponse(BaseModel):
    request_id: str
    tasks: list[StructuredTask]
    decisions: list[TaskDecision]


class Confirmation(BaseModel):
    task_id: str
    confirmed: bool


class ExecuteRequest(BaseModel):
    request_id: str
    confirmations: list[Confirmation] = Field(default_factory=list)
    current_vehicle_state: VehicleState


class FinalTaskResult(BaseModel):
    task_id: str
    final_status: Decision
    reason: str
    matched_rule: str


class ExecuteSummary(BaseModel):
    total: int
    success: int
    rejected: int
    failed: int
    confirmation_required: int


class ExecuteResponse(BaseModel):
    request_id: str
    status: str
    results: list[FinalTaskResult]
    summary: ExecuteSummary
    process_log: list[dict[str, Any]] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    detail: Any | None = None
