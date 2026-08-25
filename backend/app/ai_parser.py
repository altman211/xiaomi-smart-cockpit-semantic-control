import re

from .schemas import Action, StructuredTask, Target, Unit


def _number_before_percent(command: str, default: int) -> int:
    match = re.search(r"(\d+)\s*%?", command)
    if match:
        return int(match.group(1))
    return default


def parse_command(command: str) -> list[StructuredTask]:
    """Mock parser. Real LLM mode can later replace only this boundary."""
    normalized = command.strip()
    tasks: list[StructuredTask] = []

    if "座椅" in normalized:
        tasks.append(
            StructuredTask(
                task_id=f"task-{len(tasks) + 1:02d}",
                target=Target.SEAT_HEATER,
                action=Action.SET_LEVEL,
                value=2,
                unit=Unit.LEVEL,
                order=len(tasks) + 1,
            )
        )

    if "空调" in normalized:
        tasks.append(
            StructuredTask(
                task_id=f"task-{len(tasks) + 1:02d}",
                target=Target.CLIMATE,
                action=Action.SET_TEMPERATURE,
                value=22,
                unit=Unit.CELSIUS,
                order=len(tasks) + 1,
            )
        )

    if "车窗" in normalized or not tasks:
        ambiguous = "留条缝" in normalized or "开一点" in normalized
        value = 10 if ambiguous else _number_before_percent(normalized, 50)
        tasks.insert(
            0,
            StructuredTask(
                task_id="task-01",
                target=Target.DRIVER_WINDOW,
                action=Action.OPEN,
                value=value,
                unit=Unit.PERCENT,
                order=1,
                ambiguous=ambiguous,
            ),
        )
        for index, task in enumerate(tasks, start=1):
            task.task_id = f"task-{index:02d}"
            task.order = index

    return tasks[:5]
