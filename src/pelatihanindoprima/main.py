from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from celery.result import AsyncResult
from typing import Any, Optional

from tasks.celery_app import celery_app
from tasks.celery_task import (
    run_research,
    run_market_research,
    run_maintenance_design,
    analyze_task,
    solution_task,
)

app = FastAPI()


# ── Existing models & endpoints ────────────────────────────────────────────────

class ResearchInput(BaseModel):
    topic: str
    audience: str


@app.post('/research')
async def research(data: ResearchInput):
    task = run_research.delay(data.topic, data.audience)
    return {'status': True, 'message': None, 'data': {'task_id': task.id}}


class MarketResearchInput(BaseModel):
    topic: str
    current_year: str


@app.post('/market-research')
async def market_research(data: MarketResearchInput):
    task = run_market_research.delay(data.topic, data.current_year)
    return {'status': True, 'message': None, 'data': {'task_id': task.id}}


class MaintenanceDesignInput(BaseModel):
    hardware_type: str
    issue_description: str


@app.post('/maintenance-design')
async def maintenance_design(data: MaintenanceDesignInput):
    """
    Triggers the multi-agent Hardware Maintenance Record System design workflow.
    Sequential flow: System Analyst → Developer
    Returns a task_id to poll for status via GET /status/{task_id}
    """
    task = run_maintenance_design.delay(data.hardware_type, data.issue_description)
    return {'status': True, 'message': None, 'data': {'task_id': task.id}}


# ── New maintenance endpoints ──────────────────────────────────────────────────

class MaintenanceAnalyzeInput(BaseModel):
    hardware_type: str
    issue_description: str


@app.post('/maintenance/analyze')
async def maintenance_analyze(data: MaintenanceAnalyzeInput):
    """
    POST /maintenance/analyze
    Runs the System Analyst crew to diagnose a hardware issue.
    Returns a task_id; poll GET /status/{task_id} for the analysis_result.
    """
    task = analyze_task.delay(data.hardware_type, data.issue_description)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id},
    }


class MaintenanceSolutionInput(BaseModel):
    hardware_type: str
    issue_description: str


@app.post('/maintenance/solution')
async def maintenance_solution(data: MaintenanceSolutionInput):
    """
    POST /maintenance/solution
    Runs System Analyst crew then Developer crew sequentially.
    Returns a task_id; poll GET /status/{task_id} for analysis_result + final_solution.
    """
    task = solution_task.delay(data.hardware_type, data.issue_description)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id},
    }


# ── Status endpoint ────────────────────────────────────────────────────────────

class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None


@app.get('/status/{task_id}', response_model=TaskStatus)
async def get_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        'task_id': task_id,
        'status': task_result.state,
        'result': None,
        'error': None,
    }

    if task_result.state == 'SUCCESS':
        response['result'] = task_result.result
    elif task_result.state == 'FAILURE':
        response['error'] = str(task_result.info)

    return response