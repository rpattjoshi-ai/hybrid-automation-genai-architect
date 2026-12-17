import os
import json
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient
from pydantic import BaseModel, Field

# 1. Load API keys from .env file
load_dotenv()

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
tavily_client = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

# 2. Define strict output schemas using Pydantic (Crucial for Architect interviews!)
class SearchQueries(BaseModel):
    queries: list[str] = Field(description="3 focused web search queries")

class ResearchReport(BaseModel):
    executive_summary: str = Field(description="3-sentence executive summary")
    key_findings: list[str] = Field(description="Bullet points of key facts found")
    sources: list[str] = Field(description="List of source URLs used")

# 3. Step 1 of Workflow: Plan search queries
def generate_search_queries(topic: str) -> list[str]:
    print(f"🧠 Planning research queries for: '{topic}'...")
    response = groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a research planner. Return valid JSON matching the schema: {'queries': ['q1', 'q2', 'q3']}"},
            {"role": "user", "content": f"Generate 3 specific web search queries to research: {topic}"}
        ],
        response_format={"type": "json_object"}
    )
    parsed = SearchQueries.model_validate_json(response.choices[0].message.content)
    return parsed.queries

# 4. Step 2 of Workflow: Execute Tavily Web Search Tool
def execute_web_search(queries: list[str]) -> str:
    all_results = []
    for q in queries:
        print(f"🔍 Searching Tavily for: {q}")
        search_data = tavily_client.search(query=q, max_results=2)
        for item in search_data.get("results", []):
            all_results.append({
                "query": q,
                "title": item["title"],
                "url": item["url"],
                "snippet": item["content"]
            })
    return json.dumps(all_results, indent=2)

# 5. Step 3 of Workflow: Synthesize into structured Pydantic JSON
def write_research_report(topic: str, search_context: str) -> ResearchReport:
    print("✍️ Synthesizing structured executive report...")
    prompt = f"""
    Topic: {topic}
    Search Results:
    {search_context}

    Synthesize a factual research report strictly from the search results above.
    Return ONLY valid JSON with keys: "executive_summary" (string), "key_findings" (list of strings), and "sources" (list of URLs).
    """
    response = groq_client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are an Enterprise AI Solutions Architect. Always output valid JSON."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )
    return ResearchReport.model_validate_json(response.choices[0].message.content)

# 6. Run the End-to-End Agentic Workflow
if __name__ == "__main__":
    research_topic = "EU AI Act compliance requirements for enterprise automation"
    
    queries = generate_search_queries(research_topic)
    raw_findings = execute_web_search(queries)
    final_report = write_research_report(research_topic, raw_findings)
    
    print("\n✅ FINAL STRUCTURED REPORT:\n")
    print(final_report.model_dump_json(indent=2))