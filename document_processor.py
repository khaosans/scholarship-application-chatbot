import os
import logging
from typing import List, Dict, Any
from pathlib import Path
import PyPDF2
from docx import Document
from PIL import Image
import pytesseract
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Handles document processing and text extraction for various file types."""
    
    def __init__(self):
        self.supported_extensions = {'.pdf', '.docx', '.txt', '.jpg', '.jpeg', '.png'}
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        """Process a single document and extract text content."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        
        if file_extension not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        try:
            if file_extension == '.pdf':
                return self._process_pdf(file_path)
            elif file_extension == '.docx':
                return self._process_docx(file_path)
            elif file_extension == '.txt':
                return self._process_txt(file_path)
            elif file_extension in ['.jpg', '.jpeg', '.png']:
                return self._process_image(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
                
        except Exception as e:
            logger.error(f"Error processing {file_path}: {str(e)}")
            raise
    
    def _process_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from PDF files."""
        text_content = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append({
                            'page': page_num + 1,
                            'text': page_text.strip()
                        })
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                    continue
        
        return {
            'file_type': 'pdf',
            'file_name': file_path.name,
            'total_pages': len(text_content),
            'content': text_content,
            'full_text': '\n\n'.join([page['text'] for page in text_content])
        }
    
    def _process_docx(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from DOCX files."""
        doc = Document(file_path)
        paragraphs = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        
        return {
            'file_type': 'docx',
            'file_name': file_path.name,
            'total_paragraphs': len(paragraphs),
            'content': paragraphs,
            'full_text': '\n\n'.join(paragraphs)
        }
    
    def _process_txt(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from TXT files."""
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        return {
            'file_type': 'txt',
            'file_name': file_path.name,
            'content': [content],
            'full_text': content
        }
    
    def _process_image(self, file_path: Path) -> Dict[str, Any]:
        """Extract text from image files using OCR."""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            
            return {
                'file_type': 'image',
                'file_name': file_path.name,
                'content': [text.strip()],
                'full_text': text.strip()
            }
        except Exception as e:
            logger.error(f"OCR processing failed for {file_path}: {str(e)}")
            return {
                'file_type': 'image',
                'file_name': file_path.name,
                'content': [],
                'full_text': ""
            }
    
    def extract_scholarship_info(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract scholarship-relevant information from processed document."""
        text = document_data.get('full_text', '').lower()
        extracted_info = {}
        
        # Extract GPA
        gpa_patterns = [
            r'gpa[:\s]*(\d+\.?\d*)',
            r'grade point average[:\s]*(\d+\.?\d*)',
            r'(\d+\.\d+)\s*(?:gpa|grade point average)'
        ]
        
        for pattern in gpa_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    gpa = float(match.group(1))
                    if 0.0 <= gpa <= 4.0:
                        extracted_info['gpa'] = gpa
                        break
                except ValueError:
                    continue
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            extracted_info['email'] = email_match.group(0)
        
        # Extract phone number
        phone_patterns = [
            r'\(?(\d{3})\)?[-.\s]?(\d{3})[-.\s]?(\d{4})',
            r'(\d{3})[-.\s]?(\d{3})[-.\s]?(\d{4})'
        ]
        
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                phone = f"({match.group(1)}) {match.group(2)}-{match.group(3)}"
                extracted_info['phone'] = phone
                break
        
        # Extract name (simple pattern)
        name_pattern = r'(?:name|student)[:\s]*([A-Za-z\s]+?)(?:\n|,|$)'
        name_match = re.search(name_pattern, text, re.IGNORECASE)
        if name_match:
            name = name_match.group(1).strip()
            if len(name.split()) >= 2:  # At least first and last name
                name_parts = name.split()
                extracted_info['first_name'] = name_parts[0]
                extracted_info['last_name'] = ' '.join(name_parts[1:])
        
        # Extract school name
        school_patterns = [
            r'(?:university|college|school)[:\s]*([A-Za-z\s&]+?)(?:\n|,|$)',
            r'([A-Za-z\s&]+(?:university|college|school))'
        ]
        
        for pattern in school_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                school = match.group(1).strip()
                if len(school) > 3:  # Avoid very short matches
                    extracted_info['school_name'] = school
                    break
        
        return extracted_info




