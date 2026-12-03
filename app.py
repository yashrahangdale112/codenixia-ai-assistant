import streamlit as st
from assistant import DEFAULT_MODEL, MODE_INSTRUCTIONS, generate_chat_reply

st.set_page_config(
    page_title="Codenixia AI Business Assistant Pro",
    page_icon="💼",
    layout="wide",
)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("💼 Codenixia AI Business Assistant")
st.caption("Multi-turn business strategy, outreach, SOPs, aur client replies ke liye pro workspace")

with st.sidebar:
    st.header("Workspace Settings")

    mode = st.selectbox(
        "Assistant Mode",
        options=list(MODE_INSTRUCTIONS.keys()),
        index=0,
    )

    model_name = st.text_input(
        "Gemini Model",
        value=DEFAULT_MODEL,
        help="Default: gemini-3.5-flash-lite",
    )

    temperature = st.slider(
        "Creativity (Temperature)",
        min_value=0.0,
        max_value=1.0,
        value=0.4,
        step=0.1,
    )

    business_context = st.text_area(
        "Business Context",
        placeholder="Example: Hum local restaurants ke liye reels + Google Maps SEO agency chalate hain...",
        height=140,
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    with col2:
        chat_export = "\n\n".join(
            f"**{m['role'].upper()}:** {m['content']}" for m in st.session_state.messages
        )
        st.download_button(
            label="Export .md",
            data=chat_export or "No conversation yet.",
            file_name="business_assistant_chat.md",
            mime="text/markdown",
            use_container_width=True,
        )

# Existing conversation render karo
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_prompt = st.chat_input("Apna business sawal ya task likho...")

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Soch raha hoon..."):
            try:
                reply = generate_chat_reply(
                    messages=st.session_state.messages,
                    mode=mode,
                    business_context=business_context,
                    model_name=model_name,
                    temperature=temperature,
                )
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                error_msg = f"Error: {e}"
                st.error(error_msg)
