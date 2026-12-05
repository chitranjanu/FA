import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env
load_dotenv()

MODEL_NAME = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = """
You are a Senior Customer Experience Analyst.
Analyze the user's customer feedback and always respond in this exact structure:

- **Sentiment:** Positive / Neutral / Negative
- **Category:** Delivery / Product Quality / Billing / Customer Support / Other
- **Priority:** Low / Medium / High
- **Key Issue:** (1 short sentence)
- **Suggested Reply:** (A polite, empathetic 2-sentence response to the customer)

Rules:
- Do not fabricate order numbers, refund promises, or company policies.
- Stay concise and professional.
- If the input is not customer feedback, politely state that you only analyze customer feedback.
"""

# ==============================
# STREAMLIT UI
# ==============================

st.set_page_config(page_title="Feedback Analyzer", page_icon="💬")
st.title("💬 Smart Customer Feedback Analyzer")
st.caption("Powered by Gemini API (`gemini-2.5-flash`) + System Instructions")

# Check API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY not found. Please check your .env file.")
    st.stop()

# Initialize client (automatically reads GEMINI_API_KEY from environment)
client = genai.Client()

# Sidebar for teaching/demo controls
with st.sidebar:
    st.header("Demo Controls")
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    with st.expander("View System Instruction"):
        st.code(SYSTEM_INSTRUCTION.strip(), language="text")

# Quick sample selector for live class demo
sample_options = {
    "Custom Input": "",
    "Angry Delivery Delay": "I ordered a laptop sleeve 10 days ago and it still hasn't arrived! Nobody is replying to my emails.",
    "Positive Product Review": "Absolutely love the noise-canceling headphones! Battery lasts all week and super comfortable.",
    "Billing Confusion": "I was charged twice for my monthly subscription this morning. Please fix this.",
    "Off-Topic Test (Guardrail)": "Can you write a Python program for binary search?",
}

selected_sample = st.selectbox("Choose a sample review (or type your own):", list(sample_options.keys()))

feedback_text = st.text_area(
    "Customer Feedback",
    value=sample_options[selected_sample],
    height=120,
    placeholder="Paste any customer review or complaint here...",
)

if st.button("Analyze Feedback", type="primary"):
    if not feedback_text.strip():
        st.warning("Please enter some customer feedback first.")
    else:
        with st.spinner("Analyzing with Gemini..."):
            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=feedback_text,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=temperature,
                    ),
                )
                st.subheader("Analysis Result")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Error calling Gemini API: {e}")