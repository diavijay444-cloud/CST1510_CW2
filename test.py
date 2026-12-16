import os
from groq import Groq
import streamlit as st

client = Groq(
    api_key=st.secrets["key"],
)

def run_query():
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": txt,
            }
        ],
        model="openai/gpt-oss-120b",
    )
    st.markdown(chat_completion.choices[0].message.content)


txt = st.text_area(
    "Text to AI",
)
callQuery = st.button("Run Query")
if callQuery:
    run_query()