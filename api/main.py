from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from celery.result import AsyncResult
from typing import Any, Optional
from crewai import Crew, Process

import os

from tasks.celery_app import celery_app
from tasks.celery_task import run_research, run_market_research, run_maintenance_design

TEXT_FOLDER = "files_text"

os.makedirs(TEXT_FOLDER, exist_ok=True)

app = FastAPI()


class ResearchInput(BaseModel):
    topic: str
    audience: str


@app.post('/research')
async def research(data: ResearchInput):
    task = run_research.delay(data.topic, data.audience)

    return {
        'status': True,
        'message': None,
        'data': {
            'task_id': task.id
        }
    }


class MarketResearchInput(BaseModel):
    topic: str
    current_year: str


@app.post('/market-research')
async def market_research(data: MarketResearchInput):
    task = run_market_research.delay(data.topic, data.current_year)

    return {
        'status': True,
        'message': None,
        'data': {
            'task_id': task.id
        }
    }

@app.post('/txt-analyzer')
async def txt_analyzer(file: UploadFile = File(...)):
    if file.content_type != "text/plain":
        raise HTTPException(status_code=400, detail="file must be TXT")
    
    file_extension = os.path.splitext(file.filename)[1] or ".txt"
    unique_name = f"{uuid.uuid4(hex)(file_extension)}"
    file_loc = os.path.join(TEXT_FOLDER, unique_name)
    
    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)

    task = CeleryTask.file_txt_analyzer.delay(file_loc)

    return {"file_loc " : file_loc}

class MaintenanceDesignInput(BaseModel):
    hardware_type: str
    issue_description: str


@app.post('/maintenance-design')
async def maintenance_design(data: MaintenanceDesignInput):
    """
    Triggers the multi-agent Hardware Maintenance Record System design workflow.
    Sequential flow: System Analyst → DBA → Developer
    Returns a task_id to poll for status via GET /status/{task_id}
    """
    task = run_maintenance_design.delay(data.hardware_type, data.issue_description)

    return {
        'status': True,
        'message': None,
        'data': {
            'task_id': task.id
        }
    }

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
        'error': None
    }

    if task_result.state == 'SUCCESS':
        response['result'] = task_result.result
    elif task_result.state == 'FAILURE':
        response['error'] = str(task_result.info)

    return response