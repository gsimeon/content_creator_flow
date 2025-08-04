from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List, Tuple, Any
from crewai_tools import SerperDevTool
from crewai import TaskOutput
import re
import json

@CrewBase
class Blogger():
    """New York Times-style Blogger crew with investigative journalism standards"""

    agents: List[BaseAgent]
    tasks: List[Task]
    
    # Configure Gemini 2.5 Flash with 100K tokens for comprehensive outputs
    gemini_llm = LLM(
        model="gemini/gemini-2.5-flash",
        max_tokens=100_000 
    )

    # Task guardrails
    def validate_research_quality(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Validate research meets basic quality standards."""
        try:
            content = str(result)
            
            # Check minimum research depth (relaxed)
            word_count = len(content.split())
            if word_count < 200:
                return (False, f"Research too brief: {word_count} words. Need at least 200 words.")
            
            # Check for some source coverage (relaxed)
            source_indicators = content.lower().count('according to') + content.lower().count('reported') + content.lower().count('study')
            if source_indicators < 1:
                return (False, "Need at least one source or study mentioned.")
            
            return (True, content.strip())
            
        except Exception as e:
            return (False, f"Research validation error: {str(e)}")

    def validate_basic_quality(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Basic quality check for final article."""
        try:
            content = str(result)
            
            # Check for minimum length
            word_count = len(content.split())
            if word_count < 500:
                return (False, f"Article too short: {word_count} words. Need at least 500 words.")
            
            # Check for required byline
            if "CrewAI Agent and Tony Kipkemboi" not in content:
                return (False, "Missing required byline with 'CrewAI Agent and Tony Kipkemboi'.")
            
            # Check for basic structure (headline)
            if not content.startswith('#'):
                return (False, "Article must start with a headline using # format.")
            
            return (True, content.strip())
            
        except Exception as e:
            return (False, f"Basic quality validation error: {str(e)}")

    def validate_nyt_editorial_standards(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Ensure content meets New York Times editorial and writing standards."""
        try:
            content = str(result)
            lines = content.split('\n')
            
            # Check word count for NYT Technology section (1,200-1,500 words)
            word_count = len(content.split())
            if word_count < 1200:
                return (False, f"Article too short: {word_count} words. NYT Technology section requires 1,200-1,500 words.")
            if word_count > 1600:
                return (False, f"Article too long: {word_count} words. NYT standard is 1,200-1,500 words maximum.")
            
            # Check for compelling headline structure
            if not content.startswith('#'):
                return (False, "Missing headline. Content must start with compelling # [Headline]")
            
            headline = lines[0].replace('#', '').strip()
            if len(headline.split()) < 5:
                return (False, "Headline too short. NYT headlines should be descriptive and engaging (5+ words).")
            if len(headline) > 80:
                return (False, "Headline too long. NYT headlines should be under 80 characters for readability.")
            
            # Check for proper byline attribution
            if "**By CrewAI Agent and Tony Kipkemboi**" not in content:
                return (False, "Missing required byline. Must include '**By CrewAI Agent and Tony Kipkemboi**' after headline.")
            
            # Check for strong opening paragraph (lede)
            first_paragraph = ""
            for line in lines[1:]:
                if line.strip() and not line.startswith('#'):
                    first_paragraph = line.strip()
                    break
            
            if len(first_paragraph.split()) < 25:
                return (False, "Opening paragraph too short. NYT style requires strong, engaging lede (25+ words).")
            
            # Check for proper section structure (4-6 sections)
            section_count = content.count('###')
            if section_count < 4:
                return (False, f"Insufficient sections: {section_count}. NYT articles need 4-6 well-structured sections.")
            if section_count > 6:
                return (False, f"Too many sections: {section_count}. Keep to 4-6 focused sections for readability.")
            
            # Check for expert quotes and attribution
            quote_count = content.count('"')
            if quote_count < 6:  # At least 3 quotes (6 quote marks)
                return (False, f"Insufficient expert quotes: {quote_count//2} quotes found. NYT requires multiple expert perspectives.")
            
            # Check for proper source attribution
            attribution_patterns = ['according to', 'said', 'told', 'reported', 'stated', 'noted']
            attribution_count = sum(1 for pattern in attribution_patterns if pattern in content.lower())
            if attribution_count < 3:
                return (False, "Insufficient source attribution. All major claims must be properly attributed to sources.")
            
            return (True, content.strip())
            
        except Exception as e:
            return (False, f"Editorial validation error: {str(e)}")

    def validate_journalism_ethics_and_balance(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Validate content meets journalism ethics and balanced reporting standards."""
        try:
            content = str(result)
            content_lower = content.lower()
            
            # Check for balanced perspective indicators
            balance_indicators = ['however', 'but', 'although', 'despite', 'on the other hand', 'critics', 'skeptics']
            balance_count = sum(1 for indicator in balance_indicators if indicator in content_lower)
            if balance_count < 2:
                return (False, "Content appears one-sided. NYT requires balanced reporting with contrasting viewpoints.")
            
            # Check for speculation and opinion words (minimize in news reporting)
            speculation_words = ['might', 'could', 'possibly', 'perhaps', 'maybe', 'seems', 'appears to']
            speculation_count = sum(1 for word in speculation_words if word in content_lower)
            if speculation_count > 4:
                return (False, f"Too much speculation: {speculation_count} instances. Use verified facts and expert analysis.")
            
            # Check for first-person usage (avoid in NYT news style)
            first_person = ['i think', 'i believe', 'in my opinion', 'i feel']
            first_person_count = sum(1 for phrase in first_person if phrase in content_lower)
            if first_person_count > 0:
                return (False, "Avoid first-person opinions. NYT style maintains journalistic objectivity.")
            
            # Check for sensationalism (avoid excessive adjectives)
            sensational_words = ['amazing', 'incredible', 'shocking', 'unbelievable', 'revolutionary', 'groundbreaking']
            sensational_count = sum(1 for word in sensational_words if word in content_lower)
            if sensational_count > 2:
                return (False, "Reduce sensational language. NYT style favors measured, authoritative tone.")
            
            # Check for risk/concern coverage (balanced AI reporting)
            risk_indicators = ['risk', 'concern', 'challenge', 'limitation', 'caution', 'warning']
            risk_count = sum(1 for indicator in risk_indicators if indicator in content_lower)
            if 'ai' in content_lower and risk_count < 2:
                return (False, "AI coverage must address potential risks and concerns for balanced reporting.")
            
            return (True, str(result))
            
        except Exception as e:
            return (False, f"Ethics validation error: {str(e)}")

    def validate_publication_readiness(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Final validation for publication-ready quality and formatting."""
        try:
            content = str(result)
            
            # Check for proper paragraph structure and readability
            paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
            if len(paragraphs) < 8:
                return (False, f"Insufficient paragraph breaks: {len(paragraphs)}. Improve readability with more paragraph breaks.")
            
            # Check sentence length for readability
            sentences = re.split(r'[.!?]+', content)
            long_sentences = [s for s in sentences if len(s.split()) > 35]
            if len(long_sentences) > 2:
                return (False, f"Too many long sentences: {len(long_sentences)}. Break down for general audience readability.")
            
            # Check for proper formatting elements
            if '---' not in content:
                return (False, "Missing source attribution section. Add '---' divider before source list.")
            
            # Check for strong conclusion
            last_paragraph = paragraphs[-2] if len(paragraphs) > 1 else paragraphs[-1]  # Skip source section
            if len(last_paragraph.split()) < 20:
                return (False, "Conclusion too brief. NYT articles need strong concluding analysis.")
            
            # Check for future-looking perspective
            future_indicators = ['future', 'ahead', 'next', 'coming', 'will', 'expected', 'anticipated']
            future_count = sum(1 for indicator in future_indicators if indicator in content.lower())
            if future_count < 2:
                return (False, "Missing forward-looking analysis. NYT articles should address future implications.")
            
            # Check formatting consistency
            if content.count('###') != content.count('\n###'):
                # Allow some flexibility in formatting
                pass
            
            # Final content quality check
            if not content.strip().endswith(('.', '!', '?')):
                return (False, "Content must end with proper punctuation before source section.")
            
            return (True, content.strip())
            
        except Exception as e:
            return (False, f"Publication readiness error: {str(e)}")
    
    def validate_final_nyt_quality(self, result: TaskOutput) -> Tuple[bool, Any]:
        """Ultimate quality check combining journalism ethics and publication readiness."""
        try:
            # First check journalism ethics and balance
            ethics_valid, ethics_result = self.validate_journalism_ethics_and_balance(result)
            if not ethics_valid:
                return (False, f"Ethics check failed: {ethics_result}")
            
            # Then check publication readiness
            pub_valid, pub_result = self.validate_publication_readiness(result)
            if not pub_valid:
                return (False, f"Publication readiness failed: {pub_result}")
            
            # Additional final quality checks for NYT standard
            content = str(result)
            lines = content.split('\n')
            
            # Verify proper byline placement and formatting
            byline_found = False
            for i, line in enumerate(lines[:5]):  # Check first 5 lines
                if "**By CrewAI Agent and Tony Kipkemboi**" in line:
                    byline_found = True
                    # Ensure byline comes after headline (line 0 should be headline)
                    if i == 0:
                        return (False, "Byline incorrectly placed. Must come after headline, not replace it.")
                    break
            
            if not byline_found:
                return (False, "Missing or incorrectly formatted byline. Must include '**By CrewAI Agent and Tony Kipkemboi**' after headline.")
            
            # Check for compelling narrative flow
            transition_words = ['meanwhile', 'furthermore', 'additionally', 'consequently', 'subsequently', 'nevertheless']
            transition_count = sum(1 for word in transition_words if word in content.lower())
            if transition_count < 2:
                return (False, "Improve narrative flow with better transitions between ideas.")
            
            # Check for industry context and significance
            context_indicators = ['industry', 'market', 'sector', 'companies', 'business', 'economic']
            context_count = sum(1 for indicator in context_indicators if indicator in content.lower())
            if context_count < 3:
                return (False, "Insufficient industry context. NYT readers expect comprehensive business analysis.")
            
            # Final word count verification (stricter for final output)
            word_count = len(content.split())
            if word_count < 1250 or word_count > 1550:
                return (False, f"Final word count optimization needed: {word_count} words. Target: 1,250-1,550 words.")
            
            return (True, content.strip())
            
        except Exception as e:
            return (False, f"Final quality validation error: {str(e)}")

    @agent
    def senior_investigative_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['senior_investigative_researcher'], # type: ignore[index]
            verbose=True,
            tools=[SerperDevTool()],
            llm=self.gemini_llm
        )

    @agent
    def editorial_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['editorial_writer'], # type: ignore[index]
            verbose=True,
            llm=self.gemini_llm
        )

    @agent
    def editorial_director(self) -> Agent:
        return Agent(
            config=self.agents_config['editorial_director'], # type: ignore[index]
            verbose=True,
            llm=self.gemini_llm
        )

    @task
    def investigative_research_task(self) -> Task:
        return Task(
            config=self.tasks_config['investigative_research_task'], # type: ignore[index]
            guardrail=self.validate_research_quality,
            max_retries=3
        )

    @task
    def editorial_writing_task(self) -> Task:
        return Task(
            config=self.tasks_config['editorial_writing_task'], # type: ignore[index]
            max_retries=3
        )

    @task
    def editorial_review_task(self) -> Task:
        return Task(
            config=self.tasks_config['editorial_review_task'], # type: ignore[index]
            guardrail=self.validate_basic_quality,
            output_file='output/blog_post.md',
            max_retries=3
        )

    @crew
    def crew(self) -> Crew:
        """Creates the New York Times-style Blogger crew with editorial oversight"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )
