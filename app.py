import base64
import os
import re

import streamlit as st
from dotenv import load_dotenv
from groq import Groq


load_dotenv()

TEXT_MODEL = "openai/gpt-oss-120b"
VISION_MODEL = "qwen/qwen3.8-27b"

st.set_page_config(
    page_title="AI Workspace",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1120, #17152e, #101827);
    color: #f8fafc;
}

header {
    visibility: hidden;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263248;
}

.hero {
    background: linear-gradient(120deg, #312e81, #6d28d9, #2563eb);
    padding: 42px 24px;
    border-radius: 22px;
    text-align: center;
    margin-bottom: 28px;
}

.hero h1 {
    color: #ffffff;
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #e0e7ff;
    font-size: 16px;
    margin: 5px 0;
}

.feature-card {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 20px;
    min-height: 125px;
    text-align: center;
}

.feature-card h3 {
    color: #c4b5fd;
}

.feature-card p {
    color: #cbd5e1;
    font-size: 14px;
}

.stChatMessage {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 15px;
    padding: 14px;
    margin-bottom: 12px;
}

.stButton > button {
    width: 100%;
    border-radius: 10px;
    border: 1px solid #6651b8;
    background: #33216f;
    color: white;
    min-height: 42px;
}

.stButton > button:hover {
    border-color: #a78bfa;
    color: white;
    background: #44308b;
}

.footer {
    text-align: center;
    color: #94a3b8;
    padding: 24px 0 8px 0;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("# 🤖 AI Workspace")
    st.caption("Intelligent Conversation Platform")
    st.divider()

    if st.button("＋ New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("### About")
    st.write(
        "An intelligent assistant to help you learn, "
        "explore ideas, write and solve problems."
    )

    st.divider()
    st.markdown("### Capabilities")
    st.write("💬 Answer questions")
    st.write("🖼️ Understand images")
    st.write("📚 Explain concepts")
    st.write("💻 Programming assistance")
    st.write("✍️ Help with writing")
    st.write("💡 Explore ideas")


st.markdown("""
<div class="hero">
    <h1>🤖 AI Workspace</h1>
    <p>Your intelligent assistant for every question.</p>
    <p>Ask anything · Learn something new · Explore possibilities</p>
</div>
""", unsafe_allow_html=True)


if not st.session_state.messages:
    st.markdown(
        "<h2 style='text-align:center;'>Hello! 👋</h2>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<p style='text-align:center;color:#94a3b8;'>"
        "What would you like help with today?</p>",
        unsafe_allow_html=True,
    )

    first, second, third = st.columns(3)

    with first:
        st.markdown("""
        <div class="feature-card">
            <h3>📚 Learn</h3>
            <p>Understand topics and discover new knowledge.</p>
        </div>
        """, unsafe_allow_html=True)

    with second:
        st.markdown("""
        <div class="feature-card">
            <h3>💻 Code</h3>
            <p>Get help with programming and debugging.</p>
        </div>
        """, unsafe_allow_html=True)

    with third:
        st.markdown("""
        <div class="feature-card">
            <h3>💡 Create</h3>
            <p>Develop ideas and create useful content.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### ✨ Try asking")

    left, right = st.columns(2)

    with left:
        if st.button("What is Artificial Intelligence?"):
            st.session_state.pending_prompt = "What is Artificial Intelligence?"
            st.rerun()

        if st.button("Explain Machine Learning"):
            st.session_state.pending_prompt = "Explain Machine Learning"
            st.rerun()

    with right:
        if st.button("Write a Python even-or-odd program"):
            st.session_state.pending_prompt = (
                "Write a Python program to check whether a number is even or odd."
            )
            st.rerun()

        if st.button("What is Generative AI?"):
            st.session_state.pending_prompt = "What is Generative AI?"
            st.rerun()


for message in st.session_state.messages:
    avatar = "👤" if message["role"] == "user" else "🤖"

    with st.chat_message(message["role"], avatar=avatar):
        if message.get("image"):
            st.image(message["image"], width=250)
        st.markdown(message["content"])


chat_value = st.chat_input(
    "Message AI Workspace...",
    accept_file=True,
    file_type=["png", "jpg", "jpeg", "webp"],
    max_upload_size=2,
)

new_message = None

if st.session_state.pending_prompt is not None:
    new_message = {"role": "user", "content": st.session_state.pending_prompt}
    st.session_state.pending_prompt = None
elif chat_value:
    new_message = {
        "role": "user",
        "content": chat_value.text or "Describe this image.",
    }
    if chat_value.files:
        uploaded = chat_value.files[0]
        new_message["image"] = uploaded.getvalue()
        new_message["mime"] = uploaded.type


if new_message:
    st.session_state.messages.append(new_message)

    with st.chat_message("user", avatar="👤"):
        if new_message.get("image"):
            st.image(new_message["image"], width=250)
        st.markdown(new_message["content"])

    with st.chat_message("assistant", avatar="🤖"):
        try:
            conversation = [
                {
                    "role": "system",
                    "content": (
                        "You are a helpful AI assistant. Give accurate, "
                        "clear and easy-to-understand answers. Use examples "
                        "when they make the answer easier to understand."
                    ),
                }
            ]

            # Position of the latest image, if there is one
            last_image = max(
                (i for i, m in enumerate(st.session_state.messages) if m.get("image")),
                default=None,
            )

            for i, m in enumerate(st.session_state.messages):
                content = m["content"]
                if i == last_image:
                    encoded = base64.b64encode(m["image"]).decode()
                    content = [
                        {"type": "text", "text": content},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{m['mime']};base64,{encoded}"},
                        },
                    ]
                # Send only role and content to Groq
                conversation.append({"role": m["role"], "content": content})

            model = VISION_MODEL if last_image is not None else TEXT_MODEL

            with st.spinner("Thinking..."):
                response = client.chat.completions.create(
                    model=model,
                    messages=conversation,
                )

                answer = response.choices[0].message.content or ""

            # Hide the model's thinking text, if any
            answer = re.sub(r"<think>.*?</think>", "", answer, flags=re.S).strip()

            if not answer:
                answer = "I couldn't generate a response. Please try again."

            st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as error:
            st.error(f"Unable to generate a response: {error}")
            st.session_state.messages.pop()


st.markdown("""
<div class="footer">
    ✨ Your Ideas. Your AI. One Conversation.
</div>
""", unsafe_allow_html=True)
