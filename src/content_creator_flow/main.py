#!/usr/bin/env python
from pydantic import BaseModel
import warnings

from crewai.flow import Flow, listen, start, router, persist

from content_creator_flow.crews.blogger.src.blogger.crew import Blogger
from content_creator_flow.crews.linkedin_post_generator.src.linkedin_post_generator.crew import LinkedinPostGenerator
from content_creator_flow.crews.researcher.src.researcher.crew import Researcher

warnings.filterwarnings("ignore", category=DeprecationWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".*Using extra keyword arguments on.*Field.*is deprecated.*")


class ContentCreatorState(BaseModel):
    researcher_report: str = ""
    linkedin_post: str = ""
    blog_post: str = ""
    content_type: str = ""
    topic: str = ""

@persist()
class ContentCreatorFlow(Flow[ContentCreatorState]):

    @start()
    def get_user_inputs(self):
        """Get user inputs cleanly at the start of the flow"""
        print("\n" * 2)
        print("=" * 50)
        print("🚀 CONTENT CREATOR FLOW")
        print("=" * 50)
        print()
        
        # Topic input with clear spacing
        print("📝 STEP 1: Topic Selection")
        print("-" * 25)
        topic = input("Enter a topic for content creation: ").strip()
        
        # Content type selection with clear spacing  
        print("\n📋 STEP 2: Content Type Selection")
        print("-" * 32)
        print("   1. blog post")
        print("   2. linkedin post") 
        print("   3. research report")
        print()
        content_type = input("Enter your choice (1, 2, or 3): ").strip().lower()
        
        print("\n🔄 Starting AI workflow...")
        print("=" * 50)
        
        # Set the state with user inputs
        self.state.topic = topic
        self.state.content_type = content_type
        
        print(f"📋 Topic: {self.state.topic}")
        print(f"📝 Content Type: {self.state.content_type}")
        print("✅ Flow initialized successfully!")

    @router(get_user_inputs)
    def input_router(self):
        content_type = self.state.content_type
        
        if content_type in ["blog post", "1"]:
            return "blogger"
        elif content_type in ["linkedin post", "2"]:
            return "linkedin_post_generator"
        elif content_type in ["research report", "3"]:
            return "researcher"
        else:
            print(f"Invalid content type: '{content_type}'")
            return "invalid"  # Router must always return a string

    @listen("blogger")
    def generate_blog_post(self):
        print("Generating blog post")
        result = Blogger().crew().kickoff(
            inputs={"topic": self.state.topic})
        self.state.blog_post = result.raw

    @listen("linkedin_post_generator")
    def generate_linkedin_post(self):
        print("Generating linkedin post")
        result = LinkedinPostGenerator().crew().kickoff(
            inputs={"topic": self.state.topic})
        self.state.linkedin_post = result.raw

    @listen("researcher")
    def generate_research_report(self):
        print("Generating researcher report")
        result = Researcher().crew().kickoff(
            inputs={"topic": self.state.topic})
        self.state.researcher_report = result.raw

    @listen("invalid")
    def handle_invalid(self):
        print("Invalid content type provided. Please restart and choose: 'blog post', 'linkedin post', or 'research report'")
        return "error"


def kickoff():
    content_creator_flow = ContentCreatorFlow()
    content_creator_flow.kickoff()


def plot():
    content_creator_flow = ContentCreatorFlow()
    content_creator_flow.plot()


if __name__ == "__main__":
    kickoff()
