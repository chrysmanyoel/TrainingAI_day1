from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent


@CrewBase
class Latihan1SystemAnalyst():
    """Latihan1SystemAnalyst crew for hardware maintenance analysis"""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def problem_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['problem_analyzer'],  # type: ignore[index]
            verbose=True
        )

    @agent
    def requirement_generator(self) -> Agent:
        return Agent(
            config=self.agents_config['requirement_generator'],  # type: ignore[index]
            verbose=True
        )

    @task
    def analyzing_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyzing_task'],  # type: ignore[index]
        )

    @task
    def requirement_task(self) -> Task:
        return Task(
            config=self.tasks_config['requirement_task'],  # type: ignore[index]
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