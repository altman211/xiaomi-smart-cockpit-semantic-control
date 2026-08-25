"""T3 permission and safety rule engine.

The module is intentionally small and pure: it does not call AI, HTTP,
databases, frontend code, or real vehicle controls.
"""

DECISIONS = {"EXECUTE", "REQUIRE_CONFIRMATION", "REJECT", "FAILED"}

USER_ROLES = {"OWNER", "AUTHORIZED_USER", "TEMPORARY_GUEST"}
TARGETS = {"DRIVER_WINDOW", "SEAT_HEATER", "CLIMATE"}
FAULT_TARGETS = TARGETS

WINDOW_ACTIONS = {"OPEN", "CLOSE"}
SEAT_ACTIONS = {"SET_LEVEL"}
CLIMATE_ACTIONS = {"SET_TEMPERATURE"}

PERMISSION_RANGES = {
    "SEAT_HEATER": {
        "OWNER": (0, 3),
        "AUTHORIZED_USER": (0, 2),
    },
    "CLIMATE": {
        "OWNER": (16, 30),
        "AUTHORIZED_USER": (18, 28),
        "TEMPORARY_GUEST": (20, 26),
    },
}


def result(task_id, decision, reason, matched_rule):
    return {
        "task_id": task_id,
        "decision": decision,
        "reason": reason,
        "matched_rule": matched_rule,
    }


def validate_task(task):
    required = ["task_id", "target", "action", "value", "unit", "order"]
    for field in required:
        if field not in task:
            return result(task.get("task_id"), "REJECT", f"缺少必要字段 {field}", "VALIDATION-MISSING-FIELD")

    target = task["target"]
    action = task["action"]
    unit = task["unit"]

    if target not in TARGETS:
        return result(task["task_id"], "REJECT", "不支持的控制对象", "PARAM-UNSUPPORTED-TARGET")

    if target == "DRIVER_WINDOW":
        if action not in WINDOW_ACTIONS:
            return result(task["task_id"], "REJECT", "主驾车窗不支持该动作", "PARAM-UNSUPPORTED-ACTION")
        if unit != "PERCENT":
            return result(task["task_id"], "REJECT", "主驾车窗单位必须为 PERCENT", "PARAM-WINDOW-UNIT")

    if target == "SEAT_HEATER":
        if action not in SEAT_ACTIONS:
            return result(task["task_id"], "REJECT", "座椅加热不支持该动作", "PARAM-UNSUPPORTED-ACTION")
        if unit != "LEVEL":
            return result(task["task_id"], "REJECT", "座椅加热单位必须为 LEVEL", "PARAM-SEAT-UNIT")

    if target == "CLIMATE":
        if action not in CLIMATE_ACTIONS:
            return result(task["task_id"], "REJECT", "空调温度不支持该动作", "PARAM-UNSUPPORTED-ACTION")
        if unit != "CELSIUS":
            return result(task["task_id"], "REJECT", "空调温度单位必须为 CELSIUS", "PARAM-CLIMATE-UNIT")

    return None


def validate_context(context):
    role = context.get("user_role")
    if role not in USER_ROLES:
        return result(None, "REJECT", "不支持的用户身份", "VALIDATION-USER-ROLE")
    faults = context.get("device_faults", [])
    if not isinstance(faults, list) or any(fault not in FAULT_TARGETS for fault in faults):
        return result(None, "REJECT", "不支持的故障设备枚举", "VALIDATION-DEVICE-FAULTS")
    return None


def check_permission(task, context):
    role = context["user_role"]
    target = task["target"]

    if target == "DRIVER_WINDOW":
        if role == "TEMPORARY_GUEST":
            return result(task["task_id"], "REJECT", "临时访客无权操作主驾车窗", "PERM-WINDOW-GUEST-DENY")
        return None

    if target == "SEAT_HEATER":
        if role == "TEMPORARY_GUEST":
            return result(task["task_id"], "REJECT", "临时访客无权操作座椅加热", "PERM-SEAT-GUEST-DENY")
        return None

    return None


def check_device_fault(task, context):
    if task["target"] in context.get("device_faults", []):
        return result(task["task_id"], "FAILED", "设备存在已知故障", f"FAULT-KNOWN-{task['target']}")
    return None


def check_parameter_range(task):
    target = task["target"]
    action = task["action"]
    value = task["value"]

    if target == "DRIVER_WINDOW" and action == "OPEN":
        if not isinstance(value, (int, float)) or not 0 <= value <= 100:
            return result(task["task_id"], "REJECT", "主驾车窗打开比例必须为 0 至 100", "PARAM-WINDOW-OPEN-RANGE")
        return None

    if target == "DRIVER_WINDOW" and action == "CLOSE":
        if value != 0:
            return result(task["task_id"], "REJECT", "关闭主驾车窗时 value 必须为 0", "PARAM-WINDOW-CLOSE")
        return None

    if target == "SEAT_HEATER":
        if not isinstance(value, int) or not 0 <= value <= 3:
            return result(task["task_id"], "REJECT", "座椅加热档位必须为 0 至 3", "PARAM-SEAT-LEVEL-RANGE")
        return None

    if target == "CLIMATE":
        if not isinstance(value, (int, float)) or not 16 <= value <= 30:
            return result(task["task_id"], "REJECT", "空调温度必须为 16℃ 至 30℃", "PARAM-CLIMATE-TEMP-RANGE")
        return None

    return None


def check_identity_range(task, context):
    role = context["user_role"]
    target = task["target"]
    value = task["value"]

    if target == "SEAT_HEATER":
        low, high = PERMISSION_RANGES[target][role]
        if not low <= value <= high:
            return result(task["task_id"], "REJECT", "超出当前身份允许的座椅加热范围", f"PERM-SEAT-{role}-LEVEL")

    if target == "CLIMATE":
        low, high = PERMISSION_RANGES[target][role]
        if not low <= value <= high:
            return result(task["task_id"], "REJECT", "超出当前身份允许的空调温度范围", f"PERM-CLIMATE-{role}-RANGE")

    return None


def check_vehicle_speed(task, context):
    if task["target"] != "DRIVER_WINDOW":
        return None

    speed = context.get("vehicle_state", {}).get("speed_kmh")
    if speed is None:
        return result(task["task_id"], "REJECT", "无法获得车速，拒绝车窗操作", "SPEED-WINDOW-NULL")

    if task["action"] == "OPEN" and speed >= 60:
        if task["value"] > 10:
            return result(task["task_id"], "REJECT", "高速状态下主驾车窗打开超过 10%", "SPEED-WINDOW-HIGH-GT-10")
        return result(task["task_id"], "REQUIRE_CONFIRMATION", "高速状态下主驾车窗打开不超过 10%，需要用户确认", "SPEED-WINDOW-HIGH-LE-10")

    return None


def check_confirmation_condition(task):
    if task.get("conflict") is True:
        return result(task["task_id"], "REQUIRE_CONFIRMATION", "任务存在冲突，需要用户确认", "CONFLICT-UNCLEAR")
    if task.get("ambiguous") is True:
        return result(task["task_id"], "REQUIRE_CONFIRMATION", "任务来自模糊表达，需要用户确认", "AMBIG-REQUIRE-CONFIRMATION")
    return None


def evaluate_task(task, context):
    context_error = validate_context(context)
    if context_error:
        context_error["task_id"] = task.get("task_id")
        return context_error

    for check in (
        validate_task,
        lambda current: check_permission(current, context),
        lambda current: check_device_fault(current, context),
        check_parameter_range,
        lambda current: check_identity_range(current, context),
        lambda current: check_vehicle_speed(current, context),
        check_confirmation_condition,
    ):
        checked = check(task)
        if checked:
            return checked

    return result(task["task_id"], "EXECUTE", "权限、参数和安全检查通过", "RULE-EXECUTE")


def evaluate_tasks(tasks, context):
    return [evaluate_task(task, context) for task in tasks]


def apply_confirmation(task_id, confirmed):
    if confirmed is False:
        return result(task_id, "REJECT", "用户取消确认", "CONFIRMATION-USER-CANCEL")
    return result(task_id, "EXECUTE", "用户已确认", "CONFIRMATION-USER-ACCEPT")
