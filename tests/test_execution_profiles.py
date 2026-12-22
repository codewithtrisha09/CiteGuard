
import pytest

from src.pipeline import CiteGuardPipeline
from src.lite_retriever import LiteRetriever


class MockLLM:

    def usage(self):
        return {
            "api_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0
        }


def test_lite_pipeline_initialization():
    pipeline = CiteGuardPipeline(
        profile="lite",
        llm=MockLLM()
    )

    assert isinstance(
        pipeline.retriever,
        LiteRetriever
    )


def test_lite_profile_mode():
    pipeline = CiteGuardPipeline(
        profile="lite",
        llm=MockLLM()
    )

    assert pipeline.mode == "sparse"


def test_lite_context_retrieval():
    pipeline = CiteGuardPipeline(
        profile="lite",
        llm=MockLLM()
    )

    chunks = pipeline.retrieve_context([
        "EfficientNet-B0 parameters"
    ])

    assert len(chunks) > 0


def test_empty_question():
    pipeline = CiteGuardPipeline(
        profile="lite",
        llm=MockLLM()
    )

    result = pipeline.answer("")

    assert result["status"] == "AMBIGUOUS"


def test_incompatible_mode():
    with pytest.raises(ValueError):
        CiteGuardPipeline(
            profile="lite",
            mode="dense",
            llm=MockLLM()
        )


def test_invalid_profile():
    with pytest.raises(ValueError):
        CiteGuardPipeline(
            profile="invalid",
            llm=MockLLM()
        )
