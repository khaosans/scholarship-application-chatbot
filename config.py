import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Application Configuration
UPLOAD_FOLDER = "uploads"
VECTOR_DB_PATH = "vector_db"
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.jpg', '.jpeg', '.png'}

# Form Schema for Scholarship Application
SCHOLARSHIP_FORM_SCHEMA = {
    "personal_info": {
        "first_name": {"type": "string", "required": True, "description": "Student's first name"},
        "last_name": {"type": "string", "required": True, "description": "Student's last name"},
        "email": {"type": "email", "required": True, "description": "Student's email address"},
        "phone": {"type": "phone", "required": True, "description": "Student's phone number"},
        "date_of_birth": {"type": "date", "required": True, "description": "Student's date of birth"},
        "address": {"type": "string", "required": True, "description": "Student's home address"},
    },
    "academic_info": {
        "gpa": {"type": "float", "required": True, "description": "Current GPA (0.0-4.0 scale)"},
        "school_name": {"type": "string", "required": True, "description": "Name of current school"},
        "graduation_year": {"type": "integer", "required": True, "description": "Expected graduation year"},
        "major": {"type": "string", "required": True, "description": "Field of study or intended major"},
        "test_scores": {"type": "object", "required": False, "description": "SAT/ACT scores if available"},
    },
    "essay": {
        "personal_statement": {"type": "text", "required": True, "description": "Personal statement (250-500 words)"},
        "extracurriculars": {"type": "text", "required": True, "description": "Extracurricular activities and achievements"},
        "financial_need": {"type": "text", "required": False, "description": "Statement of financial need (if applicable)"},
    }
}




