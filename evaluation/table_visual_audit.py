
import json
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parent.parent

RESULTS = ROOT / "evaluation/v3_results"

OUTPUT = RESULTS / "table_visual_audit"

OUTPUT.mkdir(parents=True, exist_ok=True)


tables = json.loads(
    (RESULTS / "reconstructed_tables.json")
    .read_text(encoding="utf-8")
)


for table in tables:

    filename = table["filename"]
    page_number = table["page_number"]
    table_number = table["table_number"]

    pdf_path = ROOT / "data/pdfs" / filename

    with pymupdf.open(pdf_path) as pdf:

        page = pdf[page_number - 1]

        region = pymupdf.Rect(table["bbox"])

        # Original table region.
        page.draw_rect(
            region,
            color=(1, 0, 0),
            width=0.8
        )

        # Automatically detected column boundaries.
        for x in table["column_boundaries"][1:-1]:

            page.draw_line(
                (x, region.y0),
                (x, region.y1),
                color=(0, 0, 1),
                width=0.6
            )

        # Reconstructed cell bounding boxes.
        for row in table["cells"]:

            for cell in row:

                if cell["bbox"] is None:
                    continue

                page.draw_rect(
                    pymupdf.Rect(cell["bbox"]),
                    color=(0, 0.7, 0),
                    width=0.5
                )

        clip = pymupdf.Rect(
            region.x0 - 12,
            region.y0 - 12,
            region.x1 + 12,
            region.y1 + 12
        )

        clip = clip & page.rect

        image = page.get_pixmap(
            matrix=pymupdf.Matrix(3, 3),
            clip=clip
        )

        output_name = (
            f"{Path(filename).stem}"
            f"_p{page_number}"
            f"_t{table_number}.png"
        )

        image.save(
            OUTPUT / output_name
        )

    text_name = output_name.replace(
        ".png", ".txt"
    )

    lines = [
        " | ".join(table["headers"]),
        "-" * 80
    ]

    lines.extend(
        " | ".join(row)
        for row in table["rows"]
    )

    (OUTPUT / text_name).write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(
        f"Audit generated: {output_name}"
    )


print("\nTotal audited tables:", len(tables))

print("Output directory:", OUTPUT)
