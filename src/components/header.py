import streamlit as st
from pathlib import Path

def header_home():
    logo_url = "https://static.vecteezy.com/system/resources/previews/050/232/845/non_2x/student-icon-with-university-graduation-or-degree-symbol-glyph-illustration-vector.jpg"

    st.markdown(f"""
        <div style="display:flex; flex-direction:column; align-items: center; justify-content: center; margin-bottom: 30px; margin-top: 30px;">
            <img src='{logo_url}' height=100px />
            <h1 style='text-align: center; color:#E0E3FF;'>SNAP</br>CLASS</h1>

        </div>
    
               """, unsafe_allow_html=True)


