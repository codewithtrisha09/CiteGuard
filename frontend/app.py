import os
import requests
import streamlit as st
from collections import Counter
from src.conversation_manager import ConversationManager


API_URL = os.getenv(
    "CITEGUARD_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


st.set_page_config(
    page_title="CiteGuard | Research Intelligence",
    page_icon="🛡️",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "highlighted_pages" not in st.session_state:
    st.session_state.highlighted_pages = {}

if "conversation_manager" not in st.session_state:
    st.session_state.conversation_manager = ConversationManager(max_turns=5)



# ==========================================
# API CLIENT
# ==========================================

def api_request(method, endpoint, **kwargs):

    try:
        headers = dict(kwargs.pop("headers", {}))
        if st.session_state.get("access_token"):
            headers["Authorization"] = "Bearer " + st.session_state.access_token
        response = requests.request(
            method,
            API_URL + endpoint,
            timeout=180,
            headers=headers,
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


# Authenticate before rendering any private workspace content.
def reset_session():
    for key in list(st.session_state.keys()):
        del st.session_state[key]

if not st.session_state.get("access_token"):
    st.title("CiteGuard | Sign in")
    mode = st.radio("Account", ["Login", "Register"])
    with st.form("auth_form", clear_on_submit=True):
        username = st.text_input("Username", max_chars=40)
        password = st.text_input("Password", type="password", max_chars=128)
        submitted = st.form_submit_button(mode)
    if submitted:
        endpoint = "/auth/login" if mode == "Login" else "/auth/register"
        response = api_request("POST", endpoint, json={"username": username, "password": password})
        if response is not None:
            if mode == "Login":
                token = response.json()["access_token"]
                reset_session()
                st.session_state.access_token = token
                st.rerun()
            else:
                st.success("Account created. Select Login to sign in.")
    st.stop()

if api_request("GET", "/auth/me") is None:
    reset_session()
    st.rerun()

if st.sidebar.button("Log out"):
    if api_request("POST", "/auth/logout") is not None:
        reset_session()
        st.rerun()
    st.stop()


# ==========================================
# RESPONSE STATUS
# ==========================================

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


# ==========================================
# V3 EVIDENCE HIGHLIGHTING
# ==========================================

def show_highlighted_evidence(
    document,
    citation,
    key
):

    filename = citation["filename"]
    page_number = citation["page_number"]
    quote = citation.get("quote", "")

    cache_key = (
        f"{document['id']}_"
        f"{page_number}_"
        f"{citation.get('chunk_id', '')}_"
        f"{quote}"
    )

    if st.button(
        "View highlighted evidence",
        key=f"highlight_{key}"
    ):

        with st.spinner(
            "Locating supporting evidence on PDF page..."
        ):

            response = api_request(
                "POST",
                f"/documents/{document['id']}"
                f"/pages/{page_number}/highlight",
                json={
                    "quote": quote
                }
            )

            if response is not None:

                st.session_state.highlighted_pages[
                    cache_key
                ] = {
                    "image": response.content,

                    "found": (
                        response.headers.get(
                            "X-Highlight-Found",
                            "false"
                        ).lower() == "true"
                    ),

                    "method": response.headers.get(
                        "X-Match-Method",
                        "UNKNOWN"
                    ),

                    "regions": response.headers.get(
                        "X-Highlight-Regions",
                        "0"
                    )
                }

    highlighted = (
        st.session_state.highlighted_pages.get(
            cache_key
        )
    )

    if highlighted is not None:

        if highlighted["found"]:

            st.success(
                "Supporting evidence highlighted."
            )

        else:

            st.warning(
                "The quotation could not be located "
                "visually on this page. "
                "Showing the original source page "
                "without highlights."
            )

        col1, col2 = st.columns(2)

        col1.metric(
            "Match method",
            highlighted["method"]
        )

        col2.metric(
            "Highlighted regions",
            highlighted["regions"]
        )

        st.image(
            highlighted["image"],
            caption=(
                f"{filename} — Page {page_number}"
            ),
            use_container_width=True
        )

        st.download_button(
            label="Download evidence image",
            data=highlighted["image"],
            file_name=(
                f"{filename.removesuffix('.pdf')}"
                f"_page_{page_number}_evidence.png"
            ),
            mime="image/png",
            key=f"download_{key}"
        )

        if st.button(
            "Hide evidence image",
            key=f"hide_{key}"
        ):

            st.session_state.highlighted_pages.pop(
                cache_key,
                None
            )

            st.rerun()


# ==========================================
# ANSWER DISPLAY
# ==========================================

def show_answer(result, key):

    status = result.get("status", "ERROR")

    show_status(status)
    if result.get("answer_method") == "VERIFIED_TABLE_LOOKUP":

        st.success(
            "Verified scientific table lookup"
        )

        st.caption(
            "Retrieved directly from audited PDF table cells. "
            "No Gemini API calls required."
        )

    rewrite = result.get("query_rewrite", {})
    if rewrite.get("rewritten"):
        with st.expander("Conversational query resolution", expanded=True):
            st.caption("Original question")
            st.write(rewrite.get("original_question", ""))
            st.caption("Resolved standalone question")
            st.write(rewrite.get("resolved_question", ""))
            st.caption("Resolution method: " + rewrite.get("method", "UNKNOWN"))

    if (
        result.get("cache_hit") is True
        and result.get("answer_method") not in {"VERIFIED_TABLE_LOOKUP", "DETERMINISTIC_NUMERICAL_REASONING"}
    ):
        st.success(
            "Cache HIT — previously verified answer. "
            "No new Gemini API calls."
        )
        original_latency = result.get("original_latency_seconds")
        if original_latency is not None:
            st.caption(f"Original processing time: {original_latency:.3f}s")
    elif (
        result.get("cache_hit") is False
        and result.get("answer_method") not in {"VERIFIED_TABLE_LOOKUP", "DETERMINISTIC_NUMERICAL_REASONING"}
    ):
        st.caption("Cache MISS — freshly processed response.")

    table_info = result.get("table_retrieval", {})
    if (
        table_info.get("matched_records", 0)
        and result.get("answer_method") not in {"VERIFIED_TABLE_LOOKUP", "DETERMINISTIC_NUMERICAL_REASONING"}
    ):
        st.caption(
            f"Experimental table retrieval: {table_info['matched_records']} candidate cells; "
            f"{table_info.get('promoted_chunks', 0)} matching source chunks prioritized. "
            "Candidates are not independently verified answers."
        )

    if result.get("answer_method") == "DETERMINISTIC_NUMERICAL_REASONING":
        st.caption("Deterministic numerical reasoning — no Gemini API calls required.")
        numerical = result.get("numerical_reasoning", {})
        if numerical.get("formula"):
            st.markdown("**Calculation trace**")
            st.code(numerical["formula"], language=None)
        if numerical.get("evaluated_models"):
            with st.expander("Evaluated models", expanded=True):
                st.dataframe([
                    {"Model": row["model"], "Value": row["value"],
                     "Unit": row["unit"], "Eligible": row["eligible"],
                     "Constraint value": row["evidence"][1]["raw_value"] if len(row["evidence"]) > 1 else ""}
                    for row in numerical["evaluated_models"]
                ])

    st.write(result.get("answer", ""))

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

                st.markdown(
                    "**Verified table value**"
                    if citation.get("structured_evidence")
                    else "**Supporting quotation**"
                )

                st.text(
                    citation.get("quote", "")
                )

                document = next(
                    (
                        d for d in documents
                        if d["filename"] == filename
                    ),
                    None
                )
                if document:

                    if citation.get("structured_evidence"):

                        st.caption(
                            "Verified table cell: "
                            + citation.get("model", "")
                            + " | "
                            + citation.get("metric", "")
                        )

                        if st.button(
                            "View original PDF page",
                            key=f"structured_{key}_{i}"
                        ):

                            response = api_request(
                                "GET",
                                f"/documents/{document['id']}"
                                f"/pages/{page_number}"
                            )

                            if response is not None:
                                st.image(response.content)

                    else:

                        show_highlighted_evidence(
                            document=document,
                            citation=citation,
                            key=f"{key}_{i}"
                        )

                else:

                    st.warning(
                        "The original PDF is no longer available."
                    )

                
    latency = result.get(
        "latency_seconds",
        result.get("latency")
    )

    if latency is not None:

        st.caption(
            f"Latency: {latency:.3f}s"
        )


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("🛡️ CiteGuard")

st.caption(
    "V3 Development | Evidence-Grounded "
    "Scientific Document Intelligence"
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


# ==========================================
# DOCUMENT LIBRARY
# ==========================================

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

        st.session_state.highlighted_pages = {}
        st.session_state.conversation_manager.clear()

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

                    st.session_state.highlighted_pages = {}
                    st.session_state.conversation_manager.clear()

                    st.rerun()

    st.divider()

    if st.button("Clear current conversation"):

        st.session_state.messages = []
        st.session_state.highlighted_pages = {}
        st.session_state.conversation_manager.clear()

        st.rerun()


# ==========================================
# CORPUS METRICS
# ==========================================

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


# ==========================================
# APPLICATION TABS
# ==========================================

workspace, history_tab, analytics = st.tabs([
    "Research workspace",
    "Query history",
    "System analytics"
])


# ==========================================
# RESEARCH WORKSPACE
# ==========================================

with workspace:

    st.subheader("Ask your documents")

    st.caption(
        "Conversational research assistant with bounded memory "
        "and PDF-grounded answers."
    )

    for i, message in enumerate(
        st.session_state.messages
    ):

        with st.chat_message("user"):

            st.write(message["question"])

        with st.chat_message("assistant"):

            show_answer(
                message["result"],
                f"chat_{i}"
            )

    question = st.chat_input(
        "Ask a question about your research papers..."
    )

    if question:
        manager = st.session_state.conversation_manager
        with st.spinner("Resolving context and verifying evidence..."):
            response = api_request(
                "POST", "/ask",
                json={"question": question, "debug": False,
                      "conversation_history": manager.get_query_context()}
            )
            if response is not None:
                result = response.json()
                rewrite = result.get("query_rewrite", {})
                manager.add_turn(question, result, rewrite.get("resolved_question", question))
                st.session_state.messages.append({"question": question, "result": result})
                st.rerun()


# ==========================================
# QUERY HISTORY
# ==========================================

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

            st.session_state.highlighted_pages = {}
            st.session_state.conversation_manager.clear()

            st.rerun()


# ==========================================
# SYSTEM ANALYTICS
# ==========================================

with analytics:

    st.subheader(
        "Corpus and reliability analytics"
    )

    st.json(stats)

    if history:

        counts = Counter(
            item["status"] for item in history
        )

        st.markdown(
            "#### Response status distribution"
        )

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

    st.divider()

    st.markdown("#### Evidence visualization")

    highlighted_pages = (
        st.session_state.highlighted_pages
    )

    successful_highlights = sum(
        item["found"]
        for item in highlighted_pages.values()
    )

    hcol1, hcol2 = st.columns(2)

    hcol1.metric(
        "Rendered evidence images",
        len(highlighted_pages)
    )

    hcol2.metric(
        "Successfully highlighted",
        successful_highlights
    )

    st.info(
        "Live query statistics are not equivalent "
        "to benchmark accuracy. Highlight statistics "
        "describe the current browser session."
    )

    st.divider()
    st.markdown("#### Answer cache")

    cache_stats = get_json("/cache/stats")

    if cache_stats is not None:
        c1, c2, c3 = st.columns(3)
        c1.metric("Cached answers", cache_stats.get("cached_answers", 0))
        c2.metric("Cache hits", cache_stats.get("cache_hits", 0))
        c3.metric(
            "Cache lifetime",
            f"{cache_stats.get('ttl_seconds', 86400) / 3600:.0f}h"
        )

        if st.button("Clear answer cache", key="clear_answer_cache"):
            response = api_request("DELETE", "/cache")
            if response is not None:
                st.rerun()
    else:
        st.info("Cache statistics are unavailable. Check the backend cache endpoints.")
