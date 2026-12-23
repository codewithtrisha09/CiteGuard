
from decimal import Decimal, localcontext

from src.table_evidence_store import TableEvidenceStore

class NumericalReasoner:

    def __init__(
        self,
        evidence_path="storage/table_evidence.json",
        pdf_directory="data/pdfs"
    ):

        self.store = TableEvidenceStore(evidence_path)
        self.pdf_directory = pdf_directory

    def verified_records(self):

        integrity = self.store.validate_sources(
            self.pdf_directory
        )

        return [
            record
            for record in integrity["valid_records"]
            if record.get("independently_verified")
            and record.get("reference_matched")
            and record.get("dataset") == "ImageNet"
            and record["source"].get("printed_table_number") == 2
            and record["source"].get("filename") == "EfficientNet_2019.pdf"
            and record["source"].get("page_number") == 6
            and record["source"].get("cell_bbox")
            and record["source"].get("identity_bbox")
        ]

    def get_record(self, model, metric, records=None):

        if records is None:
            records = self.verified_records()

        matches = [
            record for record in records
            if record["model"].casefold() == model.casefold()
            and record["metric"].casefold() == metric.casefold()
        ]

        if len(matches) != 1:
            raise ValueError(
                f"Missing or ambiguous evidence: {model}, {metric}"
            )

        return matches[0]

    @staticmethod
    def value(record):

        value = Decimal(
            str(record["normalized_value"])
        )

        if not value.is_finite() or value < 0:
            raise ValueError("Invalid numerical evidence.")

        return value

    @staticmethod
    def check_compatibility(first, second):

        for field in ["metric", "unit", "dataset"]:

            if first.get(field) != second.get(field):
                raise ValueError(
                    f"Incompatible evidence: {field}"
                )

        for field in [
            "document_sha256",
            "page_number",
            "printed_table_number"
        ]:

            if first["source"].get(field) != second["source"].get(field):
                raise ValueError(
                    f"Incompatible source context: {field}"
                )

    def calculate(
        self,
        first_model,
        second_model,
        metric,
        operation
    ):

        records = self.verified_records()

        first = self.get_record(
            first_model, metric, records
        )

        second = self.get_record(
            second_model, metric, records
        )

        self.check_compatibility(first, second)

        a = self.value(first)
        b = self.value(second)

        unit = first["unit"]

        with localcontext() as context:

            context.prec = 28

            if operation == "difference":

                result = a - b
                formula = f"{a} - {b}"

                if unit == "percent":
                    unit = "percentage points"

            elif operation == "ratio":

                if b == 0:
                    raise ValueError("Division by zero.")

                result = a / b
                formula = f"{a} / {b}"
                unit = "times"

            elif operation == "relative_change":

                if b == 0:
                    raise ValueError("Zero baseline.")

                result = ((a - b) / b) * Decimal("100")
                formula = f"(({a} - {b}) / {b}) * 100"
                unit = "percent"

            else:

                raise ValueError(
                    f"Unsupported operation: {operation}"
                )

        return {
            "status": "SUPPORTED",
            "operation": operation,
            "metric": metric,
            "result": str(result),
            "unit": unit,
            "formula": formula,
            "dataset": first["dataset"],
            "evidence": [first, second],
            "api_calls": 0
        }

    def rank(
        self,
        metric,
        direction="max",
        constraint_metric=None,
        constraint_value=None,
        constraint_operator="<="
    ):

        if direction not in {"min", "max"}:
            raise ValueError("Invalid ranking direction.")

        if constraint_operator not in {"<", "<=", ">", ">="}:
            raise ValueError("Invalid constraint operator.")

        if (constraint_metric is None) != (constraint_value is None):
            raise ValueError("Incomplete constraint.")

        records = self.verified_records()

        # Require complete evidence for all eight variants.
        models = [
            f"EfficientNet-B{i}"
            for i in range(8)
        ]

        candidates = []
        evaluated = []

        for model in models:

            record = self.get_record(
                model, metric, records
            )

            evidence = [record]
            eligible = True

            if constraint_metric is not None:

                constraint = self.get_record(
                    model,
                    constraint_metric,
                    records
                )

                evidence.append(constraint)

                actual = self.value(constraint)
                limit = Decimal(str(constraint_value))

                if not limit.is_finite() or limit < 0:
                    raise ValueError("Invalid constraint value.")

                eligible = {
                    "<": actual < limit,
                    "<=": actual <= limit,
                    ">": actual > limit,
                    ">=": actual >= limit
                }[constraint_operator]

            candidate = {
                "model": model,
                "value": str(self.value(record)),
                "unit": record["unit"],
                "eligible": eligible,
                "evidence": evidence
            }

            evaluated.append(candidate)

            if eligible:
                candidates.append(candidate)

        if not candidates:

            return {
                "status": "ABSTAINED",
                "reason": "No model satisfies the constraint.",
                "evaluated_models": evaluated,
                "api_calls": 0
            }

        candidates.sort(
            key=lambda item: Decimal(item["value"]),
            reverse=(direction == "max")
        )

        best_value = candidates[0]["value"]

        winners = [
            item for item in candidates
            if Decimal(item["value"]) == Decimal(best_value)
        ]

        return {
            "status": "SUPPORTED",
            "operation": "ranking",
            "metric": metric,
            "direction": direction,
            "dataset": "ImageNet",
            "winner": winners[0],
            "winners": winners,
            "ranking": candidates,
            "evaluated_models": evaluated,
            "models_evaluated": len(models),
            "eligible_models": len(candidates),
            "api_calls": 0
        }