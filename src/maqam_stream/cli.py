"""Command-line interface."""
import argparse
import json
from .brief import load_brief
from .generator import generate_arrangement
from .api import serve
from .knowledge_import import load_knowledge_directory
from .knowledge_index import KnowledgeIndex
from .arrangement import render_arrangement_file


def main() -> int:
    parser = argparse.ArgumentParser(prog="maqam-stream", description="MAQAM Stream AI musical intelligence engine")
    sub = parser.add_subparsers(dest="command", required=True)

    generate = sub.add_parser("generate", help="Generate MIDI from a JSON musical brief")
    generate.add_argument("--input", required=True, help="Path to brief JSON")
    generate.add_argument("--output", required=True, help="Output MIDI path")
    generate.add_argument("--knowledge-path", help="Optional extracted knowledge folder; only reviewed, traceable source records can override starter maqam seeds")

    render_plan = sub.add_parser("render-plan", help="Render a fully explicit, review-gated multi-role arrangement plan to MIDI")
    render_plan.add_argument("--input", required=True, help="Path to arrangement-plan JSON")
    render_plan.add_argument("--output", required=True, help="Output MIDI path")

    api = sub.add_parser("serve", help="Start the local HTTP API")
    api.add_argument("--host", default="127.0.0.1")
    api.add_argument("--port", type=int, default=8765)
    api.add_argument("--output-dir", default="output")

    inspect = sub.add_parser("inspect-knowledge", help="Inspect a knowledge folder without modifying its files")
    inspect.add_argument("--path", required=True)

    args = parser.parse_args()
    if args.command == "generate":
        brief = load_brief(args.input)
        knowledge_index = None
        if args.knowledge_path:
            report = load_knowledge_directory(args.knowledge_path)
            knowledge_index = KnowledgeIndex(report.records)
        result = generate_arrangement(brief, args.output, knowledge_index=knowledge_index)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.command == "render-plan":
        result = render_arrangement_file(args.input, args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.command == "serve":
        serve(args.host, args.port, args.output_dir)
        return 0
    if args.command == "inspect-knowledge":
        report = load_knowledge_directory(args.path)
        print(json.dumps({
            "records": len(report.records),
            "collections": sorted({record.collection for record in report.records}),
            "warnings": list(report.warnings),
        }, ensure_ascii=False, indent=2))
        return 0
    return 2
