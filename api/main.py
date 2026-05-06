from fastapi import (
    FastAPI,
    UploadFile,
    File,
    BackgroundTasks,
    HTTPException,
    Response,
    Request,
)
from pydantic import BaseModel
from celery.result import AsyncResult
from typing import Any, Optional

import os
import uuid
import json
from http import HTTPStatus
import shutil

from tasks.celery_app import celery_app
import tasks.celery_task as celeryTask

TEXT_FOLDER  = "files_text"
EXCEL_FOLDER = "excel_files"
JSON_FOLDER  = "json_files"
UPLOAD_DIR = "uploads"

os.makedirs(TEXT_FOLDER,  exist_ok=True)
os.makedirs(EXCEL_FOLDER, exist_ok=True)
os.makedirs(JSON_FOLDER,  exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI()


# ---------------------------------------------------------------------------
# Existing endpoints
# ---------------------------------------------------------------------------

class ResearchInput(BaseModel):
    topic: str
    audience: str


@app.post('/research')
async def research(data: ResearchInput):
    task = celeryTask.run_research.delay(data.topic, data.audience)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


class MarketResearchInput(BaseModel):
    topic: str
    current_year: str


@app.post('/market-research')
async def market_research(data: MarketResearchInput):
    task = celeryTask.run_market_research.delay(data.topic, data.current_year)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


class MaintenanceDesignInput(BaseModel):
    hardware_type: str
    issue_description: str


@app.post('/maintenance-design')
async def maintenance_design(data: MaintenanceDesignInput):
    task = celeryTask.run_maintenance_design.delay(data.hardware_type, data.issue_description)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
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
        if isinstance(task_result.result, str):
            try:
                response['result'] = json.loads(task_result.result)
            except Exception:
                response['result'] = task_result.result
        else:
            response['result'] = task_result.result
    elif task_result.state == 'FAILURE':
        response['error'] = str(task_result.info)

    return response


@app.post('/file-text-analyzer')
async def file_text_analyzer(file: UploadFile = File(...)):
    if file.content_type != 'text/plain':
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='File must be a text/plain'
        )

    file_extention = os.path.splitext(file.filename)[1] or '.text'
    unique_name = f'{uuid.uuid4().hex}{file_extention}'
    file_location = os.path.join(TEXT_FOLDER, unique_name)

    content = await file.read()
    with open(file_location, 'wb') as buffer:
        buffer.write(content)

    task = celeryTask.run_file_text_analyzer.delay(file_location)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


@app.post('/excel-anomali')
async def excel_anomali(file: UploadFile = File(...)):
    if file.content_type != 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='File must be excel'
        )

    file_extention = os.path.splitext(file.filename)[1] or '.xlsx'
    unique_name = f'{uuid.uuid4().hex}{file_extention}'
    file_location = os.path.join(TEXT_FOLDER, unique_name)

    content = await file.read()
    with open(file_location, 'wb') as buffer:
        buffer.write(content)

    task = celeryTask.deteksi_anomal_excel.delay(file_location)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


@app.post('/analisa-json')
async def analisa_json(file: UploadFile = File(...)):
    if file.content_type not in ('application/json', 'text/plain'):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='File must be a JSON file (.json)'
        )

    file_extention = os.path.splitext(file.filename)[1] or '.json'
    unique_name = f'{uuid.uuid4().hex}{file_extention}'
    file_location = os.path.join(JSON_FOLDER, unique_name)

    content = await file.read()
    with open(file_location, 'wb') as buffer:
        buffer.write(content)

    task = celeryTask.run_analisajson.delay(file_location)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


@app.post('/analisa-excel')
async def analisa_excel(file: UploadFile = File(...)):
    if file.content_type != 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='File must be an Excel file (.xlsx)'
        )

    file_extention = os.path.splitext(file.filename)[1] or '.xlsx'
    unique_name = f'{uuid.uuid4().hex}{file_extention}'
    file_location = os.path.join(EXCEL_FOLDER, unique_name)

    content = await file.read()
    with open(file_location, 'wb') as buffer:
        buffer.write(content)

    task = celeryTask.run_analisaexcel.delay(file_location)
    return {
        'status': True,
        'message': None,
        'data': {'task_id': task.id}
    }


# ---------------------------------------------------------------------------
# NEW endpoint — Prophet Time Series Prediction (Tugas 2)
# ---------------------------------------------------------------------------

@app.post("/analyze")
async def analyze_uploaded_file(file: UploadFile = File(...)):
    """
    Upload a file and immediately trigger the Prophet analysis.
    The filename is handled dynamically.
    """
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Invalid format. Please upload an Excel file.")

    # Generate a unique file path to avoid conflicts and ensure the worker can access it
    file_extension = os.path.splitext(file.filename)[1] or ".xlsx"  # Default to .xlsx if no extension
    unique_filename = f"{uuid.uuid4()}{file_extension}"

    # Define the dynamic file path
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    absolute_file_path = os.path.abspath(file_path)

    try:
        # Save the uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Trigger Celery task with the dynamic filename
        # We pass the path so the worker knows exactly where it is
        task = celeryTask.run_analysis_task.delay(absolute_file_path)
        
        return {
            "task_id": task.id, 
            "status": "Started", 
            "filename": file.filename,
            "unique_filename": unique_filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))