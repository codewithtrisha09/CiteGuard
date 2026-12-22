import json
 
from rich.console import Console
from src.embeddings import build_index
 
 
console = Console()
 
 
def main():
    console.rule(
        "[bold cyan]CITEGUARD - INDEX BUILDER"
    )
 
    manifest = build_index()
 
    console.rule(
        "[bold green]INDEX BUILD COMPLETE"
    )
 
    console.print_json(
        json.dumps(manifest)
    )
 
 
if __name__ == "__main__":
    main()
