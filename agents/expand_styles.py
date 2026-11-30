"""Command line entry point for CWSR ANDR style expansion."""
import argparse
from pathlib import Path
from agents.andr import ANDRAgent
from agents.llm_adapter import OpenAICompatibleLLM, LLMUnavailable

def main():
    parser = argparse.ArgumentParser(description="Generate five-style CWSR notation proposals.")
    parser.add_argument("--source", default="kaishu", help="Current source style (default: kaishu)")
    parser.add_argument("--output", default="andr_output")
    parser.add_argument("--llm", action="store_true", help="Use configured OpenAI-compatible LLM.")
    args = parser.parse_args()
    if args.source.lower() != "kaishu":
        parser.error("This bootstrap currently expects the repository's existing Kaishu source.")
    llm = OpenAICompatibleLLM() if args.llm else None
    try:
        report = ANDRAgent(Path(__file__).resolve().parents[1], llm=llm).build_proposals(
            output_dir=Path(__file__).resolve().parents[1] / args.output,
            use_llm=args.llm
        )
    except LLMUnavailable as exc:
        parser.error(str(exc))
    print("Generated proposals:")
    for item in report["proposals"]:
        print(f"  {item['style']}: {item['file']} [{item['status']}]")
    print("Note: generated style proposals are not validated character libraries.")

if __name__ == "__main__":
    main()
