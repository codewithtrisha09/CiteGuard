 
import re

import unicodedata
 
 
def normalize_text(text):
 
    text = unicodedata.normalize("NFKC", text)
 
    return re.sub(r"\s+", " ", text).strip()
 
 
def validate_citations(answer, chunks):
 
    chunk_map = {

        chunk["chunk_id"]: chunk

        for chunk in chunks

    }
 
    errors = []
 
    for i, claim in enumerate(answer.claims):
 
        if not claim.text.strip():

            errors.append(

                f"Claim {i}: empty claim."

            )
 
        if not claim.evidence:

            errors.append(

                f"Claim {i}: missing evidence."

            )

            continue
 
        for evidence in claim.evidence:
 
            chunk = chunk_map.get(

                evidence.chunk_id

            )
 
            if chunk is None:
 
                errors.append(

                    f"Claim {i}: invalid chunk ID "

                    f"{evidence.chunk_id}"

                )
 
                continue
 
            quote = normalize_text(evidence.quote)
 
            source = normalize_text(chunk["text"])
 
            if len(quote) < 5:
 
                errors.append(

                    f"Claim {i}: missing or "

                    "insufficient quotation."

                )
 
            elif quote not in source:
 
                errors.append(

                    f"Claim {i}: quotation not found "

                    "in cited passage."

                )
 
    if answer.status in {

        "SUPPORTED", "PARTIAL", "CONFLICT"

    } and not answer.claims:
 
        errors.append(

            "Answer status requires factual claims."

        )
 
    if answer.status in {

        "ABSTAINED", "AMBIGUOUS"

    } and answer.claims:
 
        errors.append(

            "Abstained or ambiguous response "

            "must not contain factual claims."

        )
 
    if (

        answer.status == "AMBIGUOUS"

        and not answer.clarification.strip()

    ):

        errors.append(

            "Ambiguous response requires clarification."

        )
 
    if (

        answer.status == "PARTIAL"

        and not answer.missing_information

    ):

        errors.append(

            "Partial response must identify missing evidence."

        )
 
    if answer.status == "CONFLICT":
 
        distinct_sources = {

            chunk_map[e.chunk_id]["filename"]

            for claim in answer.claims

            for e in claim.evidence

            if e.chunk_id in chunk_map

        }
 
        if len(answer.claims) < 2:

            errors.append(

                "Conflict requires at least two claims."

            )
 
        if len(distinct_sources) < 2:

            errors.append(

                "Cross-document conflict requires "

                "at least two source files."

            )
 
    return {

        "valid": not errors,

        "errors": errors

    }
 
 
def resolve_citations(claim, chunks):
 
    chunk_map = {

        c["chunk_id"]: c for c in chunks

    }
 
    citations = []
 
    seen = set()
 
    for evidence in claim.evidence:
 
        chunk = chunk_map[evidence.chunk_id]
 
        key = (

            chunk["filename"],

            chunk["page_number"]

        )
 
        if key not in seen:
 
            citations.append(

                f"[{chunk['filename']}, "

                f"p. {chunk['page_number']}]"

            )
 
            seen.add(key)
 
    return " ".join(citations)


def normalize_citation_ids(answer, chunks):
 
    valid_ids = {
        c["chunk_id"] for c in chunks
    }
 
    repairs = []
 
    for claim in answer.claims:
        for evidence in claim.evidence:
 
            original = evidence.chunk_id
            candidate = original.strip()
 
            if candidate not in valid_ids:
                if re.fullmatch(r"[a-f0-9]{16}", candidate):
                    candidate = "chunk_" + candidate
 
            if candidate in valid_ids and candidate != original:
 
                evidence.chunk_id = candidate
 
                repairs.append({
                    "original": original,
                    "corrected": candidate
                })
 
    return repairs
 
