from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import FileReadTool

from pydantic import BaseModel, Field


@CrewBase
class AnalisaExcel():
    """AnalisaExcel crew - Crew untuk analisa file Excel (.xlsx)"""

    agents: list[BaseAgent]
    tasks: list[Task]

    file_read_tool = FileReadTool()

    class OutputExcelAnalyzer(BaseModel):
        insight: str
        topic: str

    class output_excel_analyzer_schema(BaseModel):
        analyzer: list['OutputExcelAnalyzer'] = Field(..., min_length=5)

    @agent
    def excel_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['excel_analyzer'],  # type: ignore[index]
            verbose=True,
            tools=[self.file_read_tool]
        )

    @task
    def excel_analyzer_task(self) -> Task:
        return Task(
            config=self.tasks_config['excel_analyzer_task'],  # type: ignore[index]
            output_file='output/excel_file.md',
            # output_json=self.output_excel_analyzer_schema  # uncomment to enforce JSON schema
        )

    @crew
    def crew(self) -> Crew:
        """Creates the AnalisaExcel crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )