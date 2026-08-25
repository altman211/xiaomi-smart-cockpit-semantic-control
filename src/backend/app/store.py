from uuid import uuid4


REQUEST_STORE: dict[str, dict] = {}


def create_request(command, tasks, decisions, context) -> str:
    request_id = f"req-{uuid4().hex[:8]}"
    REQUEST_STORE[request_id] = {
        "request_id": request_id,
        "original_command": command,
        "user_role": context.user_role.value,
        "initial_vehicle_state": context.vehicle_state.model_dump(mode="json"),
        "structured_tasks": tasks,
        "initial_decisions": decisions,
        "context": context,
        "confirmations": [],
        "latest_vehicle_state": None,
        "final_results": [],
        "process_log": [
            {"step": "analyze.request_received", "command": command},
            {"step": "analyze.tasks_created", "task_ids": [task.task_id for task in tasks]},
            {"step": "analyze.initial_decisions", "decisions": [decision.model_dump(mode="json") for decision in decisions]},
        ],
    }
    return request_id


def get_request(request_id: str) -> dict | None:
    return REQUEST_STORE.get(request_id)


def save_execution(request_id: str, confirmations, vehicle_state, final_results) -> None:
    if request_id in REQUEST_STORE:
        REQUEST_STORE[request_id]["confirmations"] = [item.model_dump(mode="json") for item in confirmations]
        REQUEST_STORE[request_id]["latest_vehicle_state"] = vehicle_state.model_dump(mode="json")
        REQUEST_STORE[request_id]["final_results"] = final_results
        REQUEST_STORE[request_id]["process_log"].extend(
            [
                {"step": "execute.confirmations_received", "confirmations": REQUEST_STORE[request_id]["confirmations"]},
                {"step": "execute.latest_vehicle_state", "vehicle_state": REQUEST_STORE[request_id]["latest_vehicle_state"]},
                {"step": "execute.final_results", "results": [result.model_dump(mode="json") for result in final_results]},
            ]
        )


def get_process_log(request_id: str) -> list[dict]:
    if request_id not in REQUEST_STORE:
        return []
    return REQUEST_STORE[request_id]["process_log"]


def clear_store() -> None:
    REQUEST_STORE.clear()
