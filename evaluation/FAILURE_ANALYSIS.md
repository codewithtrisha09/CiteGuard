# CiteGuard - Failure Analysis
 
## Evaluation Scope
 
The baseline benchmark contains 40 questions evaluated
using hybrid retrieval, reranking, query decomposition,
Gemini generation and evidence verification.
 
Baseline status accuracy: 82.5% (33/40).
 
## Observed Failures
 
| ID | Expected | Actual | Failure |
|---|---|---|---|
| Q003 | SUPPORTED | ABSTAINED | Quotation mismatch |
| Q006 | SUPPORTED | ABSTAINED | Quotation mismatch |
| Q010 | SUPPORTED | PARTIAL | Coverage mismatch |
| Q013 | SUPPORTED | ABSTAINED | Quotation mismatch |
| Q022 | SUPPORTED | PARTIAL | Incomplete comparison |
| Q023 | SUPPORTED | PARTIAL | Incomplete comparison |
| Q024 | SUPPORTED | ABSTAINED | Cross-document QA failure |
 
## Failure 1: Citation Identifier Formatting
 
The MobileNetV2 question initially failed because the
language model omitted the chunk_ identifier prefix.
 
Relevant passages had been retrieved, but the generated
identifiers did not match the stored identifiers.
 
Corrective action:
 
A deterministic normalization function restores the prefix
only when the resulting identifier exactly matches a
retrieved chunk.
 
Six regression tests were added.
 
Unknown identifiers and invalid quotations remain rejected.
 
The question subsequently returned SUPPORTED during
the baseline benchmark.
 
## Failure 2: Quotation Mismatch
 
Three baseline questions failed because generated quotations
were not found in their cited passages.
 
Possible contributing factors include paraphrasing,
mathematical notation and PDF extraction differences.
 
Corrective action:
 
One controlled regeneration attempt was added.
 
The regenerated response must pass the original citation
validation and semantic verification requirements.
 
## Targeted Retest
 
| ID | Baseline | Retest | Retry Used |
|---|---|---|---|
| Q003 | ABSTAINED | SUPPORTED | No |
| Q006 | ABSTAINED | SUPPORTED | No |
| Q010 | PARTIAL | ABSTAINED | Yes |
| Q013 | ABSTAINED | SUPPORTED | Yes |
| Q022 | PARTIAL | PARTIAL | No |
| Q023 | PARTIAL | ABSTAINED | Yes |
| Q024 | ABSTAINED | PARTIAL | No |
 
Three of seven questions recovered to SUPPORTED.
 
Only Q013 demonstrates a successful regeneration recovery.
Q003 and Q006 recovered without regeneration.
 
The experiment also revealed regressions and response
variability.
 
A complete post-change benchmark was not conducted.
 
## Failure 3: Cross-Document Retrieval
 
Source-level Recall@5 for cross-document questions:
 
- Sparse: 70%
- Dense: 80%
- Hybrid: 70%
- Hybrid with reranking: 60%
 
The results suggest that individually relevant passages
can dominate the retrieved context at the expense of
document diversity.
 
Query decomposition and round-robin context merging were
implemented to improve evidence coverage.
 
Cross-document status accuracy remained 40% in the baseline.
 
Q021 was marked SUPPORTED but cited DenseNet's discussion
of ResNet rather than both requested original papers.
 
This demonstrates why status accuracy alone is insufficient.
 
## Failure 4: PDF Extraction
 
Observed extraction artifacts:
 
- Unicode ligatures
- Incorrect reading order
- Broken sentences
- Incorrect heading classification
- Potentially ambiguous table headers
 
These can affect retrieval and quotation generation.
 
Structural tests do not establish semantic extraction quality.
 
## Failure 5: External API Error
 
The benchmark temporarily stopped at Q022 due to an
external server error.
 
Checkpoint-based recovery allowed evaluation to resume
from the failed question without repeating 21 completed
questions.
 
All 40 questions eventually completed.
 
## Citation Audit
 
All 58 emitted baseline quotations were located on their
cited original PDF pages after normalization.
 
Original-page quotation match rate: 100%.
 
This verifies quotation presence and source location,
not complete semantic entailment.
 
## Conflict Experiment
 
Two synthetic sources reported 85% and 91% accuracy
under identical experimental conditions.
 
The system correctly returned CONFLICT, preserved both
claims and passed citation and semantic verification.
 
This was an isolated generation and verification test.
 
## Safety and Reliability Trade-off
 
All eight expected abstentions were correctly identified.
 
However, four answerable questions also abstained.
 
Abstention recall: 100%.
Abstention precision: 66.67%.
 
The system favors avoiding unsupported answers, at the
cost of some answer coverage.
 
## Conclusion
 
CiteGuard demonstrates reliable citation location,
conservative evidence-grounded generation, explicit
abstention, ambiguity handling and controlled conflict
detection.
 
Remaining priorities include document-diverse retrieval,
gold-passage annotation, independent semantic answer
assessment, and lower-cost verification.
