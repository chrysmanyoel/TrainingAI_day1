import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tasks.celery_app import celery_app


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
    
@celery_app.task(bind=True, name="file-txt-anaylzer")
def file_txt_analyzer(self, file:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {file}'})
    try:
        result = FileAnlyzer().crew().kickoff(inputs={"file":file})
        return result.raw
    except Exception as e:
        logger.error(f'Task failed with error:')