
import re
import unicodedata
from decimal import Decimal


MODEL = r"(efficientnet-b[0-7])"


def normalize_question(question):

    return " ".join(
        unicodedata.normalize(
            "NFKC", question
        ).casefold().split()
    ).rstrip("?.!")


def canonical_model(model):

    return "EfficientNet-" + model.split("-")[-1].upper()


def parse_numerical_query(question):

    query = normalize_question(question)

    patterns = [
        (
            rf"how many more parameters does {MODEL} have than {MODEL}",
            "Parameters",
            "difference",
            False
        ),
        (
            rf"how many times as many parameters does {MODEL} have as {MODEL}",
            "Parameters",
            "ratio",
            False
        ),
        (
            rf"what is the top-1 accuracy improvement from {MODEL} to {MODEL}",
            "Top-1 Acc.",
            "difference",
            True
        ),
        (
            rf"what is the relative top-1 accuracy improvement from {MODEL} to {MODEL}",
            "Top-1 Acc.",
            "relative_change",
            True
        ),
        (
            rf"what is the difference in flops between {MODEL} and {MODEL}",
            "FLOPS",
            "difference",
            False
        )
    ]

    for pattern, metric, operation, reverse in patterns:

        match = re.fullmatch(pattern, query)

        if match:

            first = canonical_model(match.group(1))
            second = canonical_model(match.group(2))

            if reverse:
                first, second = second, first

            return {
                "type": "calculation",
                "first_model": first,
                "second_model": second,
                "metric": metric,
                "operation": operation
            }

    ranking = re.fullmatch(
        r"which efficientnet variant has the highest "
        r"top-1 accuracy (under|below|at most) "
        r"(\d+(?:\.\d+)?)\s*(m|million) parameters",
        query
    )

    if ranking:

        limit = (
            Decimal(ranking.group(2))
            * Decimal("1000000")
        )

        return {
            "type": "ranking",
            "metric": "Top-1 Acc.",
            "direction": "max",
            "constraint_metric": "Parameters",
            "constraint_value": str(limit),
            "constraint_operator": (
                "<=" if ranking.group(1) == "at most"
                else "<"
            )
        }

    if query == (
        "which efficientnet variant has the lowest flops"
    ):

        return {
            "type": "ranking",
            "metric": "FLOPS",
            "direction": "min"
        }

    if query == (
        "which efficientnet variant has the highest top-1 accuracy"
    ):

        return {
            "type": "ranking",
            "metric": "Top-1 Acc.",
            "direction": "max"
        }

    return None


def execute_numerical_query(question, reasoner):

    parsed = parse_numerical_query(question)

    if parsed is None:
        return None

    arguments = dict(parsed)
    query_type = arguments.pop("type")

    if query_type == "calculation":

        result = reasoner.calculate(**arguments)

    elif query_type == "ranking":

        result = reasoner.rank(**arguments)

    else:
        return None

    result["parsed_query"] = parsed
    result["question"] = question

    return result
