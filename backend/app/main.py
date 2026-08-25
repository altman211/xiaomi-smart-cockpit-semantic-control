from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .adapters import api_context_to_rule_context, api_task_to_rule_task, rule_result_to_api_decision
from .ai_parser import parse_command
from .executor import execute_saved_request
from .rule_engine import evaluate_task
from .schemas import AnalyzeRequest, AnalyzeResponse, ErrorResponse, ExecuteRequest, ExecuteResponse
from .store import create_request, get_process_log, get_request, save_execution


app = FastAPI(title="AI Cockpit MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/command/analyze", response_model=AnalyzeResponse, responses={400: {"model": ErrorResponse}})
def analyze_command(payload: AnalyzeRequest):
    tasks = parse_command(payload.command)
    context = api_context_to_rule_context(payload.user_role, payload.vehicle_state, payload.device_faults)
    decisions = [rule_result_to_api_decision(evaluate_task(api_task_to_rule_task(task), context)) for task in tasks]
    request_id = create_request(payload.command, tasks, decisions, payload)
    return AnalyzeResponse(request_id=request_id, tasks=tasks, decisions=decisions)


@app.post("/api/command/execute", response_model=ExecuteResponse, responses={404: {"model": ErrorResponse}})
def execute_command(payload: ExecuteRequest):
    saved = get_request(payload.request_id)
    if saved is None:
        raise HTTPException(status_code=404, detail={"error_code": "REQUEST_NOT_FOUND", "message": "request_id 不存在"})

    try:
        results, summary = execute_saved_request(saved, payload.confirmations, payload.current_vehicle_state)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail={"error_code": "INVALID_CONFIRMATION", "message": str(exc)}) from exc
    save_execution(payload.request_id, payload.confirmations, payload.current_vehicle_state, results)
    return ExecuteResponse(
        request_id=payload.request_id,
        status="COMPLETED",
        results=results,
        summary=summary,
        process_log=get_process_log(payload.request_id),
    )
