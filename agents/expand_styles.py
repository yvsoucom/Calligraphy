"""Command line entry point for CWSR ANDR style expansion."""
import argparse
from pathlib import Path
from agents.andr import ANDRAgent
from agents.llm_adapter import OpenAICompatibleLLM, LLMUnavailable
from notation.core.stroke_inventory import load_stroke_inventory

def main():
    parser = argparse.ArgumentParser(description="Generate five-style CWSR notation proposals.")
    parser.add_argument("--source", default="kaishu", help="Current source style (default: kaishu)")
    parser.add_argument("--output", default="andr_output")
    parser.add_argument("--llm", action="store_true", help="Use configured OpenAI-compatible LLM.")
    parser.add_argument("--base-url", default=None, help="OpenAI-compatible API base URL.")
    parser.add_argument("--model", default=None, help="LLM model name (or CWSR_LLM_MODEL).")
    parser.add_argument("--api-key-env", default="CWSR_LLM_API_KEY", help="Environment variable containing the API key.")
    parser.add_argument("--list-strokes", action="store_true", help="List the shared stroke inventory and per-style realization dimensions.")
    args = parser.parse_args()
    if args.list_strokes:
        inventory = load_stroke_inventory()
        print(f"Basic strokes: {len(inventory['basic_strokes'])}")
        print(f"Compound/variant strokes: {len(inventory['compound_strokes'])}")
        for style, profile in inventory["styles"].items():
            dims = ", ".join(inventory["style_variant_dimensions"][style])
            print(f"{style} ({profile['name_zh']}): {dims}")
        return
    if args.source.lower() != "kaishu":
        parser.error("This bootstrap currently expects the repository's existing Kaishu source.")
    llm = OpenAICompatibleLLM(
        base_url=args.base_url, model=args.model, api_key_env=args.api_key_env
    ) if args.llm else None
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
