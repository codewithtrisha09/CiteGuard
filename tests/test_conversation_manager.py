
import pytest

from src.conversation_manager import ConversationManager


@pytest.fixture
def answer():

    return {
        "status": "SUPPORTED",
        "answer": "EfficientNet-B0 has 5.3M parameters.",
        "citations": [
            {
                "filename": "EfficientNet_2019.pdf",
                "page_number": 6
            }
        ]
    }


def test_empty_conversation():

    manager = ConversationManager()

    assert len(manager) == 0
    assert manager.latest_turn() is None


def test_add_turn(answer):

    manager = ConversationManager()

    assert manager.add_turn(
        "How many parameters?",
        answer
    )

    assert len(manager) == 1


def test_bounded_memory(answer):

    manager = ConversationManager(max_turns=2)

    for i in range(5):

        manager.add_turn(
            f"Question {i}",
            answer
        )

    assert len(manager) == 2

    assert manager.get_history()[0]["question"] == (
        "Question 3"
    )


def test_clear_memory(answer):

    manager = ConversationManager()

    manager.add_turn("Question", answer)
    manager.clear()

    assert len(manager) == 0


@pytest.mark.parametrize(
    "status",
    ["ERROR", "ABSTAINED", "AMBIGUOUS", "CONFLICT"]
)
def test_reject_unsuitable_status(status, answer):

    manager = ConversationManager()

    answer["status"] = status

    assert not manager.add_turn(
        "Question",
        answer
    )

    assert len(manager) == 0


def test_missing_citations(answer):

    manager = ConversationManager()

    answer["citations"] = []

    assert not manager.add_turn(
        "Question",
        answer
    )


def test_resolved_question(answer):

    manager = ConversationManager()

    manager.add_turn(
        "What about B7?",
        answer,
        resolved_question=(
            "How many parameters does EfficientNet-B7 have?"
        )
    )

    assert manager.latest_turn()["resolved_question"] == (
        "How many parameters does EfficientNet-B7 have?"
    )


def test_context_excludes_generated_answers(answer):

    manager = ConversationManager()

    manager.add_turn("Question", answer)

    context = manager.get_query_context()

    assert "answer" not in context[0]
    assert "citations" not in context[0]


def test_independent_conversations(answer):

    first = ConversationManager()
    second = ConversationManager()

    first.add_turn("Question", answer)

    assert len(first) == 1
    assert len(second) == 0


def test_invalid_memory_limit():

    with pytest.raises(ValueError):
        ConversationManager(max_turns=0)


def test_history_copy(answer):

    manager = ConversationManager()

    manager.add_turn("Question", answer)

    history = manager.get_history()

    history[0]["question"] = "Modified"

    assert manager.latest_turn()["question"] == "Question"
