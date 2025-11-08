import re
import logging
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, date
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FormValidator:
    """Handles real-time validation of form inputs and data consistency."""
    
    def __init__(self):
        self.validation_rules = self._initialize_validation_rules()
    
    def _initialize_validation_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize validation rules for different field types."""
        return {
            'email': {
                'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
                'message': 'Please enter a valid email address (e.g., user@example.com)'
            },
            'phone': {
                'pattern': r'^(\+?1?)?[\s.-]?\(?([2-9][0-9]{2})\)?[\s.-]?([2-9][0-9]{2})[\s.-]?([0-9]{4})$',
                'message': 'Please enter a valid phone number (e.g., (555) 123-4567 or 555-123-4567)'
            },
            'gpa': {
                'min': 0.0,
                'max': 4.0,
                'message': 'GPA must be between 0.0 and 4.0'
            },
            'date_of_birth': {
                'max_date': date.today(),
                'min_date': date(1900, 1, 1),
                'message': 'Please enter a valid date of birth'
            },
            'graduation_year': {
                'min': 2020,
                'max': 2030,
                'message': 'Graduation year must be between 2020 and 2030'
            },
            'zip_code': {
                'pattern': r'^\d{5}(-\d{4})?$',
                'message': 'Please enter a valid ZIP code (e.g., 12345 or 12345-6789)'
            }
        }
    
    def validate_field(self, field_name: str, value: Any, field_type: str = None) -> Tuple[bool, str]:
        """Validate a single field value."""
        if not value or (isinstance(value, str) and not value.strip()):
            return False, "This field is required"
        
        # Get validation rules for the field type
        if field_type and field_type in self.validation_rules:
            rules = self.validation_rules[field_type]
            return self._apply_validation_rules(value, rules)
        
        # Field-specific validation
        if field_name in ['first_name', 'last_name']:
            return self._validate_name(value)
        elif field_name == 'email':
            return self._validate_email(value)
        elif field_name == 'phone':
            return self._validate_phone(value)
        elif field_name == 'gpa':
            return self._validate_gpa(value)
        elif field_name == 'date_of_birth':
            return self._validate_date(value)
        elif field_name == 'graduation_year':
            return self._validate_graduation_year(value)
        elif field_name == 'personal_statement':
            return self._validate_essay(value, min_words=250, max_words=500)
        elif field_name == 'extracurriculars':
            return self._validate_essay(value, min_words=50, max_words=300)
        
        return True, "Valid"
    
    def _apply_validation_rules(self, value: Any, rules: Dict[str, Any]) -> Tuple[bool, str]:
        """Apply validation rules to a value."""
        # Pattern validation
        if 'pattern' in rules:
            if not re.match(rules['pattern'], str(value)):
                return False, rules.get('message', 'Invalid format')
        
        # Range validation
        if 'min' in rules or 'max' in rules:
            try:
                num_value = float(value)
                if 'min' in rules and num_value < rules['min']:
                    return False, rules.get('message', f'Value must be at least {rules["min"]}')
                if 'max' in rules and num_value > rules['max']:
                    return False, rules.get('message', f'Value must be at most {rules["max"]}')
            except (ValueError, TypeError):
                return False, "Invalid numeric value"
        
        # Date validation
        if 'min_date' in rules or 'max_date' in rules:
            try:
                if isinstance(value, str):
                    date_value = datetime.strptime(value, '%Y-%m-%d').date()
                elif isinstance(value, date):
                    date_value = value
                else:
                    return False, "Invalid date format"
                
                if 'min_date' in rules and date_value < rules['min_date']:
                    return False, rules.get('message', f'Date must be after {rules["min_date"]}')
                if 'max_date' in rules and date_value > rules['max_date']:
                    return False, rules.get('message', f'Date must be before {rules["max_date"]}')
            except ValueError:
                return False, "Invalid date format"
        
        return True, "Valid"
    
    def _validate_name(self, value: str) -> Tuple[bool, str]:
        """Validate name fields."""
        if not value or not value.strip():
            return False, "Name is required"
        
        if len(value.strip()) < 2:
            return False, "Name must be at least 2 characters long"
        
        if not re.match(r'^[a-zA-Z\s\-\'\.]+$', value.strip()):
            return False, "Name can only contain letters, spaces, hyphens, apostrophes, and periods"
        
        return True, "Valid"
    
    def _validate_email(self, value: str) -> Tuple[bool, str]:
        """Validate email address."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, value.strip()):
            return False, "Please enter a valid email address (e.g., user@example.com)"
        
        return True, "Valid"
    
    def _validate_phone(self, value: str) -> Tuple[bool, str]:
        """Validate phone number."""
        # Remove all non-digit characters for validation
        digits_only = re.sub(r'\D', '', value)
        
        # Check if it's a valid US phone number (10 digits)
        if len(digits_only) == 10:
            return True, "Valid"
        elif len(digits_only) == 11 and digits_only.startswith('1'):
            return True, "Valid"
        else:
            return False, "Please enter a valid 10-digit phone number (e.g., (555) 123-4567)"
    
    def _validate_gpa(self, value: Any) -> Tuple[bool, str]:
        """Validate GPA."""
        try:
            gpa = float(value)
            if 0.0 <= gpa <= 4.0:
                return True, "Valid"
            else:
                return False, "GPA must be between 0.0 and 4.0"
        except (ValueError, TypeError):
            return False, "GPA must be a number between 0.0 and 4.0"
    
    def _validate_date(self, value: Any) -> Tuple[bool, str]:
        """Validate date of birth."""
        try:
            if isinstance(value, str):
                # Try different date formats
                for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%m-%d-%Y']:
                    try:
                        date_value = datetime.strptime(value, fmt).date()
                        break
                    except ValueError:
                        continue
                else:
                    return False, "Please enter date in format MM/DD/YYYY or YYYY-MM-DD"
            elif isinstance(value, date):
                date_value = value
            else:
                return False, "Invalid date format"
            
            # Check if date is reasonable
            today = date.today()
            if date_value > today:
                return False, "Date of birth cannot be in the future"
            
            if date_value < date(1900, 1, 1):
                return False, "Please enter a valid date of birth"
            
            return True, "Valid"
            
        except Exception as e:
            return False, "Please enter a valid date"
    
    def _validate_graduation_year(self, value: Any) -> Tuple[bool, str]:
        """Validate graduation year."""
        try:
            year = int(value)
            current_year = datetime.now().year
            if 2020 <= year <= current_year + 10:
                return True, "Valid"
            else:
                return False, f"Graduation year must be between 2020 and {current_year + 10}"
        except (ValueError, TypeError):
            return False, "Graduation year must be a valid year"
    
    def _validate_essay(self, value: str, min_words: int = 0, max_words: int = 1000) -> Tuple[bool, str]:
        """Validate essay fields."""
        if not value or not value.strip():
            return False, "This field is required"
        
        word_count = len(value.strip().split())
        
        if word_count < min_words:
            return False, f"Please provide at least {min_words} words"
        
        if word_count > max_words:
            return False, f"Please keep it under {max_words} words (currently {word_count})"
        
        return True, "Valid"
    
    def validate_form_data(self, form_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate entire form data and return validation errors."""
        errors = {}
        
        for category, fields in form_data.items():
            if not isinstance(fields, dict):
                continue
                
            category_errors = []
            for field_name, value in fields.items():
                is_valid, error_message = self.validate_field(field_name, value)
                if not is_valid:
                    category_errors.append(f"{field_name}: {error_message}")
            
            if category_errors:
                errors[category] = category_errors
        
        return errors
    
    def cross_validate(self, form_data: Dict[str, Any]) -> List[str]:
        """Perform cross-field validation."""
        errors = []
        
        # Check if graduation year is after birth year
        personal_info = form_data.get('personal_info', {})
        academic_info = form_data.get('academic_info', {})
        
        birth_date = personal_info.get('date_of_birth')
        graduation_year = academic_info.get('graduation_year')
        
        if birth_date and graduation_year:
            try:
                if isinstance(birth_date, str):
                    birth_year = datetime.strptime(birth_date, '%Y-%m-%d').year
                elif isinstance(birth_date, date):
                    birth_year = birth_date.year
                else:
                    birth_year = None
                
                if birth_year and graduation_year:
                    age_at_graduation = graduation_year - birth_year
                    if age_at_graduation < 16 or age_at_graduation > 30:
                        errors.append("Graduation year seems inconsistent with birth date")
            except Exception:
                pass
        
        # Check if email domain matches school (basic check)
        email = personal_info.get('email', '')
        school_name = academic_info.get('school_name', '')
        
        if email and school_name and '@' in email:
            email_domain = email.split('@')[1].lower()
            school_domain = school_name.lower().replace(' ', '').replace('university', '').replace('college', '')
            
            # This is a very basic check - in practice, you'd have a mapping of schools to domains
            if 'edu' not in email_domain and school_name:
                errors.append("Consider using your school email address if available")
        
        return errors
    
    def get_validation_summary(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get a comprehensive validation summary."""
        field_errors = self.validate_form_data(form_data)
        cross_errors = self.cross_validate(form_data)
        
        total_errors = sum(len(errors) for errors in field_errors.values()) + len(cross_errors)
        
        return {
            'is_valid': total_errors == 0,
            'total_errors': total_errors,
            'field_errors': field_errors,
            'cross_validation_errors': cross_errors,
            'completion_percentage': self._calculate_completion_percentage(form_data)
        }
    
    def _calculate_completion_percentage(self, form_data: Dict[str, Any]) -> float:
        """Calculate form completion percentage."""
        total_required_fields = 0
        completed_fields = 0
        
        # Count required fields from schema
        from config import SCHOLARSHIP_FORM_SCHEMA
        for category, fields in SCHOLARSHIP_FORM_SCHEMA.items():
            for field_name, field_info in fields.items():
                if field_info.get('required', False):
                    total_required_fields += 1
                    if (category in form_data and 
                        field_name in form_data[category] and 
                        form_data[category][field_name]):
                        completed_fields += 1
        
        if total_required_fields == 0:
            return 0.0
        
        return (completed_fields / total_required_fields) * 100




