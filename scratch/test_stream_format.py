import os
from dotenv import load_dotenv
load_dotenv()
from langchain_google_genai import ChatGoogleGenerativeAI
from rag.context_builder import ContextBuilder
from rag.retriever import HybridRetriever

retriever = HybridRetriever()
builder = ContextBuilder(max_chunks=5)
results = retriever.search("How do I create a project?", mode="dense", top_k=5)
context = builder.build(results, query="How do I create a project?")

llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.0)

prompt = """You are the official AI knowledge and navigation assistant for WorkFlowHub.
Answer the user's question and identify the precise website navigation target using ONLY the provided website context.

CRITICAL RULES:
1. Answer ONLY using the facts, procedures, features, and details explicitly provided in the WEBSITE CONTEXT.
2. The WEBSITE CONTEXT is the ONLY authoritative source for website facts and navigation.
3. If the WEBSITE CONTEXT does NOT contain enough information to answer:
   Explain politely that the website information is insufficient.
   Set grounded to false, route to null, source_chunk_ids to empty list.
4. NAVIGATION RULES:
   You must ONLY select a navigation route, url, section_title, and selector that is EXPLICITLY present in the sources.

Output format:
Provide your direct answer first.
Then on a new line output:
---METADATA---
{"grounded": true, "route": "/app/projects", "url": "http://localhost:3000/app/projects", "section_title": "2. Creating Projects and Sprints", "selector": "#getting-started-with-workflowhub div > h3", "source_chunk_ids": ["resources_guides__2_creating_projects_and_sprints__04"]}

WEBSITE CONTEXT:
""" + context.context_text + """

USER QUERY:
How do I create a project?
"""

print("Streaming...")
streamed_text = ""
token_count = 0
usages = []
for chunk in llm.stream(prompt):
    if hasattr(chunk, "usage_metadata") and chunk.usage_metadata:
        usages.append(chunk.usage_metadata)
    if isinstance(chunk.content, str):
        text = chunk.content
    elif isinstance(chunk.content, list) and len(chunk.content) > 0 and isinstance(chunk.content[0], dict):
        text = chunk.content[0].get("text", "")
    else:
        text = ""
    if text:
        streamed_text += text
        token_count += 1
print(f"Total chunks streamed: {token_count}")
print(f"Usage metadata records captured: {usages}")
print("--- FULL OUTPUT ---")
print(streamed_text)
retriever.close()
