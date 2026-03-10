from __future__ import annotations

import argparse
import json

from .analyzer import Analyzer, load_units_from_file, summarize
from .schemas import UnitPayload
from .settings import get_settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Business intelligence analyzer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze a single business unit payload")
    analyze_parser.add_argument("--payload", required=True, help="JSON business unit payload")

    batch_parser = subparsers.add_parser("batch", help="Analyze a batch of business units from CSV or JSON")
    batch_parser.add_argument("--input", required=True, help="Path to CSV or JSON file")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    analyzer = Analyzer(get_settings())
    if args.command == "analyze":
        payload = UnitPayload.model_validate(json.loads(args.payload))
        print(analyzer.analyze(payload).model_dump_json(indent=2))
        return

    units = load_units_from_file(args.input)
    analyzed = analyzer.analyze_many(units)
    print(
        json.dumps(
            {
                "summary": summarize(analyzed),
                "units": [unit.model_dump(mode="json") for unit in analyzed],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
