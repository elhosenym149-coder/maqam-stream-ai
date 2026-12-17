"""Command-line interface."""
import argparse
import json
from .brief import load_brief
from .generator import generate_arrangement


def main() -> int:
    parser = argparse.ArgumentParser(prog="maqam-stream", description="Generate an editable multi-track MIDI sketch.")
    sub = parser.add_subparsers(dest="command", required=True)
    generate = sub.add_parser("generate", help="Generate MIDI from a JSON musical brief")
    generate.add_argument("--input", required=True, help="Path to brief JSON")
    generate.add_argument("--output", required=True, help="Output MIDI path")
    args = parser.parse_args()
    if args.command == "generate":
        brief = load_brief(args.input)
        result = generate_arrangement(brief, args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    return 2
