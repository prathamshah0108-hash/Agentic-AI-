import streamlit as st
import pandas as pd
from utils import extract_text_from_pdf, send_email, rate_limit_cycle, format_log
from agents import parse_resume, discover_jobs, generate_cover_letter, generate_interview_prep
import time

# --- Layout and config ---
st.set_page_config(page_title="TOPS Agentic Jobs", layout="wide", initial_sidebar_state="expanded")

# --- Inject CSS ---
try:
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except FileNotFoundError:
    st.warning("style.css not found.")

# --- Session State Management ---
if 'jobs_identified' not in st.session_state: st.session_state.jobs_identified = 0
if 'successful_dispatches' not in st.session_state: st.session_state.successful_dispatches = 0
if 'api_fallbacks' not in st.session_state: st.session_state.api_fallbacks = 0
if 'logs' not in st.session_state: st.session_state.logs = []
if 'agent_running' not in st.session_state: st.session_state.agent_running = False

def add_log(msg: str, level="info"):
    """Helper to add styled logs to session state."""
    st.session_state.logs.append(format_log(msg, level))

# --- Application Header ---
st.markdown('<div class="brand-header"><h1>TOPS Technologies: Agentic Job Ecosystem</h1></div>', unsafe_allow_html=True)

# --- Analytics Suite ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Jobs Identified", st.session_state.jobs_identified, help="Simulated mock opportunities.")
with col2:
    st.metric("Successful Dispatches", st.session_state.successful_dispatches, help="Cover letters emailed out.")
with col3:
    st.metric("API Fallbacks/Skips", st.session_state.api_fallbacks, help="Rate limits causing template fallbacks.")

st.markdown("---")

# --- UI Organization: Sidebar for Inputs ---
with st.sidebar:
    st.header("Candidate Profile")
    st.markdown("Upload a resume or define overrides.")
    
    uploaded_pdf = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    manual_role_input = st.text_input("Manual Role Override (Optional)", placeholder="e.g., Senior Data Scientist")
    preferred_location = st.text_input("Preferred Location", value="Remote")
    
    st.markdown("---")
    st.header("Agent Credentials")
    st.markdown("Provide missing credentials (overrides `st.secrets`).")
    
    # Secure Password Inputs
    gemini_key = st.text_input("Gemini API Key", type="password")
    smtp_user = st.text_input("SMTP Email Address", placeholder="candidate@gmail.com")
    smtp_pass = st.text_input("SMTP App Password", type="password")
    target_email = st.text_input("Target Email Address (Testing)", placeholder="hr@company.com")
    
    if st.button("Start Agentic Workflow", type="primary", disabled=st.session_state.agent_running):
        
        # Validation checks
        if not uploaded_pdf:
            st.error("Please upload a resume first.")
        elif not target_email:
            st.error("Please provide a target email to simulate dispatch.")
        else:
            # Set credentials temporarily to session state
            if gemini_key: st.session_state["gemini_api_key"] = gemini_key
            if smtp_user: st.session_state["email_user"] = smtp_user
            if smtp_pass: st.session_state["email_password"] = smtp_pass
            
            st.session_state.agent_running = True
            st.rerun()

# --- Execution Terminal (Below main content) ---
st.subheader("Agent Execution Log")
terminal_container = st.empty()

def render_terminal():
    logs_html = "".join(st.session_state.logs)
    html = f"""
    <div class="execution-logs" id="logContainer">
        {logs_html}
    </div>
    """
    terminal_container.markdown(html, unsafe_allow_html=True)

render_terminal()

# --- Main Logic Loop ---
if st.session_state.agent_running:
    
    # 0. Prep
    st.session_state.logs = [] # clear previous run
    st.session_state.jobs_identified = 0
    st.session_state.successful_dispatches = 0
    st.session_state.api_fallbacks = 0
    
    add_log("Agent Initialized. Starting workflow...", "info")
    render_terminal()
    
    # 1. Parsing
    add_log("Step 1: Extracting constraints from PDF...", "info")
    resume_text = extract_text_from_pdf(uploaded_pdf)
    if not resume_text or "Error" in resume_text:
        add_log(f"Failed to read PDF. {resume_text}", "error")
        st.session_state.agent_running = False
        st.rerun()
        
    add_log("Analyzing resume content via Gemini 1.5 Flash...", "info")
    render_terminal()
    parsed_data = parse_resume(resume_text)
    
    if "error" in parsed_data:
        add_log(f"Gemini API Error (Parsing): {parsed_data['error']}", "error")
        st.session_state.api_fallbacks += 1
        # Fallback dictionary
        parsed_data = {"role": "General Professional", "skills": "communication, teamwork", "experience_level": "Mid-Level"}
        add_log("Using fallback profile extraction due to error.", "warning")
    else:
        add_log("Extraction Successful.", "success")
        
    # Override logic
    active_role = manual_role_input if manual_role_input else parsed_data.get('role', 'Unknown Role')
    active_skills = parsed_data.get('skills', 'General Skills')
    active_exp = parsed_data.get('experience_level', 'Mid-Level')
    
    add_log(f"Profile Locked - Role: [{active_role}] | Experience: [{active_exp}]", "info")
    render_terminal()
    
    # 2. Simulated Discovery
    add_log(f"Step 2: Simulating job discovery for [{active_role}] in [{preferred_location}]...", "info")
    jobs = discover_jobs(active_role, preferred_location)
    
    if not jobs or isinstance(jobs, dict) and "error" in jobs:
        add_log("Discover API Error: Falling back to static mock jobs.", "warning")
        st.session_state.api_fallbacks += 1
        jobs = [
            {"company": "Tech Corp Alpha", "title": f"Senior {active_role}"},
            {"company": "Innovate Solutions", "title": f"{active_role} Specialist"},
            {"company": "Global Systems Inc.", "title": f"Lead {active_role}"}
        ]
        
    st.session_state.jobs_identified = len(jobs)
    add_log(f"Found {len(jobs)} high-value opportunities.", "success")
    render_terminal()
    
    # 3. Dispatch Loop
    add_log("Step 3: Beginning Email Dispatch Loop...", "info")
    render_terminal()
    
    for i, job in enumerate(jobs):
        company = job.get('company', 'Unknown')
        title = job.get('title', 'Unknown Role')
        
        add_log(f"--- Dispatch {i+1}/{len(jobs)}: [ {title} @ {company} ] ---", "info")
        render_terminal()
        
        # 3.1 Cover Letter Generation
        add_log(f"Generating hyper-personalized cover letter via Gemini 1.5 Pro...", "info")
        cover_letter = generate_cover_letter(title, company, active_skills, active_exp)
        
        # 3.2 Dispatch
        add_log(f"Initiating SMTP handshake to target hr @ {company}...", "info")
        render_terminal()
        
        subject = f"Application for {title} - Applicant Portfolio"
        success, msg = send_email(target_email, subject, cover_letter, uploaded_pdf, filename=uploaded_pdf.name)
        
        if success:
            add_log(f"Email Dispatch Successful for {company}.", "success")
            st.session_state.successful_dispatches += 1
        else:
            add_log(f"Email Dispatch Failed: {msg}", "error")
            
        render_terminal()
            
        # 3.3 Rate Limiting
        if i < len(jobs) - 1:
            add_log("Rate limiting: Waiting 20 seconds before next dispatch to respect SMTP limits...", "warning")
            render_terminal()
            rate_limit_cycle(20)
            
    # 4. Post-Process Value
    add_log("Step 4: Generating tailored interview preparation...", "info")
    render_terminal()
    prep_doc = generate_interview_prep(active_role, active_skills)
    
    add_log("Workflow Complete.", "success")
    st.session_state.agent_running = False # reset state
    render_terminal()
    
    st.success("Workflow finished successfully!")
    with st.expander("View Interview Preparation Kit", expanded=True):
        st.markdown(f"### Preparation for: {active_role}")
        st.markdown(prep_doc)
    
    # trigger final re-render to update metrics header
    st.rerun()
