
import streamlit as st

from services.api_client import (
    upload_knowledge_base_document,
    get_knowledge_base_documents,
    delete_knowledge_base_document,
    ask_knowledge_base,
)


st.set_page_config(
    page_title="Personal Knowledge Base",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Personal Knowledge Base")

st.write(
    "Upload your technical notes, interview preparation documents, "
    "and reference materials. Ask questions and get answers grounded "
    "in your own documents."
)

st.divider()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "kb_messages" not in st.session_state:
    st.session_state.kb_messages = []

if "kb_top_k" not in st.session_state:
    st.session_state.kb_top_k = 3


# --------------------------------------------------
# KNOWLEDGE BASE OVERVIEW
# --------------------------------------------------

try:
    kb_data = get_knowledge_base_documents()
    documents = kb_data.get("documents", [])
except RuntimeError as error:
    st.error(str(error))
    documents = []

total_documents = len(documents)
total_chunks = sum(doc.get("chunks", 0) for doc in documents)

col1, col2, col3 = st.columns(3)

col1.metric("Indexed Documents", total_documents)
col2.metric("Total Chunks", total_chunks)
col3.metric("Supported Formats", "PDF, TXT, MD")

st.divider()


# --------------------------------------------------
# DOCUMENT MANAGEMENT
# --------------------------------------------------

st.header("📂 Document Management")

upload_tab, documents_tab = st.tabs(
    ["Upload Documents", "My Documents"]
)


# --------------------------------------------------
# UPLOAD DOCUMENTS
# --------------------------------------------------

with upload_tab:

    st.subheader("Add Knowledge to Your Library")

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=["pdf", "txt", "md"],
        accept_multiple_files=True,
        help="Maximum file size: 10 MB per document.",
    )

    if uploaded_files:

        for uploaded_file in uploaded_files:

            st.write(f"📄 {uploaded_file.name}")

            if uploaded_file.size > 10 * 1024 * 1024:
                st.error(
                    f"{uploaded_file.name} exceeds the 10 MB limit."
                )
                continue

            if st.button(
                f"Upload {uploaded_file.name}",
                key=f"upload_{uploaded_file.name}",
                type="primary",
            ):

                with st.spinner(
                    f"Processing {uploaded_file.name}..."
                ):
                    try:
                        result = upload_knowledge_base_document(
                            uploaded_file
                        )

                        st.success(
                            f"Successfully indexed {result['source']}"
                        )

                        st.write(
                            f"Pages: {result['pages']} | "
                            f"Chunks: {result['chunks']}"
                        )

                        st.rerun()

                    except RuntimeError as error:
                        st.error(str(error))


# --------------------------------------------------
# DOCUMENT LIST AND DELETE
# --------------------------------------------------

with documents_tab:

    st.subheader("Your Indexed Documents")

    if not documents:

        st.info(
            "Your Knowledge Base is empty. "
            "Upload a document to get started."
        )

    else:

        for index, document in enumerate(documents):

            with st.container(border=True):

                col1, col2, col3 = st.columns(
                    [5, 2, 1]
                )

                col1.markdown(
                    f"**📄 {document['source']}**"
                )

                col2.metric(
                    "Chunks",
                    document["chunks"],
                )

                if col3.button(
                    "🗑️",
                    key=f"delete_{index}_{document['source']}",
                    help="Delete this document",
                ):

                    try:
                        result = delete_knowledge_base_document(
                            document["source"]
                        )

                        st.success(result["message"])
                        st.rerun()

                    except RuntimeError as error:
                        st.error(str(error))


st.divider()


# --------------------------------------------------
# RAG CHAT INTERFACE
# --------------------------------------------------

st.header("💬 Ask Your Documents")

st.write(
    "Ask technical questions about the documents "
    "you have uploaded."
)

settings_col1, settings_col2 = st.columns([1, 3])

with settings_col1:

    st.session_state.kb_top_k = st.selectbox(
        "Retrieved chunks",
        options=[1, 2, 3, 4, 5, 6, 8, 10],
        index=2,
        key="kb_retrieval_setting",
        help="Number of relevant document chunks to retrieve.",
    )

with settings_col2:

    st.caption(
        "Answers are generated using retrieved document context. "
        "Source references are displayed below each answer."
    )


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.kb_messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            sources = message.get("sources", [])

            if sources:

                with st.expander(
                    f"📚 Sources ({len(sources)})"
                ):

                    for source in sources:

                        st.markdown(
                            f"**[{source['citation_id']}] "
                            f"{source['source']}**"
                        )

                        if source.get("page_number") is not None:
                            st.caption(
                                f"Page {source['page_number']}"
                            )

                        st.caption(
                            f"Chunk ID: {source['chunk_id']}"
                        )

            provider = message.get("provider")

            if provider:

                fallback = message.get(
                    "fallback_used",
                    False,
                )

                st.caption(
                    f"Provider: {provider} | "
                    f"Model: {message.get('model')} | "
                    f"Fallback: {'Yes' if fallback else 'No'} | "
                    f"Latency: {message.get('latency_seconds', 0):.2f}s"
                )


# --------------------------------------------------
# ASK A QUESTION
# --------------------------------------------------

question = st.chat_input(
    "Ask something about your documents..."
)

if question:

    if not documents:

        st.warning(
            "Upload at least one document before asking questions."
        )

    else:

        st.session_state.kb_messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching your documents and generating an answer..."
            ):

                try:

                    result = ask_knowledge_base(
                        question=question,
                        top_k=st.session_state.kb_top_k,
                    )

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.markdown(answer)

                    if sources:

                        with st.expander(
                            f"📚 Sources ({len(sources)})",
                            expanded=True,
                        ):

                            for source in sources:

                                st.markdown(
                                    f"**[{source['citation_id']}] "
                                    f"{source['source']}**"
                                )

                                if source.get("page_number") is not None:
                                    st.caption(
                                        f"Page {source['page_number']}"
                                    )

                                st.caption(
                                    f"Chunk ID: {source['chunk_id']}"
                                )

                    provider = result.get("provider")

                    if provider:

                        fallback = result.get(
                            "fallback_used",
                            False,
                        )

                        st.caption(
                            f"Provider: {provider} | "
                            f"Model: {result.get('model')} | "
                            f"Fallback: {'Yes' if fallback else 'No'} | "
                            f"Latency: "
                            f"{result.get('latency_seconds', 0):.2f}s"
                        )

                    st.session_state.kb_messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                            "provider": provider,
                            "model": result.get("model"),
                            "fallback_used": result.get(
                                "fallback_used",
                                False,
                            ),
                            "latency_seconds": result.get(
                                "latency_seconds",
                                0,
                            ),
                        }
                    )

                except RuntimeError as error:

                    st.error(str(error))

                    st.session_state.kb_messages.append(
                        {
                            "role": "assistant",
                            "content": f"Unable to generate an answer: {error}",
                            "sources": [],
                        }
                    )


# --------------------------------------------------
# CHAT CONTROLS
# --------------------------------------------------

if st.session_state.kb_messages:

    if st.button("🧹 Clear Chat History"):

        st.session_state.kb_messages = []
        st.rerun()
