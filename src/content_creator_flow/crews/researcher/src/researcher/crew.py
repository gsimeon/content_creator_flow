from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from crewai_tools import SerperDevTool

@CrewBase
class Researcher():
    """Researcher crew with Gemini Google Search integration"""

    agents: List[BaseAgent]
    tasks: List[Task]
    
    # Configure Gemini 2.5 Flash with 100K tokens for comprehensive outputs
    gemini_llm = LLM(
        model="gemini/gemini-2.5-flash",
        max_tokens=100_000 
    )

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            verbose=True,
            tools=[SerperDevTool()],
            llm=self.gemini_llm
        )

    @agent
    def report_generator(self) -> Agent:
        return Agent(
            config=self.agents_config['report_generator'], # type: ignore[index]
            verbose=True,
            llm=self.gemini_llm
        )
    
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
            verbose=True,
            markdown=True
        )
    
    @task
    def report_generation_task(self) -> Task:
        return Task(
            config=self.tasks_config['report_generation_task'], # type: ignore[index]
            verbose=True,
            markdown=True,
            output_file='output/report.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Researcher crew"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )
