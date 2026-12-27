from typing import Iterator

from langgraph.graph import StateGraph, START, END

from src.config.settings import LENGTH_WORDS
from src.core.state import BlogState
from src.core.nodes import research_node, outline_node, draft_node, editor_node

# Pipeline order and display labels (used by the CLI and Streamlit UI)
STEPS = [
    ("research", "Research"),
    ("outline", "Outline"),
    ("draft", "Draft"),
    ("editor", "Editor"),
]
STEP_LABELS = dict(STEPS)


def build_graph():
    """research -> outline -> draft -> editor, strictly in sequence."""
    graph = StateGraph(BlogState)

    graph.add_node("research", research_node)
    graph.add_node("outline", outline_node)
    graph.add_node("draft", draft_node)
    graph.add_node("editor", editor_node)

    graph.add_edge(START, "research")
    graph.add_edge("research", "outline")
    graph.add_edge("outline", "draft")
    graph.add_edge("draft", "editor")
    graph.add_edge("editor", END)

    return graph.compile()


blog_graph = build_graph()


def _initial_state(topic: str, tone: str, length: str) -> BlogState:
    topic = (topic or "").strip()
    if not topic:
        raise ValueError("Topic cannot be empty")
    if length not in LENGTH_WORDS:
        raise ValueError(f"Length must be one of: {', '.join(LENGTH_WORDS)}")
    return {
        "topic": topic,
        "tone": tone,
        "word_count": LENGTH_WORDS[length],
    }


def stream_blog_pipeline(
    topic: str, tone: str = "Professional", length: str = "Medium"
) -> Iterator[tuple[str, dict]]:
    """Yield (node_name, state_update) as each node finishes."""
    state = _initial_state(topic, tone, length)
    for chunk in blog_graph.stream(state, stream_mode="updates"):
        for node_name, update in chunk.items():
            yield node_name, update


def run_blog_pipeline(
    topic: str, tone: str = "Professional", length: str = "Medium"
) -> BlogState:
    """Run the whole pipeline and return the final state."""
    state = _initial_state(topic, tone, length)
    for _, update in stream_blog_pipeline(topic, tone, length):
        state.update(update)
    return state
