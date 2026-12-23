import pymupdf
import unicodedata


PDF_PATH = "data/pdfs/EfficientNet_2019.pdf"

TABLE_BBOX = [
    58.143513997395836,
    126.52525329589844,
    539.3741455078125,
    413.82749938964844
]


with pymupdf.open(PDF_PATH) as pdf:

    page = pdf[5]

    region = pymupdf.Rect(TABLE_BBOX)

    header_region = pymupdf.Rect(
        region.x0,
        region.y0,
        region.x1,
        region.y0 + 15
    )

    header_text = page.get_text(
        "text",
        clip=header_region
    )

    print("========== TABLE HEADERS ==========")

    print(
        unicodedata.normalize(
            "NFKC", header_text
        )
    )

    print("\n========== FULL PAGE CONTEXT ==========")

    print(
        unicodedata.normalize(
            "NFKC", page.get_text("text")
        )
    )

    page.draw_rect(
        region,
        color=(0, 0.7, 0),
        width=1
    )

    page.draw_rect(
        header_region,
        color=(0, 0, 1),
        width=1
    )

    image = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2)
    )

    image.save("table_context_audit.png")

    print("\nImage saved: table_context_audit.png")