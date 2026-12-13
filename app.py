
import streamlit as st
from llm_agent import ask_hardware_assistant

st.set_page_config(
    page_title="Linux Hardware AI Assistant",
    page_icon="💻",
    layout="centered"
)

st.title("💻 Linux Hardware AI Assistant")

st.caption(
    "Ask questions about your laptop's CPU, RAM, "
    "storage and GPU."
)

st.info(
    "This assistant uses approved, read-only Linux "
    "hardware inspection tools."
)

if "history" not in st.session_state:
    st.session_state.history = []

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask about your laptop hardware...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Inspecting your hardware..."):
            try:
                answer = ask_hardware_assistant(
                    question,
                    st.session_state.history
                )
                st.markdown(answer)

            except Exception as error:
                answer = f"An error occurred: {error}"
                st.error(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
    st.session_state.history.extend([
    {"role": "user", "content": question},
    {"role": "assistant", "content": answer}
])

if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.session_state.history = []
    st.rerun()

st.sidebar.markdown("### Available hardware tools")
st.sidebar.write("🖥️ CPU information")
st.sidebar.write("🧠 RAM information")
st.sidebar.write("💾 Storage information")
st.sidebar.write("🎮 GPU information")

st.sidebar.caption(
    "Hardware visibility depends on your Linux environment."
)
