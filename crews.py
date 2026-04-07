import os
from typing import Dict, List

from crewai import Agent, Crew, LLM, Process, Task
from dotenv import load_dotenv

load_dotenv()


def build_llm() -> LLM:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is missing. Please set it in your .env file.")

    return LLM(
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        base_url=os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com"),
        api_key=api_key,
    )


def build_research_crew(llm: LLM) -> Crew:
    researcher = Agent(
        role="EdTech Researcher",
        goal="Produce concise, evidence-informed notes on generative AI in undergraduate learning.",
        backstory=(
            "You are a careful researcher who organizes findings into a structured format "
            "that can be passed directly to another analyst."
        ),
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=(
            "Topic: The impact of generative AI on undergraduate learning effectiveness.\n\n"
            "Produce structured research notes with these sections:\n"
            "1) Key benefits (at least 4 bullet points)\n"
            "2) Key risks/limitations (at least 4 bullet points)\n"
            "3) Practical classroom examples (at least 3 bullet points)\n"
            "4) Metrics universities can track (at least 4 bullet points)\n\n"
            "Use clear headings and concise bullets."
        ),
        expected_output=(
            "A structured report with the 4 requested sections and actionable points."
        ),
        agent=researcher,
    )

    return Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
        verbose=True,
    )


def build_analysis_crew(llm: LLM) -> Crew:
    analyst = Agent(
        role="Learning Strategy Analyst",
        goal="Turn research notes into implementable university recommendations.",
        backstory=(
            "You are an analyst focused on practical decision support for university teaching teams."
        ),
        llm=llm,
        verbose=True,
    )

    analysis_task = Task(
        description=(
            "You are given research notes from a previous stage:\n"
            "{previous_result}\n\n"
            "Create a decision-oriented analysis with:\n"
            "1) Executive summary (120-180 words)\n"
            "2) Priority recommendations (5 items) with rationale\n"
            "3) Implementation roadmap (Now / Next / Later)\n"
            "4) Risk mitigation checklist\n"
            "5) Conclusion\n"
        ),
        expected_output=(
            "A clear strategy memo that directly references and synthesizes the provided research notes."
        ),
        agent=analyst,
    )

    return Crew(
        agents=[analyst],
        tasks=[analysis_task],
        process=Process.sequential,
        verbose=True,
    )


def get_pipeline_stages() -> List[Dict[str, Crew]]:
    llm = build_llm()
    return [
        {"name": "research", "crew": build_research_crew(llm)},
        {"name": "analysis", "crew": build_analysis_crew(llm)},
    ]
