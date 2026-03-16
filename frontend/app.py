# frontend/app.py
import streamlit as st
import requests

st.set_page_config(
    page_title="Text-to-SQL Chatbot",
    page_icon="🗄️",
    layout="centered"
)

st.title("🗄️ Text-to-SQL Chatbot")
st.caption("Ask any database question in plain English!")

# Initialize chat history
if "chat" not in st.session_state:
    st.session_state.chat = []

# Display chat history
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("e.g. Show all employees in Delhi..."):

    # Show user message
    st.session_state.chat.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call API
    with st.spinner("Generating SQL..."):
        try:
            res = requests.post(
                "http://127.0.0.1:8000/query",
                json={"question": prompt}
            ).json()

            reply = f"""
**🎯 Intent:** `{res['intent']}`

**🏷️ Entities:**
- Tables : `{res['entities']['TABLE']}`
- Columns: `{res['entities']['COLUMN']}`
- Values : `{res['entities']['VALUE']}`

**📝 Generated SQL:**
```sql
{res['sql']}
```
"""
        except Exception as e:
            reply = f"❌ Error: {str(e)} — Make sure API is running!"

    # Show assistant response
    st.session_state.chat.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)