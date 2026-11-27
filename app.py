import streamlit as st

st.set_page_config(
    page_title="AI Developer Insights 2026",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Developer Insights 2026")

st.subheader("L'adoption de l'intelligence artificielle")

st.markdown("""
### Notre problématique

Comment une ESN française peut-elle accompagner
efficacement l'adoption de l'intelligence artificielle
auprès de ses développeurs ?
""")

st.divider()

st.info("Application en cours de développement.")

st.sidebar.title("AI Developer Insights")

zone = st.sidebar.selectbox(
    "Zone géographique",
    ["France", "Europe", "Monde"]
)

st.write("Zone géographique sélectionnée :", zone)

st.caption("Source prévue : Stack Overflow Developer Survey 2026")