import argparse
import re
import sys
from pathlib import Path

from src.config.settings import LENGTH_WORDS, TONES
from src.core.graph import stream_blog_pipeline, STEP_LABELS


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:50] or "blog-post"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a blog post with a sequential LangGraph pipeline."
    )
    parser.add_argument("topic", nargs="?", help="Blog topic (asked interactively if omitted)")
    parser.add_argument("--tone", choices=TONES, default="Professional")
    parser.add_argument("--length", choices=list(LENGTH_WORDS), default="Medium")
    parser.add_argument(
        "--save",
        nargs="?",
        const="",
        metavar="FILE",
        help="Save the final post as Markdown (default name is built from the topic)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    topic = args.topic or input("Enter blog topic: ").strip()
    if not topic:
        sys.exit("Topic cannot be empty.")

    state = {}
    try:
        for node, update in stream_blog_pipeline(topic, args.tone, args.length):
            state.update(update)
            print("\n" + "=" * 50)
            print(f"STEP DONE - {STEP_LABELS[node].upper()}")
            print("=" * 50)
            if node != "editor":
                print(next(iter(update.values())))
    except Exception as e:
        sys.exit(f"\nPipeline failed: {e}")

    print("\n" + "=" * 50)
    print("FINAL BLOG POST")
    print("=" * 50)
    print(state["final_post"])

    if args.save is not None:
        path = Path(args.save or f"{slugify(topic)}.md")
        path.write_text(state["final_post"], encoding="utf-8")
        print(f"\nSaved to {path}")


if __name__ == "__main__":
    main()
