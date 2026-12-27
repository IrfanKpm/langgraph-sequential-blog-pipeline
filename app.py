import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="BlogPipeline AI",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Importing the pipeline loads API keys; show a friendly error if they are missing.
try:
    from src.config.settings import LENGTH_WORDS, TONES
    from src.core.graph import stream_blog_pipeline, STEPS, STEP_LABELS
except ValueError as e:
    st.error(f"Configuration error: {e}. Add your keys to the .env file.")
    st.stop()

st.markdown("""
<style>
    .block-container {
        max-width: 1150px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 750;
        margin-bottom: 0;
    }

    .subtitle {
        color: #888888;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

if "blog_result" not in st.session_state:
    st.session_state.blog_result = None

with st.sidebar:
    st.title("📝 BlogPipeline AI")
    st.caption("Sequential LangGraph Blog Generator")
    st.divider()
    st.markdown("### Pipeline")
    st.markdown("""
    1. 🔎 Research
    2. 🗂️ Outline
    3. ✍️ Draft
    4. 🧹 Editor
    """)
    st.divider()
    st.caption("Powered by LangGraph + Gemini + Tavily")

st.markdown('<p class="main-title">AI Blog Writer</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Research, outline, draft and polish a blog post in one run.</p>',
    unsafe_allow_html=True
)

with st.container(border=True):
    st.subheader("Create New Blog Post")
    with st.form("blog_form"):
        topic = st.text_area(
            "Blog Topic",
            placeholder="Example: How AI is changing software testing",
            height=100
        )
        col1, col2 = st.columns(2)
        tone = col1.selectbox("Tone", TONES)
        length = col2.selectbox(
            "Length",
            list(LENGTH_WORDS),
            index=1,
            format_func=lambda x: f"{x} (~{LENGTH_WORDS[x]} words)"
        )
        submitted = st.form_submit_button(
            "🚀 Generate Blog Post",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not topic.strip():
            st.warning("Please enter a blog topic.")
        else:
            state = {"topic": topic.strip(), "tone": tone, "length": length}
            try:
                with st.status("Generating blog post...", expanded=True) as status:
                    for node, update in stream_blog_pipeline(topic, tone, length):
                        state.update(update)
                        st.write(f"✅ {STEP_LABELS[node]} complete")
                    status.update(
                        label="Blog post generated", state="complete", expanded=False
                    )
                state["generated_at"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
                st.session_state.blog_result = state
            except Exception as e:
                st.error(f"Blog pipeline failed: {e}")

result = st.session_state.blog_result
if result:
    st.divider()
    st.markdown("## 📄 Blog Post")
    st.caption(
        f"Topic: {result['topic']} | Tone: {result['tone']} | "
        f"Length: {result['length']} | Generated: {result['generated_at']}"
    )

    tab_final, tab_outline, tab_draft, tab_research = st.tabs(
        ["Final Post", "Outline", "First Draft", "Research"]
    )
    with tab_final:
        with st.container(border=True):
            st.markdown(result["final_post"])
        st.download_button(
            label="📥 Download Blog Post (.md)",
            data=result["final_post"],
            file_name="blog_post.md",
            mime="text/markdown",
            use_container_width=True
        )
    with tab_outline:
        st.markdown(result["outline"])
    with tab_draft:
        st.markdown(result["draft"])
    with tab_research:
        st.markdown(result["research"])

    complete_note = f"""# Blog Pipeline Notes: {result['topic']}

## Final Post

{result['final_post']}

---

## Outline

{result['outline']}

---

## First Draft

{result['draft']}

---

## Research

{result['research']}
"""
    st.download_button(
        label="📚 Download Complete Notes",
        data=complete_note,
        file_name="complete_blog_notes.md",
        mime="text/markdown",
        use_container_width=True
    )
else:
    st.info("Enter a topic above to generate your first blog post.")
