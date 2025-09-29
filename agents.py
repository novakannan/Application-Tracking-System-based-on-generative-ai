from langchain_openai import ChatOpenAI  # Or use ChatGroq for xAI: from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import os
load_dotenv()
llm = ChatOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@tool
def extract_jd_keywords(jd_text: str) -> str:
    """Extract ATS keywords from job description."""
    return ', '.join(extract_keywords(jd_text))

@tool
def identify_gaps(resume_text: str, jd_keywords: str) -> str:
    """Identify missing keywords/skills in resume."""
    resume_keywords = extract_keywords(resume_text)
    missing = [kw for kw in jd_keywords.split(', ') if kw not in resume_keywords]
    return f"Missing: {', '.join(missing)}"

@tool
def rewrite_section(section_text: str, jd_keywords: str) -> str:
    """Rewrite resume section to include JD keywords naturally."""
    prompt = f"Rewrite this resume section to incorporate these keywords naturally for ATS: {jd_keywords}\nSection: {section_text}"
    response = llm.invoke(prompt)
    return response.content

tools = [extract_jd_keywords, identify_gaps, rewrite_section]

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an ATS optimizer agent. Tailor the resume to the JD by extracting keywords, finding gaps, and rewriting sections."),
    ("human", "Resume: {resume_text}\nJD: {jd_text}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def tailor_resume(resume_text, jd_text):
    result = agent_executor.invoke({"resume_text": resume_text, "jd_text": jd_text})
    # Simple post-processing: Assume output is rewritten full resume
    return result['output']