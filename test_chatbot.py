#!/usr/bin/env python3
"""Test script to verify chatbot functionality with document processing."""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from document_processor import DocumentProcessor
from rag_system import RAGSystem
from conversational_engine import ConversationalEngine

def test_document_processing_and_chat():
    """Test document processing and chatbot interaction."""
    print("=" * 60)
    print("Testing Chatbot with Document Processing")
    print("=" * 60)
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️ Warning: OPENAI_API_KEY not set. Some tests may fail.")
        print("   Set it with: export OPENAI_API_KEY=your_key_here")
        print()
    
    # Initialize components
    print("\n1. Initializing components...")
    try:
        processor = DocumentProcessor()
        print("   ✅ DocumentProcessor initialized")
        
        rag = RAGSystem()
        print("   ✅ RAGSystem initialized")
        
        engine = ConversationalEngine(rag_system=rag)
        print("   ✅ ConversationalEngine initialized")
    except Exception as e:
        print(f"   ❌ Error initializing components: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test document processing
    print("\n2. Processing sample transcript...")
    transcript_path = "demo_documents/sample_transcript.txt"
    
    if not os.path.exists(transcript_path):
        print(f"   ⚠️ Sample transcript not found at {transcript_path}")
        return False
    
    try:
        doc_data = processor.process_document(transcript_path)
        print(f"   ✅ Document processed: {doc_data['file_name']}")
        print(f"      Type: {doc_data['file_type']}")
        print(f"      Full text length: {len(doc_data.get('full_text', ''))} characters")
        
        # Add to RAG system
        user_id = "test_user"
        success = rag.add_document(doc_data, user_id)
        if success:
            print(f"   ✅ Document added to RAG system")
        else:
            print(f"   ❌ Failed to add document to RAG system")
            return False
    except Exception as e:
        print(f"   ❌ Error processing document: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test RAG extraction
    print("\n3. Testing RAG extraction from documents...")
    try:
        rag_info = rag.extract_form_data(user_id)
        print(f"   ✅ RAG extraction completed")
        
        # Display extracted information
        extracted_count = 0
        for category, fields in rag_info.items():
            if fields:
                print(f"\n   📋 {category.replace('_', ' ').title()}:")
                for field_name, value in fields.items():
                    print(f"      • {field_name}: {value[:100]}{'...' if len(value) > 100 else ''}")
                    extracted_count += 1
        
        if extracted_count == 0:
            print("   ⚠️ No information extracted from documents")
            print("      This might be normal if the document doesn't contain the expected fields")
        else:
            print(f"\n   ✅ Extracted {extracted_count} field(s) from documents")
    except Exception as e:
        print(f"   ❌ Error extracting from RAG: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test chatbot interaction
    print("\n4. Testing chatbot conversations...")
    test_messages = [
        "Hi, I want to apply for the scholarship",
        "What information do you have about me?",
        "My name is John Smith",
        "What's my email address?",
        "I have a 3.8 GPA"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n   Test {i}: {message}")
        try:
            response = engine.process_message(message, user_id)
            print(f"   Response: {response[:200]}{'...' if len(response) > 200 else ''}")
            
            # Check form data
            form_data = engine.get_form_data()
            if form_data:
                print(f"   Form data collected: {len(form_data)} categories")
        except Exception as e:
            print(f"   ❌ Error processing message: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Final form data check
    print("\n5. Final form data check...")
    try:
        form_data = engine.get_form_data()
        if form_data:
            print("   ✅ Form data collected:")
            for category, fields in form_data.items():
                if fields:
                    print(f"      {category}: {len(fields)} fields")
        else:
            print("   ⚠️ No form data collected")
    except Exception as e:
        print(f"   ❌ Error getting form data: {e}")
    
    print("\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_document_processing_and_chat()
    sys.exit(0 if success else 1)



