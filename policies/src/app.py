import streamlit as st
from agent import ask

st.title("Credit Risk Assistant")
q = st.text_area("Your question")
if st.button("Ask") and q:
    answer, used = ask(q)
    st.write(answer)
    st.caption(f"Tools used: {used or 'none'}")
