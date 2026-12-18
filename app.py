
import os
import streamlit as st

from dotenv import load_dotenv

from database import initialize_database
from agent import ask_agent
from rag import ingest_documents, DOCS_DIR, VECTOR_DB_DIR


load_dotenv()

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="CampusIQ AI Assistant",
    page_icon="",
    layout="wide"
)

initialize_database()

os.makedirs(DOCS_DIR, exist_ok=True)


# -----------------------------------
# SESSION STATE
# -----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_history" not in st.session_state:
    st.session_state.agent_history = []


# -----------------------------------
# HEADER
# -----------------------------------

st.title("CampusIQ")
st.subheader("Intelligent Academic Assistant")

st.write(
    "Ask academic questions, discover learning resources, "
    "check course eligibility and access student support."
)


# -----------------------------------
# SIDEBAR
# -----------------------------------

with st.sidebar:

    st.header("Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload academic PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True
    )

    if st.button("Save Uploaded Documents"):

        if not uploaded_files:
            st.warning("Please upload at least one document.")

        else:

            saved_count = 0

            for uploaded_file in uploaded_files:

                filepath = os.path.join(
                    DOCS_DIR,
                    os.path.basename(uploaded_file.name)
                )

                with open(filepath, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                saved_count += 1

            st.success(
                f"{saved_count} documents saved successfully."
            )

    if st.button("Index Knowledge Base"):

        with st.spinner("Processing documents and generating embeddings..."):

            try:
                result = ingest_documents()
                st.success(result)

            except Exception as e:
                st.error(f"Indexing error: {str(e)}")

    st.divider()

    st.header("Available Services")

    st.write("Academic Question Answering")
    st.write("Learning Recommendations")
    st.write("Course Search")
    st.write("Eligibility Check")
    st.write("Support Tickets")

    st.divider()

    if os.path.exists(VECTOR_DB_DIR):
        st.success("Knowledge base directory available")
    else:
        st.warning("Please index your documents first.")

    if st.button("Clear Conversation"):

        st.session_state.messages = []
        st.session_state.agent_history = []

        st.rerun()


# -----------------------------------
# SAMPLE QUESTIONS
# -----------------------------------

with st.expander("Try these sample questions"):

    st.markdown("""
    **Academic Questions**
    - Explain supervised learning.
    - What is RAG?
    - Explain neural networks from my notes.

    **Learning Recommendations**
    - I know Python basics. Suggest an AI learning path.
    - Recommend resources to learn Java Full Stack.

    **Student Services**
    - Show available courses.
    - Check my eligibility for Artificial Intelligence.
    - I need help accessing my course.
    """)


# -----------------------------------
# DISPLAY CHAT HISTORY
# -----------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# -----------------------------------
# USER INPUT
# -----------------------------------

question = st.chat_input(
    "Ask CampusIQ anything..."
)


# -----------------------------------
# AGENT EXECUTION
# -----------------------------------

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("CampusIQ is thinking..."):

            try:

                answer, history = ask_agent(
                    question,
                    st.session_state.agent_history.copy()
                )

                if not isinstance(answer, str):
                    answer = str(answer)

                st.markdown(answer)

                st.session_state.agent_history = history

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )
