 
import argparse

import json
 
from dotenv import load_dotenv

from rich.console import Console

from rich.panel import Panel

from rich.text import Text
 
from src.pipeline import CiteGuardPipeline
 
 
load_dotenv()
 
console = Console()
 
 
STATUS_COLORS = {

    "SUPPORTED": "green",

    "PARTIAL": "yellow",

    "ABSTAINED": "yellow",

    "CONFLICT": "magenta",

    "AMBIGUOUS": "cyan",

    "ERROR": "red"

}
 
 
def display_answer(result, debug=False):
 
    status = result["status"]
 
    color = STATUS_COLORS.get(

        status, "white"

    )
 
    console.print(

        Panel(

            Text(result["answer"]),

            title=f"CiteGuard | {status}",

            border_style=color

        )

    )
 
    if result["citations"]:
 
        console.print("\n[bold]Source evidence[/bold]")
 
        seen = set()
 
        for citation in result["citations"]:
 
            key = (

                citation["chunk_id"],

                citation["quote"]

            )
 
            if key in seen:

                continue
 
            seen.add(key)
 
            console.print(

                Text(

                    f"\n{citation['filename']} | "

                    f"Page {citation['page_number']}\n"

                    f"Section: "

                    f"{citation['section_title']}\n"

                    f"Evidence: {citation['quote']}"

                )

            )
 
    console.print(

        f"\nLatency: "

        f"{result['latency_seconds']} seconds"

    )
 
    console.print(

        f"Retrieved chunks: "

        f"{len(result['retrieved_chunks'])}"

    )
 
    console.print(

        f"API calls: "

        f"{result['usage']['api_calls']}"

    )
 
    if debug:
 
        console.rule("Debug information")
 
        console.print_json(

            json.dumps(

                result,

                ensure_ascii=False

            )

        )
 
 
def main():
 
    parser = argparse.ArgumentParser(

        description=(

            "CiteGuard - Evidence-Grounded "

            "Scientific Research Assistant"

        )

    )
 
    parser.add_argument("--query", type=str)
 
    parser.add_argument(

        "--interactive",

        action="store_true"

    )
 
    parser.add_argument(

        "--debug",

        action="store_true"

    )
 
    parser.add_argument(

        "--json",

        action="store_true"

    )
 
    parser.add_argument(

        "--mode",

        choices=[

            "dense",

            "sparse",

            "hybrid",

            "hybrid_rerank"

        ],

        default=None

    )
 
    parser.add_argument(

 
        "--profile",

 
        choices=["lite", "standard", "full"],

 
        default="full",

 
        help="Resource-aware execution profile"

 
    )


 
    args = parser.parse_args()
 
    if args.json and args.query is None:

        parser.error("--json requires --query")
 
    if not args.json:

        console.rule(

            "[bold cyan]CITEGUARD v2.0[/bold cyan]"

        )
 
        console.print(

            "Evidence-Grounded Scientific "

            "Research Assistant"

        )
 
        console.print(f"Execution profile: {args.profile.upper()}")
 
    pipeline = CiteGuardPipeline(
        mode=args.mode,
        profile=args.profile
    )
 
    def run(question):
 
        result = pipeline.answer(question)
 
        if args.json:

            print(json.dumps(

                result,

                ensure_ascii=False

            ))
 
        else:

            display_answer(

                result,

                debug=args.debug

            )
 
    if args.query is not None:

        run(args.query)

        return
 
    console.print(

        "[green]System ready. Type exit to quit.[/green]"

    )
 
    while True:
 
        try:
 
            question = console.input(

                "\n[bold cyan]CiteGuard > "

            ).strip()
 
            if question.lower() in {"exit", "quit"}:

                break
 
            if question:

                run(question)
 
        except (KeyboardInterrupt, EOFError):

            break
 
    console.print("Goodbye!")
 
 
if __name__ == "__main__":

    main()

 
