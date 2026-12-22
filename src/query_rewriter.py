
import re


MODEL_PATTERN = re.compile(
    r"\b("
    r"EfficientNet(?:-B[0-7])?"
    r"|ResNet(?:-\d+)?"
    r"|DenseNet(?:-\d+)?"
    r"|MobileNetV2"
    r"|MobileNet"
    r"|VGG(?:-\d+)?"
    r"|ViT(?:-Base|-Large|-Huge)?"
    r"|Vision Transformer"
    r"|GoogLeNet"
    r")\b",
    re.IGNORECASE
)


PRONOUN_PATTERN = re.compile(
    r"\b(it|its|this model|that model)\b",
    re.IGNORECASE
)


FOLLOW_UP_PATTERN = re.compile(
    r"^(?:and\s+)?what about\b"
    r"|^B[0-7]\s*\??$",
    re.IGNORECASE
)


def extract_models(text):

    return list(dict.fromkeys(
        match.group(0)
        for match in MODEL_PATTERN.finditer(text)
    ))


def rewrite_question(question, history):

    question = question.strip()

    result = {
        "original_question": question,
        "resolved_question": question,
        "rewritten": False,
        "method": "NONE",
        "requires_clarification": False
    }

    if not question:
        return result

    current_models = extract_models(question)

    # Detect follow-ups without conversation context.
    if not history:

        follow_up = (
            FOLLOW_UP_PATTERN.search(question)
            or (
                PRONOUN_PATTERN.search(question)
                and not current_models
            )
        )

        if follow_up:

            result["requires_clarification"] = True
            result["method"] = "MISSING_CONTEXT"

        return result

    previous = history[-1].get(
        "resolved_question",
        history[-1].get("question", "")
    )

    previous_models = extract_models(previous)

    if not previous_models:
        return result

    # Resolve EfficientNet variants.
    variant = re.fullmatch(
        r"(?:and\s+)?(?:what about\s+)?"
        r"(B[0-7])\s*\??",
        question,
        re.IGNORECASE
    )

    if variant and len(previous_models) == 1:

        model = previous_models[0]

        if model.lower().startswith("efficientnet"):

            replacement = (
                "EfficientNet-"
                + variant.group(1).upper()
            )

            resolved = re.sub(
                re.escape(model),
                replacement,
                previous,
                count=1,
                flags=re.IGNORECASE
            )

            result.update({
                "resolved_question": resolved,
                "rewritten": True,
                "method": "MODEL_VARIANT"
            })

            return result

    # Resolve explicit model substitutions.
    substitution = re.fullmatch(
        r"(?:and\s+)?what about\s+(.+?)\s*\??",
        question,
        re.IGNORECASE
    )

    if substitution and len(previous_models) == 1:

        target = substitution.group(1).strip()

        if MODEL_PATTERN.fullmatch(target):

            resolved = re.sub(
                re.escape(previous_models[0]),
                target,
                previous,
                count=1,
                flags=re.IGNORECASE
            )

            result.update({
                "resolved_question": resolved,
                "rewritten": True,
                "method": "MODEL_SUBSTITUTION"
            })

            return result

    # Do not overwrite references in standalone
    # questions that already identify a model.
    if current_models:
        return result

    # Resolve pronouns using the preceding question.
    if PRONOUN_PATTERN.search(question):

        if len(previous_models) != 1:

            result["requires_clarification"] = True
            result["method"] = "AMBIGUOUS_REFERENCE"

            return result

        model = previous_models[0]

        def replace_reference(match):

            if match.group(0).lower() == "its":
                return model + "'s"

            return model

        resolved = PRONOUN_PATTERN.sub(
            replace_reference,
            question
        )

        result.update({
            "resolved_question": resolved,
            "rewritten": True,
            "method": "REFERENCE_RESOLUTION"
        })

    return result
