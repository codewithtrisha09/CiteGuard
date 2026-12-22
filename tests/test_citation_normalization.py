 
from src.schemas import GeneratedAnswer, Claim, Evidence
 
from src.citation_validator import (

    normalize_citation_ids,

    validate_citations

)
 
 
VALID_ID = "chunk_ac4f2d1699543feb"
 
CHUNKS = [{

    "chunk_id": VALID_ID,

    "filename": "MobileNetV2_2018.pdf",

    "page_number": 1,

    "section_title": "Abstract",

    "text": "Shortcut connections connect thin bottleneck layers."

}]
 
 
def make_answer(chunk_id, quote=None):
 
    return GeneratedAnswer(

        status="SUPPORTED",

        claims=[

            Claim(

                text="Shortcuts connect bottleneck layers.",

                evidence=[

                    Evidence(

                        chunk_id=chunk_id,

                        quote=quote or CHUNKS[0]["text"]

                    )

                ]

            )

        ]

    )
 
 
def test_missing_prefix_repaired():
 
    answer = make_answer("ac4f2d1699543feb")
 
    repairs = normalize_citation_ids(answer, CHUNKS)
 
    assert len(repairs) == 1
 
    assert answer.claims[0].evidence[0].chunk_id == VALID_ID
 
    assert validate_citations(answer, CHUNKS)["valid"]
 
 
def test_valid_id_unchanged():
 
    answer = make_answer(VALID_ID)
 
    repairs = normalize_citation_ids(answer, CHUNKS)
 
    assert repairs == []

    assert validate_citations(answer, CHUNKS)["valid"]
 
 
def test_fabricated_id_rejected():
 
    answer = make_answer("ffffffffffffffff")
 
    repairs = normalize_citation_ids(answer, CHUNKS)
 
    assert repairs == []

    assert not validate_citations(answer, CHUNKS)["valid"]
 
 
def test_invalid_quote_still_rejected():
 
    answer = make_answer(

        "ac4f2d1699543feb",

        "MobileNetV2 achieved 100% accuracy."

    )
 
    normalize_citation_ids(answer, CHUNKS)
 
    assert not validate_citations(answer, CHUNKS)["valid"]
 
 
def test_whitespace_normalization():
 
    answer = make_answer("  " + VALID_ID + "  ")
 
    repairs = normalize_citation_ids(answer, CHUNKS)
 
    assert len(repairs) == 1

    assert validate_citations(answer, CHUNKS)["valid"]
 
 
def test_incomplete_identifier_rejected():
 
    answer = make_answer("ac4f2d16")
 
    repairs = normalize_citation_ids(answer, CHUNKS)
 
    assert repairs == []

    assert not validate_citations(answer, CHUNKS)["valid"]

 
