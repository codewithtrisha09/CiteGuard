
import re
import unicodedata

import pymupdf


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u00ad", "")
    return re.sub(r"\s+", " ", text).strip()


def find_evidence(page, quote):

    quote = normalize(quote)

    if not quote:
        return [], "NOT_FOUND"

    # Strategy 1: Native PDF text search.
    matches = page.search_for(
        quote,
        quads=True
    )

    if matches:
        return matches, "EXACT"

    # Strategy 2: Match normalized consecutive words.
    # Handles ligatures and whitespace differences.

    words = page.get_text("words")

    page_tokens = []
    word_positions = []

    for index, word in enumerate(words):

        tokens = normalize(word[4]).split()

        for token in tokens:
            page_tokens.append(token)
            word_positions.append(index)

    quote_tokens = quote.split()

    if not quote_tokens:
        return [], "NOT_FOUND"

    length = len(quote_tokens)

    rectangles = []

    for start in range(
        len(page_tokens) - length + 1
    ):

        if page_tokens[start:start + length] != quote_tokens:
            continue

        indices = sorted(set(
            word_positions[start:start + length]
        ))

        for index in indices:

            word = words[index]

            rectangles.append(
                pymupdf.Rect(word[:4])
            )

    if rectangles:
        return rectangles, "NORMALIZED"

    return [], "NOT_FOUND"


def render_highlighted_page(
    pdf_path,
    page_number,
    quote,
    zoom=1.5
):

    with pymupdf.open(pdf_path) as document:

        if not 1 <= page_number <= len(document):
            raise ValueError("Invalid PDF page number.")

        page = document[page_number - 1]

        matches, method = find_evidence(
            page,
            quote
        )

        if matches:

            annotation = page.add_highlight_annot(
                matches
            )

            annotation.set_colors(
                stroke=(1, 0.85, 0)
            )

            annotation.set_opacity(0.45)

            annotation.update()

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(zoom, zoom)
        )

        return {
            "image": pixmap.tobytes("png"),
            "highlight_found": bool(matches),
            "match_method": method,
            "regions": len(matches)
        }
