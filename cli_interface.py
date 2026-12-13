"""
Sanitized Unified Command-Line Interface Specification.

Mirrors the argument parser and execution contract for the aidetect CLI,
supporting .tex/.txt/.md inputs, detector selection, target thresholds,
dry-run evaluation, diff rendering, and JSON telemetry.
"""

import argparse
from typing import List, Optional


def build_parser() -> argparse.ArgumentParser:
    """Builds the unified CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="aidetect — AI Detection & Scientific Text Rephrasing Pipeline",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument("--file", "-f", type=str, default=None, help="Path to input LaTeX/text file")
    parser.add_argument("--text", "-t", type=str, default=None, help="Direct input text string")
    parser.add_argument("--input", "-i", type=str, default=None, help="Input file path or direct text string")

    parser.add_argument(
        "--target-score",
        "--target",
        type=float,
        default=0.10,
        dest="target_score",
        help="Target AI detection score threshold (< 10%%)",
    )
    parser.add_argument("--max-iter", type=int, default=5, help="Maximum optimization iterations")

    parser.add_argument(
        "--detector",
        "-d",
        type=str,
        default="mock",
        choices=["mock", "sapling", "perplexity", "local"],
        help="Detector backend to evaluate text against",
    )
    parser.add_argument(
        "--provider",
        type=str,
        default=None,
        help="LLM provider for candidate rephrasing: gemini, openai, anthropic, ollama",
    )
    parser.add_argument("--mock", action="store_true", help="Shortcut to use MockDetector")

    parser.add_argument("--output", "-o", type=str, default=None, help="Path to save final rephrased output")
    parser.add_argument("--dry-run", action="store_true", help="Evaluate detector score without modifying text")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    parser.add_argument("--diff", action="store_true", help="Display text difference between original and result")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable detailed console output")

    return parser


def run_cli(argv: Optional[List[str]] = None) -> int:
    """Parses CLI arguments and validates input/detector configuration."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if not (args.file or args.text or args.input):
        parser.print_help()
        return 1
    return 0


def main() -> None:
    """Entry point for CLI execution."""
    raise SystemExit(run_cli())


if __name__ == "__main__":
    main()
