import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from PIL import Image
import PyPDF2

st.set_page_config(page_title="Student Analysis", layout="wide")

st.title("📊 Student Academic Performance Dashboard")

file = st.file_uploader(
    "Upload file",
    type=["csv","xlsx","png","jpg","jpeg","pdf"]
)

if file:

    # ---------------- CSV ----------------
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)

    # ---------------- Excel ----------------
    elif file.name.endswith(".xlsx"):
        df = pd.read_excel(file)

    # ---------------- Image ----------------
    elif file.name.endswith(("png","jpg","jpeg")):
        img = Image.open(file)
        st.image(img, caption="Uploaded Image")
        st.info("This is an image preview")
        st.stop()

    # ---------------- PDF ----------------
    elif file.name.endswith(".pdf"):
        pdf = PyPDF2.PdfReader(file)
        text = ""

        for page in pdf.pages:
            text += page.extract_text()

        st.subheader("PDF Content")
        st.text(text)
        st.stop()

    # ---------------- Data Preview and Analysis (only for CSV/Excel) ----------------
    if file.name.endswith(".csv") or file.name.endswith(".xlsx"):
        st.subheader("Dataset Preview")
        st.dataframe(df.head())
        
        # ---------------- Sidebar ----------------
        st.sidebar.title("Analysis Menu")

        option = st.sidebar.selectbox(
            "Choose Analysis",
            [
                "Correlation Heatmap",
                "Scores by Gender",
                "Scores by Race",
                "Score Distribution"
            ]
        )

        # ---------------- Heatmap ----------------
        if option == "Correlation Heatmap":
            corr = df.select_dtypes(include='number').corr()

            fig, ax = plt.subplots(figsize=(6,6))
            sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax)

            st.pyplot(fig)

        # ---------------- Gender ----------------
        if option == "Scores by Gender":
            data = df.groupby("gender")[["math score","reading score","writing score"]].mean()
            st.bar_chart(data)

        # ---------------- Race ----------------
        if option == "Scores by Race":
            data = df.groupby("race/ethnicity")[["math score","reading score","writing score"]].mean()
            st.bar_chart(data)

        # ---------------- Distribution ----------------
        if option == "Score Distribution":
            fig, ax = plt.subplots()
            sns.histplot(df["math score"], kde=True, ax=ax)

            st.pyplot(fig)

else:
    st.info("Upload CSV, Excel, Image or PDF to start.")