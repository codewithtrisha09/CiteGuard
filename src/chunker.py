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
