from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "evaluation/conflict_corpus"
OUTPUT.mkdir(parents=True, exist_ok=True)

documents = [
    (
        "Conflict_Study_A.pdf",
        "Controlled Evaluation Study A",
        "NeuroVision-X achieves a top-1 accuracy of 85% "
        "on the SyntheticVision-100 test dataset using "
        "224x224 input resolution and single-crop evaluation."
    ),
    (
        "Conflict_Study_B.pdf",
        "Controlled Evaluation Study B",
        "NeuroVision-X achieves a top-1 accuracy of 91% "
        "on the SyntheticVision-100 test dataset using "
        "224x224 input resolution and single-crop evaluation."
    ),
    (
        "Dataset_Study_A.pdf",
        "Dataset Comparison Study A",
        "VisionAlpha achieves a top-1 accuracy of 82% "
        "on the SyntheticDataset-A test dataset."
    ),
    (
        "Dataset_Study_B.pdf",
        "Dataset Comparison Study B",
        "VisionAlpha achieves a top-1 accuracy of 94% "
        "on the SyntheticDataset-B test dataset."
    ),
    (
        "Metric_Study_A.pdf",
        "Metric Evaluation Study A",
        "VisionBeta achieves a top-1 accuracy of 79% "
        "on the SyntheticVision-100 test dataset."
    ),
    (
        "Metric_Study_B.pdf",
        "Metric Evaluation Study B",
        "VisionBeta achieves a top-5 accuracy of 96% "
        "on the SyntheticVision-100 test dataset."
    ),
    (
        "Agreement_Study_A.pdf",
        "Independent Replication Study A",
        "VisionGamma contains 12 million trainable "
        "parameters."
    ),
    (
        "Agreement_Study_B.pdf",
        "Independent Replication Study B",
        "VisionGamma contains 12 million trainable "
        "parameters."
    )
]

for filename, title, evidence in documents:

    path = OUTPUT / filename

    with pymupdf.open() as pdf:

        page = pdf.new_page()

        page.insert_text(
            (50, 60),
            title,
            fontsize=18
        )

        page.insert_text(
            (50, 90),
            "SYNTHETIC TEST DOCUMENT - NOT REAL RESEARCH",
            fontsize=10
        )

        page.insert_text(
            (50, 130),
            "1. Experimental Results",
            fontsize=14
        )

        page.insert_textbox(
            pymupdf.Rect(50, 155, 545, 400),
            evidence,
            fontsize=12
        )

        pdf.save(path)

    with pymupdf.open(path) as pdf:

        assert len(pdf) == 1
        assert pdf[0].get_text().strip()

    print("Generated:", filename)

print("\nSynthetic PDFs:", len(documents))
print("Output directory:", OUTPUT)
print("Conflict corpus generation: PASS")
