
from collections import deque
from copy import deepcopy


class ConversationManager:

    def __init__(self, max_turns=5):

        if max_turns < 1:
            raise ValueError(
                "max_turns must be positive."
            )

        self.max_turns = max_turns
        self._turns = deque(maxlen=max_turns)

    def add_turn(
        self,
        question,
        result,
        resolved_question=None
    ):

        question = question.strip()

        if not question:
            return False

        status = result.get("status", "ERROR")

        if status not in {
            "SUPPORTED",
            "PARTIAL"
        }:
            return False

        if not result.get("citations"):
            return False

        self._turns.append({
            "question": question,
            "resolved_question": (
                resolved_question or question
            ),
            "status": status,
            "answer": result.get("answer", ""),
            "citations": deepcopy(
                result.get("citations", [])
            )
        })

        return True

    def get_history(self):

        return deepcopy(list(self._turns))

    def latest_turn(self):

        if not self._turns:
            return None

        return deepcopy(self._turns[-1])

    def get_query_context(self):

        return [
            {
                "question": turn["question"],
                "resolved_question": (
                    turn["resolved_question"]
                )
            }
            for turn in self._turns
        ]

    def clear(self):

        self._turns.clear()

    def __len__(self):

        return len(self._turns)
