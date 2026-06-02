import streamlit as st
from src.helper import extract_text_from_pdf, ask_mistral
from src.job_api import fetch_linkedin_jobs, fetch_naukri_jobs

st.set_page_config(page_title="Job Recommender", layout="wide")
st.title("📄AI Job Recommender")
st.markdown("Upload your resume and get job recommendations based on your skills and experience using the Mistral API.")

uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

if uploaded_file:
    with st.spinner("Extracting text from your resume..."):
        resume_text = extract_text_from_pdf(uploaded_file)

    with st.spinner("Summarizing your resume..."):
        try:
            summary = ask_mistral(
                f"Summarize this resume highlighting the skills, education, and experience: \n\n{resume_text}",
                max_tokens=500,
            )
        except RuntimeError as err:
            st.error(str(err))
            st.stop()

    with st.spinner("Finding skill Gaps..."):
        gaps = ask_mistral(f"Analyze this resume and highlight missing skills, certifications, and experiences needed for better job opportunities: \n\n{resume_text}", max_tokens=400)

    with st.spinner("Creating Future Roadmap..."):
        roadmap = ask_mistral(f"Based on this resume, suggest a future roadmap to improve this person's career prospects (skills to learn, certifications needed, industry exposure): \n\n{resume_text}", max_tokens=400)
    
    # Display nicely formatted results
    st.markdown("---")
    st.header("📑 Resume Summary")
    st.markdown(f"<div style='background-color: #000000; padding: 15px; border-radius: 10px; font-size:16px; color:white;'>{summary}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.header("🛠️ Skill Gaps & Missing Areas")
    st.markdown(f"<div style='background-color: #000000; padding: 15px; border-radius: 10px; font-size:16px; color:white;'>{gaps}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.header("🚀 Future Roadmap & Preparation Strategy")
    st.markdown(f"<div style='background-color: #000000; padding: 15px; border-radius: 10px; font-size:16px; color:white;'>{roadmap}</div>", unsafe_allow_html=True)

    st.success("✅ Analysis Completed Successfully!")


    if st.button("🔎Get Job Recommendations"):
        with st.spinner("Fetching job recommendations..."):
            keywords = ask_mistral(
                f"Based on this resume summary, suggest the best job titles and keywords for searching jobs. Give a comma-separated list only, no explanation.\n\nSummary: {summary}",
                max_tokens=100
            )

            search_keywords_clean = keywords.replace("\n", "").strip()

        st.success(f"Extracted Job Keywords: {search_keywords_clean}")

        with st.spinner("Fetching jobs from LinkedIn and Naukri..."):
            linkedin_jobs = fetch_linkedin_jobs(search_keywords_clean, rows=60)
            naukri_jobs = fetch_naukri_jobs(search_keywords_clean, rows=60)


        st.markdown("---")
        st.header("💼 Top LinkedIn Jobs")

        if linkedin_jobs:
            for job in linkedin_jobs:
                title = job.get('title') or job.get('jobTitle') or 'N/A'
                company = job.get('companyName') or job.get('company') or 'N/A'
                location = job.get('location') or job.get('jobLocation') or 'N/A'
                link = job.get('link') or job.get('url') or job.get('jobUrl') or job.get('applyUrl') or ''
                
                col1, col2 = st.columns([0.8, 0.2])
                with col1:
                    st.markdown(f"**{title}** at *{company}*")
                    st.markdown(f"- 📍 {location}")
                with col2:
                    if link:
                        st.link_button("View Job", link, use_container_width=True)
                st.markdown("---")
        else:
            st.warning("No LinkedIn jobs found.")

        st.markdown("---")
        st.header("💼 Top Naukri Jobs (India)")

        if naukri_jobs:
            for job in naukri_jobs:
                title = job.get('title') or job.get('jobTitle') or 'N/A'
                company = job.get('companyName') or job.get('company') or 'N/A'
                location = job.get('location') or job.get('jobLocation') or 'N/A'
                
                # Try to extract URL from various possible field names
                link = (job.get('url') or job.get('link') or job.get('jobUrl') or 
                       job.get('applyUrl') or job.get('jobLink') or job.get('redirectUrl') or 
                       job.get('actionUrl') or job.get('jobDetailsUrl') or '')
                
                # If no link found, construct one
                if not link and title != 'N/A':
                    # Construct a Naukri search URL as fallback
                    link = f"https://www.naukri.com/jobs-search?keyword={title.replace(' ', '+')}"
                
                col1, col2 = st.columns([0.8, 0.2])
                with col1:
                    st.markdown(f"**{title}** at *{company}*")
                    st.markdown(f"- 📍 {location}")
                with col2:
                    if link:
                        st.link_button("Apply Now", link, use_container_width=True)
                st.markdown("---")
        else:
            st.warning("No Naukri jobs found.")
