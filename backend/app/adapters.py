from .schemas import FinalTaskResult, StructuredTask, TaskDecision


def api_task_to_rule_task(task: StructuredTask) -> dict:
    return task.model_dump(mode="json")


def api_context_to_rule_context(user_role, vehicle_state, device_faults) -> dict:
    return {
        "user_role": user_role.value if hasattr(user_role, "value") else user_role,
        "vehicle_state": vehicle_state.model_dump(mode="json"),
        "device_faults": [fault.value if hasattr(fault, "value") else fault for fault in device_faults],
    }


def rule_result_to_api_decision(result: dict) -> TaskDecision:
    return TaskDecision(**result)


def rule_result_to_final_result(result: dict) -> FinalTaskResult:
    return FinalTaskResult(
        task_id=result["task_id"],
        final_status=result["decision"],
        reason=result["reason"],
        matched_rule=result["matched_rule"],
    )
