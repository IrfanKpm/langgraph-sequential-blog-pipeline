from typing import TypedDict


class BlogState(TypedDict, total=False):
    # Inputs
    topic: str
    tone: str
    word_count: int

    # Produced by each node
    research: str
    outline: str
    draft: str
    final_post: str
