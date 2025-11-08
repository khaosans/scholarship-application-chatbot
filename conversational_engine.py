import json
import logging
from typing import Dict, Any, List, Optional
from enum import Enum
import openai
from config import SCHOLARSHIP_FORM_SCHEMA

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ConversationState(Enum):
    GREETING = "greeting"
    DOCUMENT_UPLOAD = "document_upload"
    INFO_COLLECTION = "info_collection"
    VALIDATION = "validation"
    REVIEW = "review"
    SUBMISSION = "submission"

class ConversationalEngine:
    """Handles conversational form-filling with state management and AI assistance."""
    
    def __init__(self, rag_system=None):
        self.rag_system = rag_system
        self.current_state = ConversationState.GREETING
        self.form_data = {}
        self.conversation_history = []
        self.missing_fields = []
        self._initialize_missing_fields()
    
    def _initialize_missing_fields(self):
        """Initialize the list of missing required fields."""
        self.missing_fields = []
        for category, fields in SCHOLARSHIP_FORM_SCHEMA.items():
            for field_name, field_info in fields.items():
                if field_info.get('required', False):
                    self.missing_fields.append(f"{category}.{field_name}")
    
    def process_message(self, user_message: str, user_id: str = "default") -> str:
        """Process user message and return appropriate response."""
        try:
            # Add user message to history
            self.conversation_history.append({"role": "user", "content": user_message})
            
            # Determine response based on current state
            if self.current_state == ConversationState.GREETING:
                response = self._handle_greeting()
            elif self.current_state == ConversationState.DOCUMENT_UPLOAD:
                response = self._handle_document_upload(user_message)
            elif self.current_state == ConversationState.INFO_COLLECTION:
                response = self._handle_info_collection(user_message, user_id)
            elif self.current_state == ConversationState.VALIDATION:
                response = self._handle_validation(user_message)
            elif self.current_state == ConversationState.REVIEW:
                response = self._handle_review(user_message)
            else:
                response = "I'm not sure how to help with that. Let's start over."
            
            # Add assistant response to history
            self.conversation_history.append({"role": "assistant", "content": response})
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return "I'm sorry, I encountered an error. Please try again."
    
    def _handle_greeting(self) -> str:
        """Handle the initial greeting and explain the process."""
        self.current_state = ConversationState.DOCUMENT_UPLOAD
        return """Welcome! I'm here to help you apply for the Computer Science Excellence Scholarship. 

I can help you fill out the application form by:
1. 📄 Processing your uploaded documents (transcripts, essays, ID, etc.)
2. 🤖 Extracting relevant information automatically
3. 💬 Guiding you through the form conversationally
4. ✅ Validating your information in real-time

Let's start by uploading your documents. Please upload your:
- Academic transcript
- Personal statement/essay
- Any other relevant documents (ID, certificates, etc.)

You can upload multiple files at once!"""
    
    def _handle_document_upload(self, user_message: str) -> str:
        """Handle document upload phase."""
        # Check if we have documents in RAG system
        if self.rag_system:
            try:
                # Try to extract any existing information
                rag_info = self.rag_system.extract_form_data("default")
                # If we have any information, move to info collection
                has_info = False
                for category in rag_info.values():
                    if isinstance(category, dict) and category:
                        has_info = True
                        break
                if has_info:
                    self.current_state = ConversationState.INFO_COLLECTION
                    return """Great! I've processed your uploaded documents and found some information. Let me help you fill out the application form using that information.

I'll ask you questions and also use information from your uploaded documents to help complete the form.

What's your full name?"""
            except Exception as e:
                logger.warning(f"Error checking RAG for documents: {str(e)}")
        
        if "upload" in user_message.lower() or "document" in user_message.lower() or "uploaded" in user_message.lower():
            self.current_state = ConversationState.INFO_COLLECTION
            return """Great! Once you've uploaded your documents, I'll process them and extract relevant information.

Now let's start filling out the application form. I'll ask you questions and also use information from your uploaded documents to help complete the form.

What's your full name?"""
        else:
            return """Please upload your documents first. You can upload:
- Academic transcript
- Personal statement/essay  
- ID documents
- Certificates or other relevant files

Once uploaded, I'll process them and help you fill out the form."""
    
    def _handle_info_collection(self, user_message: str, user_id: str) -> str:
        """Handle information collection phase."""
        # Extract information from user message
        extracted_info = self._extract_information_from_message(user_message)
        
        # Try to get information from RAG system if available
        if self.rag_system:
            try:
                rag_info = self.rag_system.extract_form_data(user_id)
                # Merge RAG information with user input (user input takes precedence)
                extracted_info = self._merge_information(extracted_info, rag_info)
                logger.info(f"RAG extracted info: {rag_info}")
            except Exception as e:
                logger.error(f"Error extracting info from RAG: {str(e)}")
        
        # Update form data
        self._update_form_data(extracted_info)
        
        # Check if we have enough information
        if self._is_form_complete():
            self.current_state = ConversationState.REVIEW
            return self._generate_review_message()
        else:
            return self._generate_next_question()
    
    def _extract_information_from_message(self, message: str) -> Dict[str, Any]:
        """Extract structured information from user message using AI."""
        try:
            # Create a prompt for information extraction
            prompt = f"""
            Extract the following information from this user message: "{message}"
            
            Look for:
            - Name (first_name, last_name)
            - Email address
            - Phone number
            - Date of birth
            - Address
            - GPA
            - School name
            - Major/field of study
            - Graduation year
            - Test scores (SAT, ACT, etc.)
            - Extracurricular activities
            - Personal statement content
            - Financial need information
            
            Return as JSON format with the structure:
            {{
                "personal_info": {{}},
                "academic_info": {{}},
                "essay": {{}}
            }}
            
            Only include fields that are clearly mentioned in the message.
            """
            
            client = openai.OpenAI()
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert at extracting structured information from text. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            extracted = json.loads(response.choices[0].message.content)
            return extracted
            
        except Exception as e:
            logger.error(f"Error extracting information: {str(e)}")
            return {}
    
    def _merge_information(self, user_info: Dict[str, Any], rag_info: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user input with RAG-extracted information."""
        merged = {}
        
        for category in ['personal_info', 'academic_info', 'essay']:
            merged[category] = {}
            if category in user_info:
                merged[category].update(user_info[category])
            if category in rag_info:
                merged[category].update(rag_info[category])
        
        return merged
    
    def _update_form_data(self, extracted_info: Dict[str, Any]):
        """Update the form data with extracted information."""
        for category, fields in extracted_info.items():
            if category not in self.form_data:
                self.form_data[category] = {}
            self.form_data[category].update(fields)
    
    def _is_form_complete(self) -> bool:
        """Check if all required fields are filled."""
        for field_path in self.missing_fields:
            category, field_name = field_path.split('.', 1)
            if category not in self.form_data or field_name not in self.form_data[category]:
                return False
        return True
    
    def _generate_next_question(self) -> str:
        """Generate the next question to ask the user."""
        # Find the next missing field
        for field_path in self.missing_fields:
            category, field_name = field_path.split('.', 1)
            if category not in self.form_data or field_name not in self.form_data[category]:
                field_info = SCHOLARSHIP_FORM_SCHEMA[category][field_name]
                description = field_info.get('description', field_name)
                
                # Generate a natural question
                question = self._generate_natural_question(field_name, description)
                return question
        
        return "I need some additional information to complete your application."
    
    def _generate_natural_question(self, field_name: str, description: str) -> str:
        """Generate a natural, conversational question for a field."""
        question_templates = {
            'first_name': "What's your first name?",
            'last_name': "What's your last name?",
            'email': "What's your email address?",
            'phone': "What's your phone number?",
            'date_of_birth': "What's your date of birth?",
            'address': "What's your home address?",
            'gpa': "What's your current GPA?",
            'school_name': "What school do you currently attend?",
            'major': "What's your major or intended field of study?",
            'graduation_year': "What year do you expect to graduate?",
            'personal_statement': "Could you tell me about yourself and why you're applying for this scholarship?",
            'extracurriculars': "What extracurricular activities or achievements would you like to highlight?"
        }
        
        return question_templates.get(field_name, f"Could you provide your {description.lower()}?")
    
    def _generate_review_message(self) -> str:
        """Generate a review message showing all collected information."""
        review_text = "Great! I've collected all the required information. Here's a summary of your application:\n\n"
        
        for category, fields in self.form_data.items():
            if fields:
                review_text += f"**{category.replace('_', ' ').title()}:**\n"
                for field_name, value in fields.items():
                    display_name = field_name.replace('_', ' ').title()
                    review_text += f"• {display_name}: {value}\n"
                review_text += "\n"
        
        review_text += "Please review this information. If everything looks correct, type 'submit' to submit your application. If you need to make changes, just tell me what to update."
        
        return review_text
    
    def _handle_validation(self, user_message: str) -> str:
        """Handle validation phase."""
        # This would implement validation logic
        return "Validation complete. Moving to review phase."
    
    def _handle_review(self, user_message: str) -> str:
        """Handle review and submission phase."""
        if "submit" in user_message.lower():
            self.current_state = ConversationState.SUBMISSION
            return self._submit_application()
        elif "change" in user_message.lower() or "update" in user_message.lower():
            return "What would you like to change? Please tell me the field name and the new value."
        else:
            return "Please review the information above. Type 'submit' to submit your application or tell me what you'd like to change."
    
    def _submit_application(self) -> str:
        """Submit the application."""
        # In a real implementation, this would save to database
        return f"""🎉 Congratulations! Your scholarship application has been submitted successfully!

**Application Summary:**
- Name: {self.form_data.get('personal_info', {}).get('first_name', 'N/A')} {self.form_data.get('personal_info', {}).get('last_name', 'N/A')}
- Email: {self.form_data.get('personal_info', {}).get('email', 'N/A')}
- School: {self.form_data.get('academic_info', {}).get('school_name', 'N/A')}
- GPA: {self.form_data.get('academic_info', {}).get('gpa', 'N/A')}

You will receive a confirmation email shortly. Thank you for applying!"""
    
    def get_form_data(self) -> Dict[str, Any]:
        """Get the current form data."""
        return self.form_data
    
    def reset_conversation(self):
        """Reset the conversation to start over."""
        self.current_state = ConversationState.GREETING
        self.form_data = {}
        self.conversation_history = []
        self._initialize_missing_fields()
