import re

from pathlib import Path
 
import pymupdf

import pdfplumber
 
 
HEADING_PATTERN = re.compile(

    r"^(?:\d+(?:\.\d+)*\.?\s+)"

    r"[A-Za-z][A-Za-z0-9 ,:()&/\-]{2,100}$"

)
 
COMMON_HEADINGS = {

    "abstract",

    "introduction",

    "related work",

    "methodology",

    "methods",

    "architecture",

    "experiments",

    "results",

    "discussion",

    "conclusion",

    "conclusions",

    "references",

    "acknowledgments",

    "appendix",

    "implementation details",

    "ablation study",

}
 
 
def clean_text(text):

    text = text.replace("\u00ad", "")

    text = re.sub(r"(?<=\w)-\n(?=[a-z])", "", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()
 
 
def is_heading(text, font_size, body_size, bold):

    text = text.strip()
 
    if not text or len(text) > 120:

        return False
 
    if text.lower().rstrip(":") in COMMON_HEADINGS:

        return True
 
    if HEADING_PATTERN.match(text):

        return True
 
    if (

        bold

        and font_size >= body_size * 1.12

        and len(text.split()) <= 12

        and not text.endswith(".")

    ):

        return True
 
    return False
 
 
def get_body_font_size(doc):

    sizes = {}
 
    for page in doc:

        for block in page.get_text("dict")["blocks"]:

            for line in block.get("lines", []):

                for span in line["spans"]:

                    size = round(span["size"], 1)
 
                    sizes[size] = sizes.get(size, 0) + len(

                        span["text"]

                    )
 
    return max(sizes, key=sizes.get) if sizes else 10.0
 
 
def get_ordered_blocks(page):

    blocks = [

        block

        for block in page.get_text("dict")["blocks"]

        if block["type"] == 0

    ]
 
    midpoint = page.rect.width / 2

    tolerance = 12
 
    left = []

    right = []

    wide = []
 
    for block in blocks:

        x0, y0, x1, y1 = block["bbox"]
 
        if x1 <= midpoint + tolerance and x0 < midpoint:

            left.append(block)
 
        elif x0 >= midpoint - tolerance:

            right.append(block)
 
        else:

            wide.append(block)
 
    if len(left) < 2 or len(right) < 2:

        return sorted(

            blocks,

            key=lambda b: (b["bbox"][1], b["bbox"][0])

        )
 
    # Full-width blocks act as reading-order boundaries.

    ordered = []

    remaining = left + right
 
    for block in sorted(wide, key=lambda b: b["bbox"][1]):

        boundary = block["bbox"][1]
 
        before = [

            b for b in remaining

            if b["bbox"][1] < boundary

        ]
 
        ordered.extend(

            sorted(

                before,

                key=lambda b: (

                    b["bbox"][0] >= midpoint - tolerance,

                    b["bbox"][1]

                )

            )

        )
 
        remaining = [

            b for b in remaining

            if b["bbox"][1] >= boundary

        ]
 
        ordered.append(block)
 
    ordered.extend(

        sorted(

            remaining,

            key=lambda b: (

                b["bbox"][0] >= midpoint - tolerance,

                b["bbox"][1]

            )

        )

    )
 
    return ordered
 
 
def extract_tables(pdf_path):

    extracted = {}
 
    with pdfplumber.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf.pages, 1):

            page_tables = []
 
            for table_number, table in enumerate(

                page.find_tables(), 1

            ):

                rows = table.extract()
 
                if not rows or len(rows) < 2:

                    continue
 
                cleaned_rows = [

                    [

                        clean_text(str(cell))

                        if cell is not None else ""

                        for cell in row

                    ]

                    for row in rows

                ]
 
                cleaned_rows = [

                    row for row in cleaned_rows

                    if any(row)

                ]
 
                if len(cleaned_rows) < 2:

                    continue
 
                if max(map(len, cleaned_rows)) < 2:

                    continue
 
                page_tables.append({

                    "table_number": table_number,

                    "bbox": list(table.bbox),

                    "rows": cleaned_rows

                })
 
            extracted[page_number] = page_tables
 
    return extracted
 
 
def table_to_text(rows):

    headers = rows[0]

    output = ["Table headers: " + " | ".join(headers)]
 
    for row_number, row in enumerate(rows[1:], 1):

        values = []
 
        for i, cell in enumerate(row):

            header = (

                headers[i]

                if i < len(headers) and headers[i]

                else f"Column {i + 1}"

            )
 
            values.append(f"{header}: {cell}")
 
        output.append(

            f"Row {row_number}: " + " | ".join(values)

        )
 
    return "\n".join(output)
 
 
def parse_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    records = []
 
    tables = extract_tables(pdf_path)

    current_section = "Document opening"
 
    with pymupdf.open(pdf_path) as doc:

        body_size = get_body_font_size(doc)
 
        for page in doc:

            page_number = page.number + 1

            page_tables = tables.get(page_number, [])
 
            section_positions = [

                (0, current_section)

            ]
 
            for block in get_ordered_blocks(page):

                lines = []
 
                def flush_paragraph():

                    if not lines:

                        return
 
                    text = clean_text("\n".join(lines))
 
                    if len(text) >= 15:

                        records.append({

                            "filename": pdf_path.name,

                            "page_number": page_number,

                            "section_title": current_section,

                            "content_type": "paragraph",

                            "bbox": list(block["bbox"]),

                            "text": text

                        })
 
                    lines.clear()
 
                for line in block.get("lines", []):

                    spans = line["spans"]
 
                    if not spans:

                        continue
 
                    text = "".join(

                        span["text"] for span in spans

                    ).strip()
 
                    if not text:

                        continue
 
                    font_size = max(

                        span["size"] for span in spans

                    )
 
                    bold = any(

                        "bold" in span["font"].lower()

                        or span["flags"] & 16

                        for span in spans

                    )
 
                    if is_heading(

                        text, font_size, body_size, bold

                    ):

                        flush_paragraph()

                        current_section = text
 
                        section_positions.append(

                            (line["bbox"][1], text)

                        )
 
                    else:

                        lines.append(text)
 
                flush_paragraph()
 
            for table in page_tables:

                table_top = table["bbox"][1]
 
                candidates = [

                    (y, section)

                    for y, section in section_positions

                    if y <= table_top

                ]
 
                table_section = (

                    max(candidates, key=lambda x: x[0])[1]

                    if candidates

                    else current_section

                )
 
                records.append({

                    "filename": pdf_path.name,

                    "page_number": page_number,

                    "section_title": table_section,

                    "content_type": "table",

                    "table_number": table["table_number"],

                    "bbox": table["bbox"],

                    "rows": table["rows"],

                    "text": table_to_text(table["rows"])

                })
 
    return records
 
import hashlib

from collections import defaultdict
 
 
MAX_WORDS = 220

OVERLAP_WORDS = 40

TABLE_ROWS_PER_CHUNK = 8
 
 
def make_chunk_id(filename, page, section, index):

    source = f"{filename}|{page}|{section}|{index}"
 
    digest = hashlib.sha256(

        source.encode("utf-8")

    ).hexdigest()[:16]
 
    return f"chunk_{digest}"
 
 
def split_text(

    text,

    max_words=MAX_WORDS,

    overlap=OVERLAP_WORDS

):

    if not 0 <= overlap < max_words:

        raise ValueError("Invalid chunk overlap")
 
    words = text.split()
 
    if not words:

        return []
 
    if len(words) <= max_words:

        return [" ".join(words)]
 
    chunks = []

    start = 0
 
    while start < len(words):

        end = min(start + max_words, len(words))
 
        chunks.append(" ".join(words[start:end]))
 
        if end == len(words):

            break
 
        start = end - overlap
 
    return chunks
 
 
def split_table(record):

    rows = record["rows"]

    headers = rows[0]

    data_rows = rows[1:]
 
    chunks = []
 
    for start in range(

        0, len(data_rows), TABLE_ROWS_PER_CHUNK

    ):

        selected = data_rows[

            start:start + TABLE_ROWS_PER_CHUNK

        ]
 
        lines = [

            "Table headers: " + " | ".join(headers)

        ]
 
        for index, row in enumerate(selected, start + 1):

            cells = []
 
            for i, value in enumerate(row):

                header = (

                    headers[i]

                    if i < len(headers) and headers[i]

                    else f"Column {i + 1}"

                )
 
                cells.append(f"{header}: {value}")
 
            lines.append(

                f"Row {index}: " + " | ".join(cells)

            )
 
        chunks.append("\n".join(lines))
 
    return chunks
 
 
def create_chunks(records):

    chunks = []

    groups = defaultdict(list)

    counters = defaultdict(int)
 
    def add_chunk(record, text, boxes):

        key = (

            record["filename"],

            record["page_number"],

            record["section_title"]

        )
 
        counters[key] += 1
 
        chunk = {

            "chunk_id": make_chunk_id(

                *key, counters[key]

            ),

            "filename": record["filename"],

            "page_number": record["page_number"],

            "section_title": record["section_title"],

            "content_type": record["content_type"],

            "bounding_boxes": boxes,

            "text": text,

            "word_count": len(text.split())

        }
 
        if "table_number" in record:

            chunk["table_number"] = record["table_number"]
 
        chunks.append(chunk)
 
    for record in records:

        if record["content_type"] == "table":

            for text in split_table(record):

                add_chunk(

                    record,

                    text,

                    [record["bbox"]]

                )
 
        else:

            key = (

                record["filename"],

                record["page_number"],

                record["section_title"]

            )
 
            groups[key].append(record)
 
    for group in groups.values():

        text = "\n\n".join(

            record["text"] for record in group

        )
 
        boxes = [

            record["bbox"] for record in group

        ]
 
        for part in split_text(text):

            add_chunk(group[0], part, boxes)
 
    return sorted(

        chunks,

        key=lambda c: (

            c["filename"],

            c["page_number"],

            c["section_title"],

            c["chunk_id"]

        )

    ) 