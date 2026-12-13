import json
import tempfile
from pathlib import Path
import streamlit as st
from llm import ask_resume, extract_resume, jobs_in_year
from loader import load_text
st.set_page_config(page_title="Resume Extractor", page_icon="📄")
st.title("📄 Resume Extractor")
st.write("Upload a resume and a local AI model will pull out the key details.")

uploaded = st.file_uploader("Upload a resume", type=["pdf", "docx", "txt"])
model = st.selectbox("Model", ["llama3.2", "llama3.1:8b"])

if uploaded and st.button("Extract"):
    # Save the upload to a temporary file so loader.py can read it
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = Path(tmp.name)

    try:
        with st.spinner("Reading the resume..."):
            text = load_text(tmp_path)
            resume = extract_resume(text, model=model)
    except (ValueError, SystemExit) as err:
        st.error(str(err))
    else:
        st.header(resume.name)
        col1, col2, col3 = st.columns(3)
        col1.write(f"📧 {resume.email or '—'}")
        col2.write(f"📞 {resume.phone or '—'}")
        col3.write(f"📍 {resume.location or '—'}")

        if resume.summary:
            st.subheader("Summary")
            st.write(resume.summary)

        st.subheader("Skills")
        st.write(", ".join(resume.skills) or "—")

        st.subheader("Experience")
        for job in resume.experience:
            st.markdown(f"**{job.title}**, {job.company} ({job.start_date or '?'} to {job.end_date or '?'})")
            if job.description:
                st.write(job.description)

        st.subheader("Education")
        for edu in resume.education:
            st.write(f"{edu.degree or ''}, {edu.institution} {edu.year or ''}")

        st.download_button(
            "Download as JSON",
            json.dumps(resume.model_dump(), indent=2),
            file_name=f"{Path(uploaded.name).stem}.json",
            mime="application/json",
        )
    finally:
        tmp_path.unlink(missing_ok=True)  # delete the temporary copy

st.divider()
st.subheader("Ask a question about this resume")
question = st.text_input("For example: Where did I work in 2021?")

if uploaded and question and st.button("Ask"):
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = Path(tmp.name)
    try:
        with st.spinner("Thinking..."):
            answer = ask_resume(load_text(tmp_path), question)
        st.write(answer)
    finally:
        tmp_path.unlink(missing_ok=True)

st.divider()
st.subheader("Which jobs overlap a year?")
year = st.number_input("Year", min_value=1990, max_value=2100, value=2021, step=1)

if uploaded and st.button("Find jobs"):
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = Path(tmp.name)
    try:
        with st.spinner("Reading the resume..."):
            resume = extract_resume(load_text(tmp_path))
        for job in jobs_in_year(resume, int(year)):
            st.write(f"{job.title}, {job.company} ({job.start_date} to {job.end_date})")
    finally:
        tmp_path.unlink(missing_ok=True)