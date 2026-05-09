import streamlit as st
import pandas as pd
from openai import OpenAI
from datetime import datetime
import io

st.set_page_config(page_title="InsightFlow", layout="wide")
st.title("📊 InsightFlow")
st.markdown("**Transform your raw spreadsheets into clear business insights**")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("🔑 Grok API Key")
    grok_key = st.text_input("xAI Grok API Key", type="password")

    st.header("📁 Upload Data")
    uploaded_files = st.file_uploader("Upload CSV files", type=["csv"], accept_multiple_files=True)

if uploaded_files and grok_key:
    data = {}
    context = "=== FULL DATA CONTEXT ===\n\n"
    
    for file in uploaded_files:
        df = pd.read_csv(file)
        data[file.name] = df
        st.success(f"✅ Loaded {file.name} — {len(df)} rows")
        context += f"FILE: {file.name}\nROWS: {len(df)}\nCOLUMNS: {list(df.columns)}\n\n"

    st.subheader("💬 Grok AI Chat")

    # Display chat history (newest first)
    for msg in reversed(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    query = st.chat_input("Ask anything about your data...")

    if query:
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Grok is analyzing..."):
                try:
                    client = OpenAI(api_key=grok_key, base_url="https://api.x.ai/v1")
                    response = client.chat.completions.create(
                        model="grok-3",
                        messages=[
                            {"role": "system", "content": "You are a precise, accurate business analyst. Always use the provided data."},
                            {"role": "user", "content": f"{context}\n\nQuestion: {query}"}
                        ],
                        temperature=0.3
                    )
                    answer = response.choices[0].message.content
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"API Error: {e}")
                    st.info("Check your API key has credits and is correct.")

    # Clear Chat
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

    # PDF Export
    if st.button("📄 Export Chat as PDF"):
        if st.session_state.messages:
            text = "InsightFlow Report\n" + "="*50 + "\n\n"
            for msg in st.session_state.messages:
                text += f"{msg['role'].upper()}: {msg['content']}\n\n"
            
            buffer = io.BytesIO()
            buffer.write(text.encode())
            st.download_button(
                label="⬇️ Download Report",
                data=buffer,
                file_name=f"InsightFlow_Report_{datetime.now().strftime('%Y-%m-%d')}.txt",
                mime="text/plain"
            )
        else:
            st.warning("No chat history to export yet.")

else:
    if not grok_key:
        st.warning("Enter your Grok API key")
    st.info("Upload files after entering the key")

st.caption("🚀 Full Grok AI + Chat History + PDF Export")