from pathlib import Path
import pymupdf
import pdfplumber
import json
 
from rich.console import Console
from rich.table import Table
 
console = Console()
 
PDF_DIR = Path("data/pdfs")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
 
 
def inspect_pdf(pdf_path):
    report = {
        "filename": pdf_path.name,
        "size_mb": round(
            pdf_path.stat().st_size / (1024 * 1024), 2
        ),
        "pages": 0,
        "words": 0,
        "characters": 0,
        "empty_pages": [],
        "table_count": 0,
        "table_pages": [],
        "possible_two_column_pages": [],
        "title": "",
        "errors": [],
        "status": "OK"
    }
 
    try:
        with pymupdf.open(pdf_path) as doc:
            report["pages"] = len(doc)
            report["title"] = (
                doc.metadata.get("title") or pdf_path.stem
            )
 
            for page in doc:
                page_number = page.number + 1
                text = page.get_text()
 
                report["words"] += len(text.split())
                report["characters"] += len(text)
 
                if not text.strip():
                    report["empty_pages"].append(page_number)
 
                # Heuristic detection of two-column layouts
                midpoint = page.rect.width / 2
                blocks = page.get_text("blocks")
 
                left_blocks = 0
                right_blocks = 0
 
                for block in blocks:
                    x0, y0, x1, y1, content, _, block_type = block
 
                    if block_type != 0:
                        continue
 
                    if len(content.strip()) < 40:
                        continue
 
                    if x1 <= midpoint:
                        left_blocks += 1
 
                    elif x0 >= midpoint:
                        right_blocks += 1
 
                if left_blocks >= 2 and right_blocks >= 2:
                    report["possible_two_column_pages"].append(
                        page_number
                    )
 
    except Exception as error:
        report["status"] = "FAILED"
        report["errors"].append(str(error))
        return report
 
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_number, page in enumerate(pdf.pages, 1):
                tables = page.find_tables()
 
                if tables:
                    report["table_count"] += len(tables)
                    report["table_pages"].append(page_number)
 
    except Exception as error:
        report["status"] = "WARNING"
        report["errors"].append(
            f"Table extraction: {error}"
        )
 
    if report["empty_pages"]:
        report["status"] = "WARNING"
 
    return report
 
 
def main():
    console.rule(
        "[bold cyan]CITEGUARD - PDF INSPECTION[/bold cyan]"
    )
 
    pdf_files = sorted(PDF_DIR.glob("*.pdf"))
 
    if not pdf_files:
        console.print(
            "[red]No PDFs found in data/pdfs[/red]"
        )
        return
 
    reports = []
 
    table = Table(title="Document Inspection Report")
 
    table.add_column("Document", style="cyan")
    table.add_column("Pages", justify="right")
    table.add_column("Words", justify="right")
    table.add_column("Tables", justify="right")
    table.add_column("2-Col*", justify="right")
    table.add_column("Empty", justify="right")
    table.add_column("Status")
 
    for pdf_path in pdf_files:
        console.print(f"Inspecting: {pdf_path.name}")
 
        report = inspect_pdf(pdf_path)
        reports.append(report)
 
        status_color = {
            "OK": "green",
            "WARNING": "yellow",
            "FAILED": "red"
        }[report["status"]]
 
        table.add_row(
            report["filename"],
            str(report["pages"]),
            f'{report["words"]:,}',
            str(report["table_count"]),
            str(len(report["possible_two_column_pages"])),
            str(len(report["empty_pages"])),
            f'[{status_color}]{report["status"]}'
            f'[/{status_color}]'
        )
 
    console.print(table)
 
    console.print(
        f"\nTotal documents: {len(reports)}"
    )
 
    console.print(
        f'Total pages: {sum(r["pages"] for r in reports)}'
    )
 
    console.print(
        f'Total words: {sum(r["words"] for r in reports):,}'
    )
 
    console.print(
        f'Total detected tables: '
        f'{sum(r["table_count"] for r in reports)}'
    )
 
    output_file = OUTPUT_DIR / "inspection_report.json"
 
    with output_file.open("w", encoding="utf-8") as file:
        json.dump(reports, file, indent=4, ensure_ascii=False)
 
    console.print(
        f"\n[green]Report saved to {output_file}[/green]"
    )
 
    console.print(
        "[dim]*Two-column and table detection are "
        "heuristic estimates.[/dim]"
    )
 
 
if __name__ == "__main__":
    main()


