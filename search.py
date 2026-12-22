 
import argparse
import time
 
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
 
from src.retriever import HybridRetriever
 
console = Console()
 
 
def display_results(results, elapsed):
 
    if not results:
        console.print("[yellow]No matching evidence found.")
        return
 
    for result in results:
 
        title = (
            f"Rank {result['rank']} | "
            f"{result['filename']} | "
            f"Page {result['page_number']}"
        )
 
        body = (
            f"Section: {result['section_title']}\n"
            f"Type: {result['content_type']}\n"
            f"Chunk ID: {result['chunk_id']}\n"
            f"Score: {result['score']}\n"
            f"Dense: {result['dense_score']}\n"
            f"BM25: {result['sparse_score']}\n"
            f"RRF: {result['fusion_score']}\n"
            f"Reranker: {result['reranker_score']}\n\n"
            f"{result['text']}"
        )
 
        console.print(
            Panel(
                Text(body),
                title=Text(title),
                border_style="cyan"
            )
        )
 
    console.print(
        f"\nRetrieved {len(results)} chunks "
        f"in {elapsed:.3f} seconds."
    )
 
 
def main():
 
    parser = argparse.ArgumentParser(
        description="CiteGuard retrieval debugger"
    )
 
    parser.add_argument("--query", type=str)
 
    parser.add_argument(
        "--mode",
        choices=[
            "dense",
            "sparse",
            "hybrid",
            "hybrid_rerank"
        ],
        default="hybrid_rerank"
    )
 
    parser.add_argument(
        "--top-k", type=int, default=5
    )
 
    args = parser.parse_args()
 
    console.rule("[bold cyan]CITEGUARD - RETRIEVAL")
 
    console.print("Loading retrieval models...")
 
    retriever = HybridRetriever(
        use_reranker=(args.mode == "hybrid_rerank")
    )
 
    def run_query(query):
 
        start = time.perf_counter()
 
        results = retriever.retrieve(
            query,
            top_k=args.top_k,
            mode=args.mode
        )
 
        elapsed = time.perf_counter() - start
 
        display_results(results, elapsed)
 
    if args.query:
        run_query(args.query)
        return
 
    console.print("[green]Retrieval engine ready.")
    console.print("Type exit to quit.")
 
    while True:
 
        query = console.input(
            "\n[bold cyan]CiteGuard Search > "
        ).strip()
 
        if query.lower() in {"exit", "quit"}:
            break
 
        if query:
            run_query(query)
 
 
if __name__ == "__main__":
    main()

