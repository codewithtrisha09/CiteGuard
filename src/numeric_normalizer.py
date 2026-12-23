
import re
import unicodedata

from decimal import Decimal, InvalidOperation


SCALE_FACTORS = {
    "": Decimal("1"),
    "K": Decimal("1000"),
    "M": Decimal("1000000"),
    "B": Decimal("1000000000"),
    "T": Decimal("1000000000000")
}


NUMBER_PATTERN = re.compile(
    r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+)"
    r"(?:[eE][+-]?\d+)?)"
    r"\s*([KMBT%]?)$",
    re.IGNORECASE
)


def normalize_numeric(raw_value):

    raw = "" if raw_value is None else str(raw_value)

    text = unicodedata.normalize(
        "NFKC", raw
    ).strip()

    text = text.replace("−", "-")

    result = {
        "raw": raw,
        "is_numeric": False,
        "value": None,
        "unit": None,
        "scale": None
    }

    if not text or text in {
        "-", "—", "–", "N/A", "NA"
    }:
        return result

    # Remove commas only from valid grouped numbers.
    if "," in text:

        if not re.fullmatch(
            r"[+-]?\d{1,3}(?:,\d{3})+"
            r"(?:\.\d+)?\s*[KMBT%]?",
            text,
            re.IGNORECASE
        ):
            return result

        text = text.replace(",", "")

    match = NUMBER_PATTERN.fullmatch(text)

    if not match:
        return result

    try:

        number = Decimal(match.group(1))
        suffix = match.group(2).upper()

        if suffix == "%":

            result.update({
                "is_numeric": True,
                "value": str(number),
                "unit": "percent",
                "scale": "1"
            })

        else:

            factor = SCALE_FACTORS[suffix]

            result.update({
                "is_numeric": True,
                "value": str(number * factor),
                "unit": None,
                "scale": str(factor)
            })

    except (InvalidOperation, KeyError):

        return result

    return result
