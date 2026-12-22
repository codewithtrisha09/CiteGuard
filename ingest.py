import json

import time

from pathlib import Path

from collections import Counter
 
from rich.console import Console

from rich.table import Table
 
from src.pdf_parser import parse_pdf

from src.chunker import create_chunks
 
 
console = Console()
 
PDF_DIR = Path("data/pdfs")

OUTPUT_DIR = Path("data/processed")
 
 
def save_json(filename, data):

    path = OUTPUT_DIR / filename
 
    with path.open("w", encoding="utf-8") as file:

        json.dump(

            data,

            file,

            indent=2,

            ensure_ascii=False

        )
 
    return path
 
 
def main():

    start = time.perf_counter()
 
    console.rule(

        "[bold cyan]CITEGUARD - DOCUMENT INGESTION"

    )
 
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
 
    pdf_files = sorted(PDF_DIR.glob("*.pdf"))
 
    if not pdf_files:

        console.print("[red]No PDFs found.[/red]")

        return
 
    all_records = []

    errors = []
 
    report = Table(title="Ingestion Report")
 
    report.add_column("Document", style="cyan")

    report.add_column("Paragraphs", justify="right")

    report.add_column("Tables", justify="right")

    report.add_column("Sections", justify="right")

    report.add_column("Status")
 
    for pdf_path in pdf_files:

        console.print(f"Processing: {pdf_path.name}")
 
        try:

            records = parse_pdf(pdf_path)

            all_records.extend(records)
 
            counts = Counter(

                r["content_type"] for r in records

            )
 
            sections = {

                r["section_title"] for r in records

            }
 
            report.add_row(

                pdf_path.name,

                str(counts["paragraph"]),

                str(counts["table"]),

                str(len(sections)),

                "[green]OK[/green]"

            )
 
        except Exception as error:

            errors.append({

                "filename": pdf_path.name,

                "error": str(error)

            })
 
            report.add_row(

                pdf_path.name,

                "-",

                "-",

                "-",

                "[red]FAILED[/red]"

            )
 
            console.print(f"[red]{error}[/red]")
 
    console.print(report)
 
    if errors:

        save_json("ingestion_errors.json", errors)
 
        console.print(

            "[red]Ingestion incomplete. "

            "Fix failed documents before indexing.[/red]"

        )

        return
 
    if not all_records:

        console.print("[red]No content extracted.[/red]")

        return
 
    chunks = create_chunks(all_records)
 
    records_path = save_json(

        "parsed_documents.json", all_records

    )
 
    chunks_path = save_json(

        "chunks.json", chunks

    )
 
    counts = Counter(

        c["content_type"] for c in chunks

    )
 
    elapsed = time.perf_counter() - start
 
    summary = {

        "documents": len(pdf_files),

        "records": len(all_records),

        "total_chunks": len(chunks),

        "paragraph_chunks": counts["paragraph"],

        "table_chunks": counts["table"],

        "average_chunk_words": round(

            sum(c["word_count"] for c in chunks)

            / max(len(chunks), 1), 2

        ),

        "unique_chunk_ids": len({

            c["chunk_id"] for c in chunks

        }),

        "processing_seconds": round(elapsed, 2),

        "errors": errors

    }
 
    save_json("ingestion_summary.json", summary)
 
    console.rule("[bold green]INGESTION COMPLETE")
 
    for key, value in summary.items():

        console.print(f"{key}: {value}")
 
    console.print(f"\nRecords saved: {records_path}")

    console.print(f"Chunks saved: {chunks_path}")
 
    if chunks:

        console.rule("Sample Chunk")
 
        sample = next(

            (

                c for c in chunks

                if c["content_type"] == "table"

            ),

            chunks[0]

        )
 
        console.print_json(

            json.dumps(sample, ensure_ascii=False)

        )
 
 
if __name__ == "__main__":

    main()
 