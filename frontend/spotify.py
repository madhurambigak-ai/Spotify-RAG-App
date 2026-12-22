
import streamlit as st
import requests
import os

# Page configuration
st.set_page_config(
    page_title="Spotify AI Assistant",
    page_icon="🎵",
    layout="wide"
)

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000/ask"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "chat_number" not in st.session_state:
    st.session_state.chat_number = 1


# Custom colorful UI
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #17142b, #222044, #192d4a);
    color: white;
}

header {
    background: transparent !important;
}

.block-container {
    padding-top: 2rem;
    max-width: 1000px;
}

h1, h2, h3, p, label {
    color: white !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #251b46, #172b4d);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 18px;
    padding: 15px;
    margin-bottom: 15px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 2px solid #9b5cff;
    border-radius: 18px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #8b5cf6, #ec4899);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 18px;
    font-weight: bold;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #ec4899, #8b5cf6);
    color: white;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# Sidebar
with st.sidebar:

    st.markdown("# 🎵 Spotify AI")

    st.markdown("### Your Assistant")

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.chat_history = []
        st.session_state.chat_number += 1
        st.rerun()

    st.markdown("---")

    st.markdown("### 💬 Current Conversation")

    st.caption(f"Chat {st.session_state.chat_number}")

    st.markdown("---")

    st.markdown("### 📚 Knowledge Base")
    st.write("Spotify Architecture PDF")
    st.write("FAISS Vector Database")
    st.write("LangChain + OpenAI")


# Main chat area
st.markdown(
    "<h1 style='text-align:center;'>🎧 Spotify AI Assistant</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:#c4b5fd !important;'>"
    "Ask me anything about your Spotify architecture PDF."
    "</p>",
    unsafe_allow_html=True
)

st.markdown("---")


# Welcome screen
if not st.session_state.messages:

    st.markdown(
        "<h3 style='text-align:center;'>✨ Hello! Welcome</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;'>"
        "I'm your Spotify Architecture Assistant. "
        "Ask me a question to get started!"
        "</p>",
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info("🎵 What is the Spotify application architecture?")

    with col2:
        st.info("🗄️ What databases are used in the architecture?")


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):
            st.caption(
                "📄 PDF pages: "
                + ", ".join(map(str, message["sources"]))
            )


# Chat input
question = st.chat_input(
    "Message Spotify AI Assistant..."
)

if question:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Get answer from backend
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                payload = {
                    "question": question,
                    "history": st.session_state.messages[:-1]
                }

                response = requests.post(
                    BACKEND_URL,
                    json=payload,
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                answer = result["answer"]
                sources = result.get("sources", [])

                st.markdown(answer)

                if sources:
                    st.caption(
                        "📄 PDF pages: "
                        + ", ".join(map(str, sources))
                    )

                # Save assistant message
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except requests.exceptions.RequestException as e:

                error_message = (
                    "⚠️ Unable to connect to the backend. "
                    "Please check whether the backend is running."
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
