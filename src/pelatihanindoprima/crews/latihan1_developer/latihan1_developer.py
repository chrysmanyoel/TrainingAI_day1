import os
import yaml
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent


@CrewBase
class Latihan1Developer():
    """Latihan1Developer crew for hardware maintenance solution design"""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def solution_architect(self) -> Agent:
        return Agent(
            config=self.agents_config['solution_architect'],  # type: ignore[index]
            verbose=True
        )

    @agent
    def task_breakdown_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['task_breakdown_agent'],  # type: ignore[index]
            verbose=True
        )

    @task
    def architecture_task(self) -> Task:
        return Task(
            config=self.tasks_config['architecture_task'],  # type: ignore[index]
        )

    @task
    def task_breakdown_task(self) -> Task:
        return Task(
            config=self.tasks_config['task_breakdown_task'],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

    def run(self, input_data: dict) -> str:
        result = self.crew().kickoff(inputs=input_data)
        return result.raw