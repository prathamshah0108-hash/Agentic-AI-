import json
import streamlit as st
import google.generativeai as genai
from google.generativeai.types import generation_types

def init_gemini() -> bool:
    """Initialize the Gemini client securely from st.secrets or session state."""
    api_key = ""
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
    elif "gemini_api_key" in st.session_state:
        api_key = st.session_state["gemini_api_key"]
        
    if not api_key:
        return False
        
    genai.configure(api_key=api_key)
    return True

def fallback_template_engine(job_title: str, skills: str, company: str) -> str:
    """A simplistic fallback template when the API throws a 429 Quota Error."""
    return f"""
Dear Hiring Manager at {company},

I am writing to express my interest in the {job_title} position. With a strong background in {skills}, I am confident in my ability to contribute effectively to your team.

I have attached my resume for your review. I look forward to the possibility of discussing this exciting opportunity with you.

Sincerely,
[Your Name]
"""

def parse_resume(resume_text: str) -> dict:
    """Extracts role, skills, and experience_level from resume text using Gemini, returning structured JSON."""
    if not init_gemini():
        return {"error": "API Key missing"}

    prompt = f"""
    Analyze the following resume text and extract the candidate's primary role, top skills (comma-separated), and general experience level (e.g., Junior, Mid-Level, Senior).
    Return ONLY a valid JSON object with the keys "role", "skills", and "experience_level". Do not include any other text or formatting.

    Resume Text:
    {resume_text}
    """
    
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(response_mime_type="application/json")
        )
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}

def discover_jobs(role: str, location: str = "Remote") -> list:
    """Simulates job discovery by generating 3 mock job opportunities based on the role."""
    if not init_gemini():
        return []

    prompt = f"""
    Generate exactly 3 mock job opportunities for a "{role}" looking for "{location}" work.
    Return ONLY a valid JSON array of objects. Each object must have the keys "company" and "title".
    Do not include any other text or formatting.
    """
    
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(
            prompt,
             generation_config=genai.GenerationConfig(response_mime_type="application/json")
        )
        return json.loads(response.text)
    except Exception as e:
        # Fallback simulated jobs
        return [
            {"company": "Tech Corp Alpha", "title": f"Senior {role}"},
            {"company": "Innovate Solutions", "title": f"{role} Specialist"},
            {"company": "Global Systems Inc.", "title": f"Lead {role}"}
        ]

def generate_cover_letter(job_title: str, company: str, candidate_skills: str, candidate_experience: str) -> str:
    """Generates a hyper-personalized cover letter."""
    if not init_gemini():
        return fallback_template_engine(job_title, candidate_skills, company)

    prompt = f"""
    Write a tailored, professional cover letter for the position of "{job_title}" at "{company}".
    The candidate has the following skills: "{candidate_skills}" and is at a "{candidate_experience}" level.
    Keep it concise, engaging, and highlight how those specific skills apply to the role.
    Do not include placeholders for addresses; just the salutation, body, and sign-off.
    """
    
    try:
        model = genai.GenerativeModel('gemini-1.5-pro') # Using pro for better writing quality
        response = model.generate_content(prompt)
        return response.text
    except generation_types.StopCandidateException:
        return fallback_template_engine(job_title, candidate_skills, company)
    except Exception as e:
         if "429" in str(e):
             st.session_state.api_fallbacks += 1
             return fallback_template_engine(job_title, candidate_skills, company)
         return f"Error generating cover letter: {str(e)}"

def generate_interview_prep(role: str, skills: str) -> str:
    """Generates 10 tailored interview questions based on the role and skills."""
    if not init_gemini():
        return "Unable to generate interview prep. API Key missing."

    prompt = f"""
    Generate exactly 10 highly tailored interview preparation questions for a "{role}" role.
    Focus on these relevant skills: "{skills}".
    Format the output as a clean numbered list.
    """
    
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
         return f"Error generating interview prep: {str(e)}"
