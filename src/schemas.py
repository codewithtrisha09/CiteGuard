from typing import Literal
from pydantic import BaseModel, Field
class Evidence(BaseModel):
    chunk_id: str
    quote: str
class Claim(BaseModel):
    text: str
    evidence: list[Evidence]
class GeneratedAnswer(BaseModel):
    status: Literal[

        "SUPPORTED",

        "PARTIAL",

        "ABSTAINED",

        "CONFLICT",

        "AMBIGUOUS"

    ]
 
    claims: list[Claim] = Field(default_factory=list)

    missing_information: list[str] = Field(default_factory=list)

    clarification: str = ""
 
 
class QueryPlan(BaseModel):

    subqueries: list[str]
 
 
class ClaimVerdict(BaseModel):

    claim_index: int
 
    verdict: Literal[

        "SUPPORTED",

        "UNSUPPORTED",

        "UNCERTAIN"

    ]
 
    reason: str
 
 
class VerificationResult(BaseModel):

    verdicts: list[ClaimVerdict]
 
    question_coverage: Literal[

        "COMPLETE",

        "PARTIAL",

        "NONE"

    ]
 
    conflict_detected: bool
 
    explanation: str
