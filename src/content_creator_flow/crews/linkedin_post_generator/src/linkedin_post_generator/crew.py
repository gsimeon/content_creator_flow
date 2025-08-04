from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from crewai_tools import SerperDevTool

@CrewBase
class LinkedinPostGenerator():
    """LinkedinPostGenerator crew with Gemini Google Search integration"""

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
    def linkedin_post_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['linkedin_post_writer'], # type: ignore[index]
            verbose=True,
            llm=self.gemini_llm
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def linkedin_post_writer_task(self) -> Task:
        return Task(
            config=self.tasks_config['linkedin_post_writer_task'], # type: ignore[index]
            output_file='output/linkedin_post.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the LinkedinPostGenerator crew"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )
