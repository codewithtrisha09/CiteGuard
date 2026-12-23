
from src.table_geometry import group_words_into_rows


def detect_column_boundaries(
    words,
    bbox,
    min_gap=4.0,
    min_support=0.75,
    row_tolerance=2.5
):

    if min_gap <= 0:
        raise ValueError("min_gap must be positive.")

    if not 0 < min_support <= 1:
        raise ValueError("Invalid minimum support.")

    if len(bbox) != 4 or bbox[0] >= bbox[2]:
        raise ValueError("Invalid bounding box.")

    rows = group_words_into_rows(
        words,
        tolerance=row_tolerance
    )

    if not rows:
        return [bbox[0], bbox[2]]

    row_gaps = []

    for row in rows:

        gaps = []

        ordered = sorted(
            row,
            key=lambda w: w[0]
        )

        right_edge = ordered[0][2]

        for word in ordered[1:]:

            left_edge = word[0]

            if left_edge - right_edge >= min_gap:

                gaps.append((
                    right_edge,
                    left_edge
                ))

            right_edge = max(
                right_edge,
                word[2]
            )

        row_gaps.append(gaps)

    edges = sorted({
        edge
        for gaps in row_gaps
        for gap in gaps
        for edge in gap
    })

    supported_intervals = []

    for left, right in zip(edges, edges[1:]):

        midpoint = (left + right) / 2

        support = sum(
            any(
                start <= midpoint <= end
                for start, end in gaps
            )
            for gaps in row_gaps
        ) / len(rows)

        if support >= min_support:

            if (
                supported_intervals
                and supported_intervals[-1][1] == left
            ):

                supported_intervals[-1][1] = right

            else:

                supported_intervals.append([
                    left, right
                ])

    boundaries = [bbox[0]]

    for left, right in supported_intervals:

        if right - left >= min_gap:

            boundaries.append(
                round((left + right) / 2, 3)
            )

    boundaries.append(bbox[2])

    return sorted(set(boundaries))
