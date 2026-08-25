from .adapters import api_context_to_rule_context, api_task_to_rule_task, rule_result_to_final_result
from .rule_engine import apply_confirmation, evaluate_task
from .schemas import Decision, ExecuteSummary


def validate_confirmations(tasks, confirmations):
    task_ids = {task.task_id for task in tasks}
    seen = set()
    for item in confirmations:
        if item.task_id in seen:
            raise ValueError(f"重复确认任务：{item.task_id}")
        if item.task_id not in task_ids:
            raise ValueError(f"确认任务不存在：{item.task_id}")
        seen.add(item.task_id)


def execute_saved_request(saved: dict, confirmations, current_vehicle_state):
    tasks = saved["structured_tasks"]
    validate_confirmations(tasks, confirmations)
    confirmation_map = {item.task_id: item.confirmed for item in confirmations}
    base_context = saved["context"]
    context = api_context_to_rule_context(
        base_context.user_role,
        current_vehicle_state,
        base_context.device_faults,
    )

    results = []
    for task in tasks:
        if task.task_id in confirmation_map and confirmation_map[task.task_id] is False:
            results.append(rule_result_to_final_result(apply_confirmation(task.task_id, False)))
            continue

        rule_result = evaluate_task(api_task_to_rule_task(task), context)
        if rule_result["decision"] == Decision.REQUIRE_CONFIRMATION.value and confirmation_map.get(task.task_id) is True:
            rule_result = {
                "task_id": task.task_id,
                "decision": Decision.EXECUTE.value,
                "reason": "用户已确认，模拟执行成功",
                "matched_rule": "CONFIRMATION-USER-ACCEPT",
            }
        elif rule_result["decision"] == Decision.EXECUTE.value:
            rule_result = {
                **rule_result,
                "reason": "模拟执行成功",
            }
        results.append(rule_result_to_final_result(rule_result))

    summary = ExecuteSummary(
        total=len(results),
        success=sum(1 for item in results if item.final_status == Decision.EXECUTE),
        rejected=sum(1 for item in results if item.final_status == Decision.REJECT),
        failed=sum(1 for item in results if item.final_status == Decision.FAILED),
        confirmation_required=sum(1 for item in results if item.final_status == Decision.REQUIRE_CONFIRMATION),
    )
    return results, summary
