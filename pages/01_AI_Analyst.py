
import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI

st.markdown(
    """
    <style>
    /* Force main page background */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #361138 !important;
    }

    /* Force top header bar to match or become transparent */
    [data-testid="stHeader"] {
        background-color: rgba(0, 0, 0, 0) !important;
    }

    /* Force sidebar background */
    [data-testid="stSidebar"] {
        background-color: #0c4d82 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 1. Load your .env file
load_dotenv(find_dotenv())
api_key = os.getenv("AI_API_KEY")

st.title("💬 Senior Data Analyst AI")

# 2. Stop cleanly with a browser warning if the key is missing
if not api_key:
    st.error("No AI_API_KEY found. Please check your .env file.")
    st.stop()

# 3. Initialize the Groq client
client = OpenAI(
    api_key=api_key,
    base_url="".join(["https://", "api.", "groq.com", "/openai/v1"])
)

# 4. Set up chat memory so messages stay on screen
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! Share a dataset metric or question and I will analyze it."}
    ]

# 5. Display all previous messages in the browser
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# 6. Chat input box at the bottom of the screen
if user_prompt := st.chat_input("e.g., Summarise: 13 of 1200 rows are missing a value."):
    # Show user's message
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    st.chat_message("user").write(user_prompt)

    # Call the AI
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0.1,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a Senior Data Analyst. Analyze dataset metrics concisely and accurately. "
                    "Always structure your response into exactly 3 bullet points:\n"
                    "- **Metric & Percentage:** State the exact figures and calculate percentages to 2 decimal places.\n"
                    "- **Data Quality Impact:** Assess whether the issue is negligible (<1%), moderate (1-5%), or severe (>5%).\n"
                    "- **Recommended Action:** Suggest one concrete data-cleaning step (e.g., imputation, dropping rows, or investigating upstream pipelines).\n"
                    "Do not add conversational filler."
                )
            }
        ] + st.session_state.messages
    )

    reply = response.choices[0].message.content

    # Show AI's reply
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.chat_message("assistant").write(reply)

