# Hybrid Enterprise AI Agent & Automation Architecture (PoC)

A modular Python AI agent architecture demonstrating structured LLM outputs (Pydantic), multi-step tool execution, and enterprise workflow integration.

## Current Milestone (v0.1 — Research & Triage Foundation)
- **LLM Reasoning & Structured Outputs:** Groq (`openai/gpt-oss-120b`) + Pydantic V2 JSON schema validation
- **Live Knowledge Retrieval:** Tavily Search API tool integration

## Upcoming Architecture Roadmap
- [ ] FastAPI REST microservice wrapper for external orchestration
- [ ] Hybrid RAG pipeline (Vector DB + metadata filtering) grounded in vendor contracts & SOPs
- [ ] Stateful LangGraph workflow with Human-in-the-Loop (HITL) approval checkpoints
- [ ] AWS Bedrock (`eu-central-1`) deployment with PII guardrails & UiPath Orchestrator integration