
import os
import requests
import streamlit as st


API_URL = os.getenv(
    "CITEGUARD_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


st.set_page_config(
    page_title="CiteGuard | Research Intelligence",
    page_icon="🛡️",
    layout="wide"
)


def api_request(method, endpoint, **kwargs):

    try:

        response = requests.request(
            method,
            API_URL + endpoint,
            timeout=180,
            **kwargs
        )

        response.raise_for_status()

        return response

    except requests.RequestException as error:

        st.error(f"Backend request failed: {error}")

        return None


def get_json(endpoint, default=None):

    response = api_request("GET", endpoint)

    if response is None:
        return default

    return response.json()


def show_status(status):

    messages = {
        "SUPPORTED": "Evidence-supported answer",
        "PARTIAL": "Partially supported answer",
        "ABSTAINED": "Insufficient or unverifiable evidence",
        "AMBIGUOUS": "Clarification required",
        "CONFLICT": "Conflicting evidence detected",
        "ERROR": "System error"
    }

    message = messages.get(status, status)

    if status == "SUPPORTED":
        st.success(message)

    elif status in {
        "PARTIAL", "ABSTAINED", "CONFLICT"
    }:
        st.warning(message)

    elif status == "AMBIGUOUS":
        st.info(message)

    else:
        st.error(message)


def show_answer(result, key):

    status = result.get("status", "ERROR")

    show_status(status)

    st.text(result.get("answer", ""))

    citations = result.get("citations", [])

    if citations:

        st.markdown("#### Source evidence")

        for i, citation in enumerate(citations):

            filename = citation["filename"]
            page_number = citation["page_number"]

            with st.expander(
                f"{filename} — Page {page_number}"
            ):

                st.caption(
                    citation.get("section_title", "")
                )

                st.text(citation.get("quote", ""))

                document = next(
                    (
                        d for d in documents
                        if d["filename"] == filename
                    ),
                    None
                )

                if document:

                    if st.button(
                        "View original PDF page",
                        key=f"page_{key}_{i}"
                    ):

                        response = api_request(
                            "GET",
                            f"/documents/{document['id']}"
                            f"/pages/{page_number}"
                        )

                        if response is not None:

                            st.image(
                                response.content,
                                caption=(
                                    f"{filename}, "
                                    f"page {page_number}"
                                )
                            )

    if "latency_seconds" in result:

        st.caption(
            f"Latency: "
            f"{result['latency_seconds']:.2f}s"
        )


st.title("🛡️ CiteGuard")

st.caption(
    "Evidence-Grounded Scientific Document Intelligence"
)


health = get_json("/health")

if not health:

    st.error(
        "CiteGuard backend is unavailable. "
        "Start FastAPI before launching the frontend."
    )

    st.stop()


documents = get_json("/documents", [])
stats = get_json("/stats", {})


if "messages" not in st.session_state:
    st.session_state.messages = []


with st.sidebar:

    st.header("Document library")

    st.success("Backend connected")

    st.caption(
        f"Execution profile: "
        f"{health.get('profile', 'lite').upper()}"
    )

    uploaded_files = st.file_uploader(
        "Upload research PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "Process uploaded documents",
        disabled=not uploaded_files
    ):

        for uploaded in uploaded_files:

            with st.spinner(
                f"Processing {uploaded.name}..."
            ):

                response = api_request(
                    "POST",
                    "/documents/upload",
                    files={
                        "file": (
                            uploaded.name,
                            uploaded.getvalue(),
                            "application/pdf"
                        )
                    }
                )

                if response is not None:

                    result = response.json()

                    if result["status"] == "DUPLICATE":

                        st.warning(
                            f"{uploaded.name}: already indexed"
                        )

                    else:

                        st.success(
                            f"{uploaded.name}: indexed"
                        )

        st.rerun()

    st.divider()

    for document in documents:

        with st.expander(document["filename"]):

            st.write(
                f"Pages: {document['page_count']}"
            )

            st.write(
                f"Status: {document['status']}"
            )

            confirmed = st.checkbox(
                "Confirm document removal",
                key=f"confirm_{document['id']}"
            )

            if st.button(
                "Delete document",
                key=f"delete_{document['id']}",
                disabled=not confirmed
            ):

                response = api_request(
                    "DELETE",
                    f"/documents/{document['id']}"
                )

                if response is not None:
                    st.rerun()

    st.divider()

    if st.button("Clear current conversation"):

        st.session_state.messages = []

        st.rerun()


cols = st.columns(4)

cols[0].metric(
    "Documents",
    stats.get("documents", 0)
)

cols[1].metric(
    "PDF pages",
    stats.get("pages", 0)
)

cols[2].metric(
    "Evidence chunks",
    stats.get("chunks", 0)
)

cols[3].metric(
    "Table chunks",
    stats.get("table_chunks", 0)
)


workspace, history_tab, analytics = st.tabs([
    "Research workspace",
    "Query history",
    "System analytics"
])


with workspace:

    st.subheader("Ask your documents")

    st.caption(
        "Questions are evaluated independently. "
        "Answers are grounded in retrieved evidence."
    )

    for i, message in enumerate(
        st.session_state.messages
    ):

        with st.chat_message("user"):
            st.write(message["question"])

        with st.chat_message("assistant"):
            show_answer(message["result"], i)

    question = st.chat_input(
        "Ask a question about your research papers..."
    )

    if question:

        with st.spinner(
            "Retrieving and verifying evidence..."
        ):

            response = api_request(
                "POST",
                "/ask",
                json={
                    "question": question,
                    "debug": False
                }
            )

            if response is not None:

                st.session_state.messages.append({
                    "question": question,
                    "result": response.json()
                })

                st.rerun()


with history_tab:

    st.subheader("Persistent query history")

    history = get_json("/history", [])

    if not history:

        st.info("No saved questions yet.")

    for item in history:

        with st.expander(
            f"{item['status']} | {item['question']}"
        ):

            st.caption(item["created_at"])

            show_answer(
                item,
                f"history_{item['id']}"
            )

    clear_confirmed = st.checkbox(
        "Confirm permanent history deletion"
    )

    if st.button(
        "Clear saved history",
        disabled=not clear_confirmed
    ):

        response = api_request(
            "DELETE",
            "/history"
        )

        if response is not None:
            st.rerun()


with analytics:

    st.subheader("Corpus and reliability analytics")

    st.json(stats)

    if history:

        from collections import Counter

        counts = Counter(
            item["status"] for item in history
        )

        st.markdown("#### Response status distribution")

        st.bar_chart(dict(counts))

        latencies = [
            item["latency"]
            for item in history
            if item.get("latency") is not None
        ]

        if latencies:

            st.metric(
                "Mean recorded response latency",
                f"{sum(latencies)/len(latencies):.2f}s"
            )

    st.info(
        "Live query statistics are not equivalent "
        "to benchmark accuracy."
    )
