
import re
from collections import defaultdict
from pathlib import Path


def normalize_name(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def document_aliases(filename):

    stem = Path(filename).stem

    stem = re.sub(
        r"[_-]?(19|20)\d{2}$",
        "",
        stem
    )

    name = normalize_name(stem)

    aliases = {name}

    known_aliases = {
        "visiontransformer": ["vit", "vision transformer"],
        "googlenet": ["inception", "googlenet"],
        "mobilenetv2": ["mobilenetv2", "mobilenet v2"],
        "mobilenet": ["mobilenet", "mobilenetv1", "mobilenet v1"],
        "resnet": ["resnet", "residual network"],
        "densenet": ["densenet", "dense network"],
        "efficientnet": ["efficientnet"],
        "vgg": ["vgg", "vggnet"]
    }

    aliases.update(
        normalize_name(alias)
        for alias in known_aliases.get(name, [])
    )

    return sorted(aliases)


def detect_documents(query, filenames):

    normalized_query = normalize_name(query)

    detected = []

    for filename in sorted(set(filenames)):

        aliases = document_aliases(filename)

        for alias in aliases:

            if not alias:
                continue

            if alias == "mobilenet":
                query_without_v2 = normalized_query.replace(
                    "mobilenetv2", ""
                )

                if alias not in query_without_v2:
                    continue

            elif alias not in normalized_query:
                continue

            detected.append(filename)
            break

    return detected


def select_diverse_context(
    candidates,
    target_documents=None,
    top_k=8,
    minimum_per_document=2
):

    if top_k <= 0:
        return []

    unique = []
    seen = set()

    for chunk in candidates:

        chunk_id = chunk["chunk_id"]

        if chunk_id not in seen:
            unique.append(chunk)
            seen.add(chunk_id)

    if not target_documents:
        return unique[:top_k]

    groups = defaultdict(list)

    for chunk in unique:
        groups[chunk["filename"]].append(chunk)

    selected = []
    selected_ids = set()

    # Reserve evidence for each requested document.
    for position in range(minimum_per_document):

        for filename in target_documents:

            group = groups.get(filename, [])

            if position >= len(group):
                continue

            chunk = group[position]

            if chunk["chunk_id"] not in selected_ids:

                selected.append(chunk)
                selected_ids.add(chunk["chunk_id"])

            if len(selected) >= top_k:
                return selected

    # Fill remaining slots using the original ranking.
    for chunk in unique:

        if chunk["chunk_id"] not in selected_ids:

            selected.append(chunk)
            selected_ids.add(chunk["chunk_id"])

        if len(selected) >= top_k:
            break

    return selected
