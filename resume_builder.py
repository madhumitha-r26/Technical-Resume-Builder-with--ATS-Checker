import streamlit as st
from datetime import date
import base64
from io import BytesIO
from xhtml2pdf import pisa
from io import BytesIO
import streamlit.components.v1 as components


# --------------------------------------------------
# Helper: Download HTML preview as PDF
# --------------------------------------------------
def create_pdf(html_content: str) -> bytes:
    """Convert HTML string to PDF bytes"""
    result = BytesIO()
    pisa_status = pisa.CreatePDF(html_content, dest=result)

    if pisa_status.err:
        return None
    return result.getvalue()

# --------------------------------------------------
# Helper: Convert text to bullet list
# --------------------------------------------------
def text_to_bullet_list(text: str) -> str:
    if not text or not text.strip():
        return ""

    lines = [line.strip() for line in text.strip().split("\n") if line.strip()]
    cleaned_lines = []
    for line in lines:
        cleaned = line.lstrip("•-*–—●○►▪ ").strip()
        if cleaned:
            cleaned_lines.append(cleaned)

    if not cleaned_lines:
        return ""

    html = "<ul style='margin: 0.35rem 0 0.6rem 1.1rem; padding: 0;'>"
    for line in cleaned_lines:
        html += f"<li style='margin-bottom: 0.22rem;'>{line}</li>"
    html += "</ul>"
    return html


# --------------------------------------------------
# Helper: Convert uploaded image to base64
# --------------------------------------------------
def get_image_base64(uploaded_file):
    if uploaded_file is None:
        return None
    bytes_data = uploaded_file.getvalue()
    base64_str = base64.b64encode(bytes_data).decode()
    return f"data:image/{uploaded_file.type.split('/')[-1]};base64,{base64_str}"

def create_pdf_friendly_html(html_content: str, theme_color: str, selected_font: str) -> str:
    """
    Create a simplified HTML version that xhtml2pdf can handle properly.
    """
    # Very simplified CSS that xhtml2pdf supports well
    simplified_css = f"""
    <style>
        body {{
            font-family: '{selected_font}', Arial, sans-serif;
            font-size: 11pt;
            color: #222;
            line-height: 1.45;
            margin: 40px;
        }}
        h1 {{
            font-size: 22pt;
            color: {theme_color};
            margin-bottom: 4px;
        }}
        .contact {{
            font-size: 10pt;
            color: #444;
            margin-bottom: 6px;
        }}
        .links {{
            font-size: 10pt;
            margin-bottom: 14px;
        }}
        .section-title {{
            font-size: 13pt;
            font-weight: bold;
            color: {theme_color};
            border-bottom: 1.5px solid {theme_color};
            margin-top: 16px;
            margin-bottom: 8px;
            padding-bottom: 3px;
        }}
        .job-title {{
            font-weight: bold;
            font-size: 11pt;
        }}
        .company {{
            font-style: italic;
            color: #555;
        }}
        .dates {{
            color: #666;
            font-size: 10pt;
        }}
        ul {{
            margin-top: 4px;
            margin-bottom: 8px;
            padding-left: 18px;
        }}
        li {{
            margin-bottom: 3px;
        }}
        a {{
            color: {theme_color};
            text-decoration: none;
        }}
    </style>
    """

    # You can either:
    # A) Return a fully rewritten simple HTML, or
    # B) Just inject better CSS (simpler approach below)

    return html_content.replace(
        "<style>",
        simplified_css + "<style>"
    )

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="Technical Resume Builder",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)



# --------------------------------------------------
# Initialize Session State
# --------------------------------------------------
if "experiences" not in st.session_state:
    st.session_state.experiences = []
if "educations" not in st.session_state:
    st.session_state.educations = []
if "certifications" not in st.session_state:
    st.session_state.certifications = []
if "projects" not in st.session_state:
    st.session_state.projects = []
if "achievements" not in st.session_state:
    st.session_state.achievements = []
if "custom_skills" not in st.session_state:
    st.session_state.custom_skills = []
if "profile_photo" not in st.session_state:
    st.session_state.profile_photo = None


# --------------------------------------------------
# Helper functions for dynamic lists
# --------------------------------------------------
def add_experience():
    st.session_state.experiences.append({
        "job_title": "", "company": "", "start_date": None,
        "end_date": None, "is_present": False, "description": ""
    })

def remove_experience(idx):
    st.session_state.experiences.pop(idx)

def add_education():
    st.session_state.educations.append({
        "degree": "", "institution": "", "graduation_year": "", "gpa": ""
    })

def remove_education(idx):
    st.session_state.educations.pop(idx)

def add_certification():
    st.session_state.certifications.append({
        "name": "", "issuer": "", "date": None
    })

def remove_certification(idx):
    st.session_state.certifications.pop(idx)

def add_project():
    st.session_state.projects.append({
        "title": "", "link": "", "description": ""
    })

def remove_project(idx):
    st.session_state.projects.pop(idx)

def add_achievement():
    st.session_state.achievements.append("")

def remove_achievement(idx):
    st.session_state.achievements.pop(idx)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:
    st.title("Settings")

    st.markdown("### Resume Theme")
    theme_color = st.color_picker("Pick Text Color:", "#000000")

    st.markdown("### Resume Font")
    selected_font = st.radio(
        "Choose a font for your resume:",
        options=["Calibri", "Arial", "Garamond", "Helvetica", "Georgia"],
        index=0
    )

    st.markdown("### Profile Photo")
    show_photo = st.checkbox("Show profile photo", value=True)

    uploaded_photo = st.file_uploader(
        "Upload your photo",
        type=["png", "jpg", "jpeg"],
        help="Recommended: square image (400×400 or larger)"
    )

    if uploaded_photo is not None:
        st.session_state.profile_photo = uploaded_photo

    if st.session_state.profile_photo is not None:
        if st.button(" Remove Photo", use_container_width=True):
            st.session_state.profile_photo = None
            st.rerun()

    st.divider()

    if st.button("❌ Clear All Data", type="secondary", use_container_width=True):
        for key in ["experiences", "educations", "certifications", "projects", "achievements", "custom_skills"]:
            st.session_state[key] = []
        st.session_state.profile_photo = None
        st.rerun()


# --------------------------------------------------
# Dynamic CSS based on theme color
# --------------------------------------------------
st.markdown(f"""
<style>
    .main-header {{
        font-size: 2.2rem;
        font-weight: 700;
        color: {theme_color};
        margin-bottom: 0.2rem;
        text-align: center;
    }}
    .sub-header {{
        color: #555;
        margin-bottom: 1.5rem;
        text-align: center;
    }}
    .section-header {{
        font-size: 1.3rem;
        font-weight: 600;
        color: {theme_color};
        border-bottom: 2px solid {theme_color};
        padding-bottom: 0.3rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------
st.markdown('<h1 class="main-header"> Technical Resume Builder</h1>', unsafe_allow_html=True)


# --------------------------------------------------
# TABS
# --------------------------------------------------
tab1, tab2 = st.tabs(["📝 Build Resume", "👁️ Live Preview & Download"])

# ==================================================
# TAB 1 : BUILD RESUME
# ==================================================
with tab1:

    # Personal Information
    st.write('**👤 Personal Information**')

    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input("Full Name *", placeholder="John Doe")
    with col2:
        email = st.text_input("Email Address *", placeholder="john.doe@email.com")
    with col3:
        phone = st.text_input("Phone Number", placeholder="+1 234 567 8900")

    col4, col5, col6 = st.columns(3)
    with col4:
        linkedin = st.text_input("LinkedIn URL", placeholder="https://linkedin.com/in/...")
    with col5:
        github = st.text_input("GitHub URL", placeholder="https://github.com/...")
    with col6:
        website = st.text_input("Portfolio / Website", placeholder="https://...")

    location = st.text_input("Location (City, Country)", placeholder="San Francisco, CA")

    st.divider()

    # Career Objective
    st.write('**🎯 Professional Summary**')
    career_objective = st.text_area(
        "Write a short professional summary (2-4 sentences)",
        height=120,
        placeholder="Results-driven software engineer with 5+ years of experience..."
    )

    st.divider()

    # Work Experience
    st.write('**💼 Work Experience**')

    if not st.session_state.experiences:
        st.info("No work experience added yet.")
        if st.button("➕ Add First Experience"):
            add_experience()
            st.rerun()

    for i, exp in enumerate(st.session_state.experiences):
        with st.expander(f"Experience #{i+1}" + (f" – {exp['job_title']}" if exp['job_title'] else ""), expanded=True):
            c1, c2 = st.columns(2)
            with c1:
                exp["job_title"] = st.text_input("Job Title *", value=exp["job_title"], key=f"job_title_{i}")
            with c2:
                exp["company"] = st.text_input("Company *", value=exp["company"], key=f"company_{i}")

            c3, c4, c5 = st.columns([2, 2, 1])
            with c3:
                exp["start_date"] = st.date_input("Start Date", value=exp["start_date"], key=f"start_{i}")
            with c4:
                if exp.get("is_present"):
                    st.text_input("End Date", value="Present", disabled=True, key=f"end_display_{i}")
                    exp["end_date"] = None
                else:
                    exp["end_date"] = st.date_input("End Date", value=exp["end_date"], key=f"end_{i}")
            with c5:
                exp["is_present"] = st.checkbox("Present", value=exp.get("is_present", False), key=f"present_{i}")

            exp["description"] = st.text_area(
                "Description / Achievements (one point per line)",
                value=exp["description"],
                height=120,
                key=f"desc_{i}",
                placeholder="Developed a microservices architecture...\nLed a team of 5 engineers..."
            )

            if st.button("❌ Remove this experience", key=f"rm_exp_{i}"):
                remove_experience(i)
                st.rerun()

    if st.session_state.experiences:
        if st.button("➕ Add Another Experience"):
            add_experience()
            st.rerun()

    st.divider()

    # Education
    st.write('**🎓 Education**')

    if not st.session_state.educations:
        st.info("No education entries yet.")
        if st.button("➕ Add First Education"):
            add_education()
            st.rerun()

    for i, edu in enumerate(st.session_state.educations):
        with st.expander(f"Education #{i+1}" + (f" – {edu['degree']}" if edu['degree'] else ""), expanded=True):
            c1, c2 = st.columns(2)
            with c1:
                edu["degree"] = st.text_input("Degree / Program *", value=edu["degree"], key=f"degree_{i}")
            with c2:
                edu["institution"] = st.text_input("Institution *", value=edu["institution"], key=f"inst_{i}")

            c3, c4 = st.columns(2)
            with c3:
                edu["graduation_year"] = st.text_input("Graduation Year", value=edu["graduation_year"], key=f"year_{i}")
            with c4:
                edu["gpa"] = st.text_input("GPA (optional)", value=edu.get("gpa", ""), key=f"gpa_{i}")

            if st.button("❌ Remove", key=f"rm_edu_{i}"):
                remove_education(i)
                st.rerun()

    if st.session_state.educations:
        if st.button("➕ Add Another Education"):
            add_education()
            st.rerun()

    st.divider()

    # Skills
    st.write('**🛠️ Skills**')

    predefined = [
        "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust", "Kotlin", "Swift",
        "PHP", "Ruby", "R", "SQL", "HTML/CSS", "React", "Next.js", "Vue.js", "Angular", "Node.js",
        "Django", "Flask", "FastAPI", "Spring Boot", "Tailwind CSS", "GraphQL", "REST API",
        "Machine Learning", "Deep Learning", "Data Analysis", "Pandas", "NumPy", "Scikit-learn",
        "TensorFlow", "PyTorch", "NLP", "Computer Vision", "Power BI", "Tableau",
        "AWS", "Azure", "Google Cloud (GCP)", "Docker", "Kubernetes", "Terraform", "CI/CD",
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "Firebase",
        "Git", "GitHub", "Jira", "Agile", "Scrum", "Figma", "System Design", "Microservices",
        "Leadership", "Communication", "Problem Solving", "Project Management"
    ]

    selected_skills = st.multiselect("Select from common skills", options=predefined, default=[])

    custom_skill = st.text_input("Add a custom skill", placeholder="e.g. LangChain, LangGraph...")
    if custom_skill and custom_skill not in st.session_state.custom_skills:
        st.session_state.custom_skills.append(custom_skill)

    if st.session_state.custom_skills:
        st.write("Custom skills:")
        cols = st.columns(min(6, len(st.session_state.custom_skills)))
        for idx, skill in enumerate(st.session_state.custom_skills):
            with cols[idx % len(cols)]:
                if st.button(f"❌ {skill}", key=f"rm_skill_{idx}"):
                    st.session_state.custom_skills.pop(idx)
                    st.rerun()

    all_skills = selected_skills + st.session_state.custom_skills

    st.divider()

    # Projects
    st.write('**🚀 Projects**')

    if not st.session_state.projects:
        st.info("No projects added yet.")
        if st.button("➕ Add First Project"):
            add_project()
            st.rerun()

    for i, proj in enumerate(st.session_state.projects):
        with st.expander(f"Project #{i+1}" + (f" – {proj['title']}" if proj['title'] else ""), expanded=True):
            proj["title"] = st.text_input("Project Title *", value=proj["title"], key=f"proj_title_{i}")
            proj["link"] = st.text_input("Project Link", value=proj["link"], key=f"proj_link_{i}")
            proj["description"] = st.text_area("Description (one point per line)", value=proj["description"],
                                               height=100, key=f"proj_desc_{i}")

            if st.button("❌ Remove project", key=f"rm_proj_{i}"):
                remove_project(i)
                st.rerun()

    if st.session_state.projects:
        if st.button("➕ Add Another Project"):
            add_project()
            st.rerun()

    st.divider()

    # Certifications
    st.write('**📜 Certifications**', unsafe_allow_html=True)

    if not st.session_state.certifications:
        st.info("No certifications added yet.")
        if st.button("➕ Add First Certification"):
            add_certification()
            st.rerun()

    for i, cert in enumerate(st.session_state.certifications):
        with st.expander(f"Certification #{i+1}" + (f" – {cert['name']}" if cert['name'] else ""), expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                cert["name"] = st.text_input("Certification Name", value=cert["name"], key=f"cert_name_{i}")
            with c2:
                cert["issuer"] = st.text_input("Issuing Organization", value=cert["issuer"], key=f"cert_issuer_{i}")
            with c3:
                cert["date"] = st.date_input("Issue Date", value=cert["date"], key=f"cert_date_{i}")

            if st.button("❌ Remove", key=f"rm_cert_{i}"):
                remove_certification(i)
                st.rerun()

    if st.session_state.certifications:
        if st.button("➕ Add Another Certification"):
            add_certification()
            st.rerun()

    st.divider()

    # Achievements
    st.write('**🏆 Achievements & Awards**', unsafe_allow_html=True)

    if not st.session_state.achievements:
        st.info("No achievements added yet.")
        if st.button("➕ Add First Achievement"):
            add_achievement()
            st.rerun()

    for i, ach in enumerate(st.session_state.achievements):
        cols = st.columns([10, 1])
        with cols[0]:
            st.session_state.achievements[i] = st.text_input(
                f"Achievement #{i+1}", value=ach, key=f"ach_{i}",
                placeholder="Won 1st place in XYZ Hackathon 2024"
            )
        with cols[1]:
            st.write("")
            if st.button("❌", key=f"rm_ach_{i}"):
                remove_achievement(i)
                st.rerun()

    if st.session_state.achievements:
        if st.button("➕ Add Another Achievement"):
            add_achievement()
            st.rerun()

# ==================================================
# TAB 2 : LIVE PREVIEW & DOWNLOAD
# ==================================================
with tab2:
    st.header("Live Resume Preview")
    st.caption("This is how your resume will look. You can download it as HTML or PDF.")

    # ---------- Build contact & links ----------
    contact_parts = []
    if email: contact_parts.append(email)
    if phone: contact_parts.append(phone)
    if location: contact_parts.append(location)

    links = []
    if linkedin: links.append(f'<a href="{linkedin}" target="_blank">LinkedIn</a>')
    if github: links.append(f'<a href="{github}" target="_blank">GitHub</a>')
    if website: links.append(f'<a href="{website}" target="_blank">Portfolio</a>')

    contact_line = " | ".join(contact_parts)
    links_line = " • ".join(links) if links else ""

    # ---------- Photo + Header (Reliable Layout) ----------
    photo_html = ""
    if show_photo:
        img_base64 = get_image_base64(st.session_state.profile_photo)
        if img_base64:
            photo_html = f'''
            <img src="{img_base64}" 
                 style="width: 115px; height: 115px; border-radius: 50%; 
                        border: 3px solid {theme_color}; object-fit: cover;">
            '''
        else:
            initial = (name[0] if name else "A").upper()
            photo_html = f'''
            <div style="width: 115px; height: 115px; border-radius: 50%;
                        background: {theme_color}; color: white;
                        display: flex; align-items: center; justify-content: center;
                        font-size: 2.6rem; font-weight: 600;">
                {initial}
            </div>
            '''

    # Build the header using a table (most reliable for both preview & PDF)
    resume_body = f"""
    <div class="resume-box">
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 10px;">
            <tr>
                <td style="vertical-align: top; padding-right: 20px;">
                    <div class="resume-name">{name or "Your Name"}</div>
                    <div class="resume-contact">{contact_line}</div>
                    {"<div class='resume-links'>" + links_line + "</div>" if links_line else ""}
                </td>
                <td style="width: 130px; vertical-align: top; text-align: right;">
                    {photo_html if show_photo else ""}
                </td>
            </tr>
        </table>
    """

    if career_objective:
        resume_body += f"""
        <div class="resume-section-title">Professional Summary</div>
        <p>{career_objective}</p>
        """

    if st.session_state.experiences:
        resume_body += '<div class="resume-section-title">Work Experience</div>'
        for exp in st.session_state.experiences:
            if not exp.get("job_title") and not exp.get("company"):
                continue

            start = exp["start_date"].strftime("%b %Y") if exp.get("start_date") else ""
            end = "Present" if exp.get("is_present") else (
                exp["end_date"].strftime("%b %Y") if exp.get("end_date") else "")
            date_range = f"{start} – {end}" if start or end else ""

            resume_body += f"""
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 4px;">
                <tr>
                    <td style="vertical-align: top;">
                        <span class="job-title">{exp.get('job_title', '')}</span>
                    </td>
                    <td style="vertical-align: top; text-align: right; white-space: nowrap; width: 140px;">
                        <span class="dates">{date_range}</span>
                    </td>
                </tr>
                <tr>
                    <td colspan="2" style="padding-bottom: 2px;">
                        <span class="company">{exp.get('company', '')}</span>
                    </td>
                </tr>
            </table>
            {text_to_bullet_list(exp.get('description', ''))}
            """

    if st.session_state.educations:
        resume_body += '<div class="resume-section-title">Education</div>'
        for edu in st.session_state.educations:
            if not edu.get("degree") and not edu.get("institution"):
                continue

            gpa_text = f" | GPA: {edu['gpa']}" if edu.get("gpa") else ""

            resume_body += f"""
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 6px;">
                <tr>
                    <td style="vertical-align: top;">
                        <span class="job-title">{edu.get('degree', '')}</span>
                    </td>
                    <td style="vertical-align: top; text-align: right; white-space: nowrap; width: 80px;">
                        <span class="dates">{edu.get('graduation_year', '')}</span>
                    </td>
                </tr>
                <tr>
                    <td colspan="2">
                        <span class="company">{edu.get('institution', '')}{gpa_text}</span>
                    </td>
                </tr>
            </table>
            """

    if all_skills:
        resume_body += '<div class="resume-section-title">Skills</div>'
        skills_text = ", ".join(all_skills)
        resume_body += f'<div class="skills-text">{skills_text}</div>'

    if st.session_state.projects:
        resume_body += '<div class="resume-section-title">Projects</div>'
        for proj in st.session_state.projects:
            if not proj.get("title"):
                continue
            link_html = f' – <a href="{proj["link"]}" target="_blank">View Project</a>' if proj.get("link") else ""
            resume_body += f"""
            <div style="margin-bottom: 1rem;">
                <span class="job-title">{proj.get('title', '')}</span>{link_html}
                {text_to_bullet_list(proj.get('description', ''))}
            </div>
            """

    if st.session_state.certifications:
        resume_body += '<div class="resume-section-title">Certifications</div>'
        for cert in st.session_state.certifications:
            if not cert.get("name"):
                continue
            date_str = cert["date"].strftime("%b %Y") if cert.get("date") else ""
            resume_body += f"""
            <div style="margin-bottom: 0.5rem;">
                <strong>{cert.get('name', '')}</strong> – {cert.get('issuer', '')}
                <span class="dates">{date_str}</span>
            </div>
            """

    if any(a.strip() for a in st.session_state.achievements):
        resume_body += '<div class="resume-section-title">Achievements</div><ul>'
        for ach in st.session_state.achievements:
            if ach.strip():
                resume_body += f"<li>{ach}</li>"
        resume_body += '</ul>'

    resume_body += "</div>"

    # ---------- Full HTML ----------
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: '{selected_font}', 'Segoe UI', Arial, sans-serif;
                margin: 0;
                padding: 0;
                background: #f4f4f4;
            }}
            .resume-box {{
            max - width: 820px;
            margin: 0 auto;
            background:  # ffffff;
            padding: 40px 45px;
           box-shadow: 0 4px 18px rgba(0, 0, 0, 0.12);
           border-radius: 10px;
           color:  # 222;
           line-height: 1.5;
           font-family: '{selected_font}', 'Segoe UI', Arial, sans-serif;}}
            .resume-name {{
                font-size: 26px;
                font-weight: 700;
                color: {theme_color};
                margin-bottom: 4px;
            }}
            .resume-contact {{
                font-size: 13.5px;
                color: #444;
                margin-bottom: 3px;
            }}
            .resume-links {{
                font-size: 13.5px;
                margin-bottom: 18px;
            }}
            .resume-links a {{
                color: {theme_color};
                text-decoration: none;
                margin-right: 8px;
            }}
            .resume-section-title {{
                font-size: 15.5px;
                font-weight: 600;
                color: {theme_color};
                border-bottom: 2px solid {theme_color};
                margin-top: 22px;
                margin-bottom: 10px;
                padding-bottom: 3px;
            }}
            .job-title {{ font-weight: 600; font-size: 14.5px; }}
            .company {{ font-style: italic; color: #555; }}
            .dates {{ float: right; color: #666; font-size: 13px; }}
            .skill-tag {{
                display: inline-block;
                background: {theme_color}18;
                color: {theme_color};
                padding: 3px 11px;
                border-radius: 14px;
                margin: 3px;
                font-size: 12.5px;
                border: 1px solid {theme_color}40;
            }}
            a {{ color: {theme_color}; text-decoration: none; }}
            ul {{ margin: 6px 0 10px 18px; padding: 0; }}
            li {{ margin-bottom: 4px; }}
        </style>
    </head>
    <body>
        {resume_body}
    </body>
    </html>
    """

    # ---------- PREVIEW ----------


    components.html(
        full_html,
        height=1100,  # Adjust if needed
        scrolling=True
    )

    st.divider()

    # ---------- DOWNLOAD BUTTONS ----------
    pdf_bytes = create_pdf(full_html)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.download_button(
            label="📥 Download as HTML",
            data=full_html,
            file_name=f"Resume_{name.replace(' ', '_') if name else 'My_Resume'}.html",
            mime="text/html",
            use_container_width=True
        )

    with col2:
        if pdf_bytes:
            st.download_button(
                label="📄 Download as PDF",
                data=pdf_bytes,
                file_name=f"Resume_{name.replace(' ', '_') if name else 'My_Resume'}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.error("PDF generation failed")