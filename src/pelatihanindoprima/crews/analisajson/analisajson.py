from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import FileReadTool

from pydantic import BaseModel, Field


@CrewBase
class AnalisaJSON():
    """AnalisaJSON crew - Crew untuk analisa file JSON"""

    agents: list[BaseAgent]
    tasks: list[Task]
    file_read_tool = FileReadTool()

    class OutputJSONAnalyzer(BaseModel):
        insight: str
        indicator: str
        value: str

    class output_json_analyzer_schema(BaseModel):
        analyzer: list['OutputJSONAnalyzer'] = Field(..., min_length=5)

    @agent
    def json_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['json_analyzer'],  # type: ignore[index]
            verbose=True,
            tools=[self.file_read_tool]
        )

    @task
    def json_analyzer_task(self) -> Task:
        return Task(
            config=self.tasks_config['json_analyzer_task'],  # type: ignore[index]
            output_json=self.output_json_analyzer_schema
        )

    @crew
    def crew(self) -> Crew:
        """Creates the AnalisaJSON crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )