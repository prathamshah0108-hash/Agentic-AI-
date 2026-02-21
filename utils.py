import time
import smtplib
from email.message import EmailMessage
from pypdf import PdfReader
import streamlit as st

def extract_text_from_pdf(pdf_file) -> str:
    """Extracts text from an uploaded PDF file."""
    if pdf_file is None:
        return ""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"

def send_email(to_address: str, subject: str, body: str, attachment_file=None, filename="resume.pdf"):
    """
    Sends an email using standard SMTP.
    Requires 'EMAIL_USER' and 'EMAIL_PASSWORD' in st.secrets to work, or in session_state.
    """
    try:
        # Get credentials prioritizing secrets, then session state
        user = ""
        password = ""
        
        if "EMAIL_USER" in st.secrets:
            user = st.secrets["EMAIL_USER"]
        elif "email_user" in st.session_state:
            user = st.session_state["email_user"]
            
        if "EMAIL_PASSWORD" in st.secrets:
            password = st.secrets["EMAIL_PASSWORD"]
        elif "email_password" in st.session_state:
            password = st.session_state["email_password"]
        
        if not user or not password:
            return False, "Missing SMTP Credentials. Please configure them in sidebar."
            
        # Create message
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = user
        msg['To'] = to_address
        msg.set_content(body)
        
        # Add attachment if any
        if attachment_file:
            attachment_file.seek(0)
            file_data = attachment_file.read()
            # simple octet-stream for resume pdf
            msg.add_attachment(file_data, maintype='application', subtype='pdf', filename=filename)
            
        server = smtplib.SMTP('smtp.gmail.com', 587)  # Gmail as default SMTP server
        server.starttls()
        server.login(user, password)
        server.send_message(msg)
        server.quit()
        return True, "Email sent successfully."
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP Authentication Error: Check your App Password."
    except Exception as e:
        return False, f"SMTP Error: {str(e)}"

def rate_limit_cycle(seconds=20):
    """Implement rate limiting for email outreach to mimic human behavior."""
    time.sleep(seconds)

def format_log(msg: str, level: str = "info") -> str:
    """Returns HTML styled log message for the terminal view."""
    timestamp = time.strftime("%H:%M:%S")
    return f'<div class="terminal-line terminal-{level}">[{timestamp}] {msg}</div>'
