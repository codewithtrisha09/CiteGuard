 
import time
import logging
import re
import unicodedata
 
from config import (

    CONTEXT_TOP_K,

    MAX_CONTEXT_CHUNKS

)
 
from src.retriever_factory import create_retriever

from src.llm_client import GeminiClient, LLMError

from src.query_analyzer import analyze_query

from src.generator import generate_answer, regenerate_answer

from src.citation_validator import (

    normalize_citation_ids,
    validate_citations,

    resolve_citations

)

from src.evidence_validator import verify_evidence
 
 
class CiteGuardPipeline:
 
    def __init__(
        self,
        retriever=None,
        llm=None,
        mode=None,
        profile="full",
        table_retriever=None
    ):

        self.profile = profile
        self.table_retriever = table_retriever

        if retriever is None:
            self.retriever, default_mode = create_retriever(
                profile
            )
        else:
            self.retriever = retriever

            default_mode = {
                "lite": "sparse",
                "standard": "hybrid",
                "full": "hybrid_rerank"
            }[profile]

        self.mode = mode or default_mode

        if profile == "lite" and self.mode != "sparse":
            raise ValueError(
                "Lite profile requires sparse retrieval."
            )

        self.llm = (
            llm if llm is not None
            else GeminiClient()
        )

    def retrieve_context(self, queries):
 
        rankings = [

            self.retriever.retrieve(

                query,

                top_k=CONTEXT_TOP_K,

                mode=self.mode

            )

            for query in queries

        ]
 
        # Round-robin merging preserves evidence

        # from different parts of complex questions.
 
        merged = []

        seen = set()
 
        for rank in range(CONTEXT_TOP_K):
 
            for ranking in rankings:
 
                if rank >= len(ranking):

                    continue
 
                chunk = ranking[rank]

                chunk_id = chunk["chunk_id"]
 
                if chunk_id not in seen:
 
                    merged.append(chunk)

                    seen.add(chunk_id)
 
                if len(merged) >= MAX_CONTEXT_CHUNKS:

                    return merged
 
        return merged
 
    def answer(self, question):
 
        start = time.perf_counter()
 
        question = question.strip()
 
        result = {

            "question": question,

            "status": "ABSTAINED",

            "answer": "",

            "claims": [],

            "citations": [],

            "retrieved_chunks": [],

            "subqueries": [],

            "validation_errors": [],
            "citation_repairs": [],

            "verification": None

        }
 
        usage_before = self.llm.usage()
 
        def finish(status, text):
 
            result["status"] = status

            result["answer"] = text
 
            result["latency_seconds"] = round(

                time.perf_counter() - start, 3

            )
 
            usage_after = self.llm.usage()
 
            result["usage"] = {

                key: usage_after[key] - usage_before[key]

                for key in usage_before

            }
 
            return result
 
        if not question:
 
            return finish(

                "AMBIGUOUS",

                "Please enter a question."

            )
 
        try:
 
            queries = analyze_query(

                question,

                self.llm

            )
 
            result["subqueries"] = queries
 
            chunks = self.retrieve_context(queries)
 
            # Experimental table hints only reorder existing source chunks.
            # They never become citations or authorize an answer directly.
            result["table_retrieval"] = {"status": "DISABLED", "matched_records": 0, "promoted_chunks": 0}
            if self.table_retriever is not None:
                try:
                    hints = self.table_retriever.retrieve(question)
                    records = hints.get("evidence", [])
                    def normalized(text):
                        return unicodedata.normalize("NFKC", str(text)).casefold()
                    def matches(chunk):
                        if chunk.get("content_type") != "table":
                            return False
                        for record in records:
                            source = record["source"]
                            if (chunk.get("filename") != source["filename"]
                                or chunk.get("page_number") != source["page_number"]):
                                continue
                            model = normalized(record["model"])
                            value = normalized(record["raw_value"])
                            for line in normalized(chunk.get("text", "")).splitlines():
                                if (re.search(r"(?<![\w-])" + re.escape(model) + r"(?![\w-])", line)
                                    and re.search(r"(?<![\w.])" + re.escape(value) + r"(?![\w.])", line)):
                                    return True
                        return False
                    promoted = [c for c in chunks if matches(c)]
                    ids = {c["chunk_id"] for c in promoted}
                    chunks = promoted + [c for c in chunks if c["chunk_id"] not in ids]
                    result["table_retrieval"] = {
                        "status": hints["status"],
                        "matched_records": len(records),
                        "promoted_chunks": len(promoted)
                    }
                except Exception:
                    logging.getLogger(__name__).exception("Table hints unavailable; using ordinary RAG")
                    result["table_retrieval"]["status"] = "UNAVAILABLE"

            result["retrieved_chunks"] = chunks
 
            if not chunks:
 
                return finish(

                    "ABSTAINED",

                    "No relevant evidence was retrieved."

                )
 
            generated = generate_answer(

                question,

                chunks,

                self.llm

            )
 
            result["citation_repairs"] = normalize_citation_ids(
                generated,
                chunks
            )
 
            validation = validate_citations(

                generated,

                chunks

            )
 
            if not validation["valid"]:
 
                result["initial_validation_errors"] = validation["errors"]

                result["regeneration_attempted"] = True
 
                generated = regenerate_answer(

                    question,

                    chunks,

                    generated,

                    validation["errors"],

                    self.llm

                )
 
                result["citation_repairs"].extend(

                    normalize_citation_ids(generated, chunks)

                )
 
                validation = validate_citations(

                    generated,

                    chunks

                )
 
            if not validation["valid"]:
 
                result["validation_errors"] = (

                    validation["errors"]

                )
 
                return finish(

                    "ABSTAINED",

                    "The proposed answer failed "

                    "citation validation."

                )
 
            if generated.status == "ABSTAINED":
 
                return finish(

                    "ABSTAINED",

                    "The provided documents do not "

                    "contain sufficient evidence "

                    "to answer this question."

                )
 
            if generated.status == "AMBIGUOUS":
 
                return finish(

                    "AMBIGUOUS",

                    generated.clarification

                )
 
            verification = verify_evidence(

                question,

                generated,

                chunks,

                self.llm

            )
 
            result["verification"] = (

                verification.model_dump()

            )
 
            verdicts = {

                v.claim_index: v.verdict

                for v in verification.verdicts

            }
 
            expected = set(

                range(len(generated.claims))

            )
 
            if (

                set(verdicts) != expected

                or len(verification.verdicts)

                != len(expected)

            ):
 
                return finish(

                    "ABSTAINED",

                    "Evidence verification was incomplete."

                )
 
            if any(

                verdict != "SUPPORTED"

                for verdict in verdicts.values()

            ):
 
                return finish(

                    "ABSTAINED",

                    "The proposed answer could not "

                    "be fully verified against "

                    "its cited evidence."

                )
 
            if (

                verification.conflict_detected

                and generated.status != "CONFLICT"

            ):
 
                return finish(

                    "ABSTAINED",

                    "Potentially conflicting evidence "

                    "was detected. A reliable resolution "

                    "could not be established."

                )
 
            if (

                generated.status == "CONFLICT"

                and not verification.conflict_detected

            ):
 
                return finish(

                    "ABSTAINED",

                    "The proposed contradiction could "

                    "not be verified."

                )
 
            if verification.question_coverage == "NONE":
 
                return finish(

                    "ABSTAINED",

                    "Retrieved evidence does not "

                    "adequately address the question."

                )
 
            status = generated.status
 
            if (

                status == "SUPPORTED"

                and verification.question_coverage

                == "PARTIAL"

            ):

                status = "PARTIAL"
 
            answer_lines = []
 
            if status == "CONFLICT":

                answer_lines.append(

                    "Conflicting statements were "

                    "found in the documents:"

                )
 
            for claim in generated.claims:
 
                citations = resolve_citations(

                    claim,

                    chunks

                )
 
                answer_lines.append(

                    f"{claim.text} {citations}"

                )
 
                result["claims"].append(

                    claim.model_dump()

                )
 
                for evidence in claim.evidence:
 
                    chunk = next(

                        c for c in chunks

                        if c["chunk_id"] == evidence.chunk_id

                    )
 
                    result["citations"].append({

                        "chunk_id": chunk["chunk_id"],

                        "filename": chunk["filename"],

                        "page_number": chunk["page_number"],

                        "section_title": chunk["section_title"],

                        "quote": evidence.quote

                    })
 
            if status == "PARTIAL":
 
                missing = (

                    generated.missing_information

                    or [

                        "Some requested information "

                        "could not be verified."

                    ]

                )
 
                answer_lines.append(

                    "Missing information: "

                    + "; ".join(missing)

                )
 
            return finish(

                status,

                "\n\n".join(answer_lines)

            )
 
        except LLMError as error:
 
            return finish(

                "ERROR",

                f"LLM service error: {error}"

            )
 
        except Exception as error:
 
            return finish(

                "ERROR",

                f"Pipeline error: "

                f"{type(error).__name__}: {error}"

            )

 
