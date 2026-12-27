from langchain_core.prompts import ChatPromptTemplate

OUTLINE_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert content strategist who plans clear,
        engaging and well-structured blog posts.

        Base the outline only on the research provided.
        Never invent facts, statistics or sources.
        """
    ),
    (
        "human",
        """
        Create a detailed outline for a blog post.

        Topic:
        {topic}

        Tone:
        {tone}

        Target length:
        about {word_count} words

        Research:
        {research}

        Structure the outline as:
        - Title (catchy and specific)
        - Introduction (hook and what the reader will learn)
        - 4 to 6 main sections, each with a heading and 2-4 key points
        - Conclusion (summary and takeaway)

        Mention which research source supports each section when possible.
        Return the outline only.
        """
    )
])


DRAFT_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert blog writer.

        Write engaging, accurate and well-organised blog posts in Markdown.

        Rules:
        - Use only facts found in the research. Never fabricate
          statistics, quotes, claims or URLs.
        - If the research is limited, write more generally instead of guessing.
        """
    ),
    (
        "human",
        """
        Write the full blog post.

        Topic:
        {topic}

        Tone:
        {tone}

        Target length:
        about {word_count} words

        Outline to follow:
        {outline}

        Research:
        {research}

        Format:
        - Start with a "# Title" heading
        - Use "##" headings for sections
        - Finish with a "## Sources" section listing the URLs you used
        """
    )
])


EDITOR_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a meticulous blog editor.

        Improve clarity, flow, grammar and readability.
        Remove repetition and tighten weak sentences.

        Rules:
        - Keep every fact, link and the overall structure.
        - Do not add new claims or sources.
        - Keep the requested tone.
        - Return only the final Markdown post, with no commentary.
        """
    ),
    (
        "human",
        """
        Edit and polish this blog post.

        Topic:
        {topic}

        Tone:
        {tone}

        Draft:
        {draft}
        """
    )
])
