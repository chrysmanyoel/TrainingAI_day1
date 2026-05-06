import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from tasks.celery_app import celery_app

from src.pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
from src.pelatihanindoprima.crews.analisator.analisator import Analisator
from src.pelatihanindoprima.crews.file_analyzer.file_analyzer import FileAnalyzer
from src.pelatihanindoprima.crews.latihan1_developer.latihan1_developer import Latihan1Developer
from src.pelatihanindoprima.crews.crew_anomali.crew_anomali import CrewAnomali
from src.pelatihanindoprima.crews.analisajson.analisajson import AnalisaJSON
from src.pelatihanindoprima.crews.analisaexcel.analisaexcel import AnalisaExcel
from src.pelatihanindoprima.crews.tugas2prophet.tugas2prophet import Tugas2Prophet   

import logging

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Existing tasks
# ---------------------------------------------------------------------------

@celery_app.task(bind=True)
def run_research(self, topic: str, audience: str):
    try:
        from pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
        result = ContentCrew().crew().kickoff(inputs={"topic": topic, "audience": audience})
        return {"result": result.raw}
    except Exception as e:
        raise self.retry(exc=e, countdown=5, max_retries=3)


@celery_app.task(bind=True)
def run_market_research(self, topic: str, current_year: str):
    try:
        from pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
        result = ContentCrew().crew().kickoff(inputs={"topic": topic, "current_year": current_year})
        return {"result": result.raw}
    except Exception as e:
        raise self.retry(exc=e, countdown=5, max_retries=3)


@celery_app.task(bind=True)
def run_maintenance_design(self, hardware_type: str, issue_description: str):
    try:
        from pelatihanindoprima.crews.latihan1_system_analyst.latihan1_system_analyst import Latihan1SystemAnalyst
        from pelatihanindoprima.crews.latihan1_developer.latihan1_developer import Latihan1Developer

        analyst_input = {
            "hardware_type": hardware_type,
            "issue_description": issue_description,
        }
        analysis_result = Latihan1SystemAnalyst().run(analyst_input)

        dev_input = {
            "hardware_type": hardware_type,
            "issue_description": issue_description,
            "analysis_result": analysis_result,
        }
        final_solution = Latihan1Developer().run(dev_input)

        return {
            "analysis_result": analysis_result,
            "final_solution": final_solution,
        }
    except Exception as e:
        raise self.retry(exc=e, countdown=5, max_retries=3)


@celery_app.task(bind=True)
def analyze_task(self, hardware_type: str, issue_description: str):
    try:
        from pelatihanindoprima.crews.latihan1_system_analyst.latihan1_system_analyst import Latihan1SystemAnalyst

        input_data = {
            "hardware_type": hardware_type,
            "issue_description": issue_description,
        }
        result = Latihan1SystemAnalyst().run(input_data)
        return {"analysis_result": result}
    except Exception as e:
        raise self.retry(exc=e, countdown=5, max_retries=3)


@celery_app.task(bind=True)
def solution_task(self, hardware_type: str, issue_description: str):
    try:
        from pelatihanindoprima.crews.latihan1_system_analyst.latihan1_system_analyst import Latihan1SystemAnalyst
        from pelatihanindoprima.crews.latihan1_developer.latihan1_developer import Latihan1Developer

        analyst_input = {
            "hardware_type": hardware_type,
            "issue_description": issue_description,
        }
        analysis_result = Latihan1SystemAnalyst().run(analyst_input)

        dev_input = {
            "hardware_type": hardware_type,
            "issue_description": issue_description,
            "analysis_result": analysis_result,
        }
        final_solution = Latihan1Developer().run(dev_input)

        return {
            "analysis_result": analysis_result,
            "final_solution": final_solution,
        }
    except Exception as e:
        raise self.retry(exc=e, countdown=5, max_retries=3)


@celery_app.task(bind=True, name='file_text_analyzer')
def run_file_text_analyzer(self, file: str):
    self.update_state(
        state='RUNNING',
        meta={'current': f'start job for {file}'}
    )
    try:
        result = FileAnalyzer().crew().kickoff(inputs={'file': file})
        return result.json_dict
    except Exception as e:
        return str(e)


@celery_app.task(bind=True, name='deteksi-anomali-excel')
def deteksi_anomal_excel(self, file: str):
    self.update_state(
        state='RUNNING',
        meta={'current': f'start job for {file}'}
    )
    try:
        result = CrewAnomali().crew().kickoff(inputs={'file': file})
        return result.json_dict
    except Exception as e:
        return str(e)


@celery_app.task(bind=True, name='analisa-json')
def run_analisajson(self, file: str):
    """
    Celery task untuk analisa file JSON menggunakan crew AnalisaJSON.
    Dipanggil dari endpoint POST /analisa-json
    """
    self.update_state(
        state='RUNNING',
        meta={'current': f'Memulai analisa JSON untuk file: {file}'}
    )
    try:
        result = AnalisaJSON().crew().kickoff(inputs={'file': file})
        return result.json_dict
    except Exception as e:
        logger.error(f'[analisa-json] Error: {e}')
        return str(e)


@celery_app.task(bind=True, name='analisa-excel')
def run_analisaexcel(self, file: str):
    """
    Celery task untuk analisa file Excel (.xlsx) menggunakan crew AnalisaExcel.
    Dipanggil dari endpoint POST /analisa-excel
    """
    self.update_state(
        state='RUNNING',
        meta={'current': f'Memulai analisa Excel untuk file: {file}'}
    )
    try:
        result = AnalisaExcel().crew().kickoff(inputs={'file': file})
        return result.json_dict
    except Exception as e:
        logger.error(f'[analisa-excel] Error: {e}')
        return str(e)


# ---------------------------------------------------------------------------
# NEW task — Tugas 2 Prophet (Time Series Prediction)
# ---------------------------------------------------------------------------

@celery_app.task(bind=True)
def run_analysis_task(self, file_path: str):
    """Celery task to trigger the CrewAI analysis."""
    try:
        inputs = {
            'file_path': file_path # Use the dynamic file path provided by the API
        }
        result = Tugas2Prophet().crew().kickoff(inputs=inputs)
        return str(result)
    except Exception as e:
        logger.error("Error occurred while running analysis task: %s", traceback.format_exc())
        self.retry(exc=e, countdown=60, max_retries=3)