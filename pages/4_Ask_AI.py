from groq import Groq
import streamlit as st

if "key" not in st.secrets:
    st.error("Missing API key. Add `key = 'your-groq-api-key'` in Streamlit Secrets.")
    st.stop()

client = Groq(
    api_key=st.secrets["key"],
)


def run_query():
    if not txt.strip():
        st.warning("Please enter some text first.")
        return

    try:
        with st.spinner("Running query..."):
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
    except Exception as e:
        st.error(f"Error calling Groq API: {e}")


txt = st.text_area(
    "Text to AI",
)
callQuery = st.button("Run Query")
if callQuery:
    run_query()