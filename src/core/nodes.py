from langchain_core.output_parsers import StrOutputParser
from tavily import TavilyClient

from src.config.models import get_llm
from src.config.prompts import OUTLINE_PROMPT, DRAFT_PROMPT, EDITOR_PROMPT
from src.config.settings import (
    TAVILY_API_KEY,
    OUTLINE_MODEL,
    DRAFT_MODEL,
    EDITOR_MODEL,
    MAX_SEARCH_RESULTS,
    MAX_SNIPPET_CHARS,
)
from src.core.state import BlogState

NO_RESEARCH_MESSAGE = (
    "No web results were found for this topic. "
    "Write only general, well-established information and do not cite sources."
)

tavily = TavilyClient(api_key=TAVILY_API_KEY)

outline_chain = OUTLINE_PROMPT | get_llm(OUTLINE_MODEL) | StrOutputParser()
draft_chain = DRAFT_PROMPT | get_llm(DRAFT_MODEL) | StrOutputParser()
editor_chain = EDITOR_PROMPT | get_llm(EDITOR_MODEL) | StrOutputParser()


# Node 1 : Research (Tavily web search)
def research_node(state: BlogState) -> dict:
    results = tavily.search(
        query=state["topic"],
        max_results=MAX_SEARCH_RESULTS
    )
    items = results.get("results", [])
    if not items:
        return {"research": NO_RESEARCH_MESSAGE}

    out = []
    for res in items:
        out.append(
            f"Title: {res.get('title', 'N/A')}\n"
            f"URL: {res.get('url', 'N/A')}\n"
            f"Content: {(res.get('content') or 'N/A')[:MAX_SNIPPET_CHARS]}"
        )
    return {"research": "\n\n--\n\n".join(out)}


# Node 2 : Outline
def outline_node(state: BlogState) -> dict:
    outline = outline_chain.invoke({
        "topic": state["topic"],
        "tone": state["tone"],
        "word_count": state["word_count"],
        "research": state["research"],
    })
    return {"outline": outline}


# Node 3 : Draft
def draft_node(state: BlogState) -> dict:
    draft = draft_chain.invoke({
        "topic": state["topic"],
        "tone": state["tone"],
        "word_count": state["word_count"],
        "outline": state["outline"],
        "research": state["research"],
    })
    return {"draft": draft}


# Node 4 : Editor
def editor_node(state: BlogState) -> dict:
    final_post = editor_chain.invoke({
        "topic": state["topic"],
        "tone": state["tone"],
        "draft": state["draft"],
    })
    return {"final_post": final_post}
