#!/usr/bin/env python3
"""
Test script for the RAG-based Scholarship Application Chatbot Demo
This script tests the core functionality without requiring the Streamlit UI
"""

import os
import sys
import tempfile
from pathlib import Path
import json

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from document_processor import DocumentProcessor
from rag_system import RAGSystem
from conversational_engine import ConversationalEngine
from validation import FormValidator

def test_document_processing():
    """Test document processing functionality."""
    print("🧪 Testing Document Processing...")
    
    processor = DocumentProcessor()
    
    # Test with sample transcript
    transcript_path = "demo_documents/sample_transcript.txt"
    if os.path.exists(transcript_path):
        try:
            doc_data = processor.process_document(transcript_path)
            print(f"✅ Processed transcript: {doc_data['file_name']}")
            print(f"   - File type: {doc_data['file_type']}")
            print(f"   - Content length: {len(doc_data['full_text'])} characters")
            
            # Test information extraction
            extracted_info = processor.extract_scholarship_info(doc_data)
            print(f"   - Extracted info: {extracted_info}")
            
        except Exception as e:
            print(f"❌ Error processing transcript: {e}")
    else:
        print("⚠️ Sample transcript not found, skipping test")
    
    # Test with sample essay
    essay_path = "demo_documents/sample_essay.txt"
    if os.path.exists(essay_path):
        try:
            doc_data = processor.process_document(essay_path)
            print(f"✅ Processed essay: {doc_data['file_name']}")
            print(f"   - File type: {doc_data['file_type']}")
            print(f"   - Content length: {len(doc_data['full_text'])} characters")
            
        except Exception as e:
            print(f"❌ Error processing essay: {e}")
    else:
        print("⚠️ Sample essay not found, skipping test")

def test_rag_system():
    """Test RAG system functionality."""
    print("\n🧪 Testing RAG System...")
    
    try:
        rag = RAGSystem()
        print("✅ RAG system initialized")
        
        # Test with sample documents
        processor = DocumentProcessor()
        
        # Process and add transcript
        transcript_path = "demo_documents/sample_transcript.txt"
        if os.path.exists(transcript_path):
            doc_data = processor.process_document(transcript_path)
            success = rag.add_document(doc_data, "test_user")
            if success:
                print("✅ Added transcript to vector store")
            else:
                print("❌ Failed to add transcript to vector store")
        
        # Test search functionality
        search_queries = [
            "What is the student's GPA?",
            "What school does the student attend?",
            "What is the student's name?",
            "What is the student's email?"
        ]
        
        for query in search_queries:
            results = rag.search_documents(query, "test_user", k=3)
            print(f"   - Query: '{query}' -> {len(results)} results")
            if results:
                print(f"     Top result: {results[0]['content'][:100]}...")
        
        # Test form data extraction
        form_data = rag.extract_form_data("test_user")
        print(f"✅ Extracted form data: {len(form_data)} categories")
        for category, fields in form_data.items():
            print(f"   - {category}: {len(fields)} fields")
        
    except Exception as e:
        print(f"❌ Error testing RAG system: {e}")

def test_conversational_engine():
    """Test conversational engine functionality."""
    print("\n🧪 Testing Conversational Engine...")
    
    try:
        # Initialize without RAG system for basic testing
        engine = ConversationalEngine()
        
        # Test conversation flow
        test_messages = [
            "Hi, I want to apply for the scholarship",
            "My name is John Smith",
            "My email is john@email.com",
            "I have a 3.8 GPA",
            "I'm studying Computer Science at University of Michigan"
        ]
        
        for message in test_messages:
            response = engine.process_message(message, "test_user")
            print(f"   User: {message}")
            print(f"   Bot: {response[:100]}...")
            print()
        
        # Check form data
        form_data = engine.get_form_data()
        print(f"✅ Form data collected: {len(form_data)} categories")
        for category, fields in form_data.items():
            print(f"   - {category}: {fields}")
        
    except Exception as e:
        print(f"❌ Error testing conversational engine: {e}")

def test_validation():
    """Test validation functionality."""
    print("\n🧪 Testing Validation System...")
    
    try:
        validator = FormValidator()
        
        # Test individual field validation
        test_cases = [
            ("email", "john@email.com", True),
            ("email", "invalid-email", False),
            ("phone", "(555) 123-4567", True),
            ("phone", "123", False),
            ("gpa", "3.8", True),
            ("gpa", "5.0", False),
            ("first_name", "John", True),
            ("first_name", "J", False),
        ]
        
        for field, value, expected_valid in test_cases:
            is_valid, message = validator.validate_field(field, value)
            status = "✅" if is_valid == expected_valid else "❌"
            print(f"   {status} {field}: '{value}' -> {is_valid} ({message})")
        
        # Test form data validation
        sample_form_data = {
            "personal_info": {
                "first_name": "John",
                "last_name": "Smith",
                "email": "john@email.com",
                "phone": "(555) 123-4567"
            },
            "academic_info": {
                "gpa": 3.8,
                "school_name": "University of Michigan"
            }
        }
        
        validation_summary = validator.get_validation_summary(sample_form_data)
        print(f"✅ Form validation: {validation_summary['is_valid']}")
        print(f"   - Completion: {validation_summary['completion_percentage']:.1f}%")
        print(f"   - Errors: {validation_summary['total_errors']}")
        
    except Exception as e:
        print(f"❌ Error testing validation: {e}")

def test_integration():
    """Test integrated workflow."""
    print("\n🧪 Testing Integrated Workflow...")
    
    try:
        # Initialize all components
        processor = DocumentProcessor()
        rag = RAGSystem()
        engine = ConversationalEngine(rag)
        validator = FormValidator()
        
        # Process sample documents
        transcript_path = "demo_documents/sample_transcript.txt"
        if os.path.exists(transcript_path):
            doc_data = processor.process_document(transcript_path)
            rag.add_document(doc_data, "integration_test")
            print("✅ Processed and indexed transcript")
        
        # Simulate conversation with document context
        messages = [
            "Hi, I want to apply for the scholarship",
            "I've uploaded my transcript",
            "What information do you have about me?"
        ]
        
        for message in messages:
            response = engine.process_message(message, "integration_test")
            print(f"   User: {message}")
            print(f"   Bot: {response[:150]}...")
            print()
        
        # Check final form data
        form_data = engine.get_form_data()
        validation_summary = validator.get_validation_summary(form_data)
        
        print(f"✅ Integration test completed")
        print(f"   - Form data: {len(form_data)} categories")
        print(f"   - Validation: {validation_summary['is_valid']}")
        print(f"   - Completion: {validation_summary['completion_percentage']:.1f}%")
        
    except Exception as e:
        print(f"❌ Error in integration test: {e}")

def main():
    """Run all tests."""
    print("🚀 Starting RAG-Based Scholarship Chatbot Demo Tests\n")
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️ Warning: OPENAI_API_KEY not set. Some tests may fail.")
        print("   Set it with: export OPENAI_API_KEY=your_key_here")
        print()
    
    # Run tests
    test_document_processing()
    test_rag_system()
    test_conversational_engine()
    test_validation()
    test_integration()
    
    print("\n🎉 All tests completed!")
    print("\nTo run the full demo:")
    print("1. Set your OpenAI API key: export OPENAI_API_KEY=your_key_here")
    print("2. Run: streamlit run app.py")
    print("3. Open: http://localhost:8501")

if __name__ == "__main__":
    main()




