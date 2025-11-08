# 🎓 RAG-Based Scholarship Application Chatbot

A demonstration of an AI-powered chatbot that uses Retrieval-Augmented Generation (RAG) to help students fill out scholarship applications through natural conversation and document processing.

## ✨ Features

- **📄 Document Processing**: Upload and process PDFs, Word docs, images, and text files
- **🤖 Intelligent Information Extraction**: Automatically extract names, emails, GPA, and other relevant data
- **💬 Conversational Interface**: Natural language form-filling with context awareness
- **✅ Real-time Validation**: Instant validation with helpful error messages
- **🔍 RAG System**: Vector-based document retrieval for accurate information extraction
- **📊 Progress Tracking**: Visual progress indicators and form completion status

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Installation

1. **Clone or download this repository**
   ```bash
   cd /Users/Sour/ChatbotDemo
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key**
   ```bash
   export OPENAI_API_KEY=your_openai_api_key_here
   ```
   
   Or create a `.env` file:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to `http://localhost:8501`

## 🎯 How to Use the Demo

### 1. Upload Documents
- Use the sidebar to upload your documents (transcript, essay, resume, etc.)
- The system will automatically process and extract relevant information

### 2. Start a Conversation
- Type natural messages like:
  - "Hi, I want to apply for the scholarship"
  - "My name is John Smith and my email is john@email.com"
  - "I have a 3.8 GPA from University of Michigan"

### 3. Let the AI Guide You
- The chatbot will ask questions to fill out the form
- It will use information from your uploaded documents
- Real-time validation ensures data accuracy

### 4. Review and Submit
- Review all collected information
- Make corrections if needed
- Export your data or submit the application

## 📁 Project Structure

```
ChatbotDemo/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration and form schema
├── document_processor.py       # Document processing and text extraction
├── rag_system.py              # RAG system with vector embeddings
├── conversational_engine.py   # Conversational AI and state management
├── validation.py              # Form validation and error handling
├── requirements.txt           # Python dependencies
├── demo_documents/            # Sample documents for testing
│   ├── sample_transcript.txt
│   ├── sample_essay.txt
│   └── sample_resume.txt
└── README.md                  # This file
```

## 🔧 Technical Architecture

### Document Processing Pipeline
1. **File Upload**: Support for PDF, DOCX, TXT, JPG, PNG files
2. **Text Extraction**: OCR for images, parsing for documents
3. **Information Extraction**: AI-powered extraction of relevant data
4. **Vector Embeddings**: Convert text to embeddings for semantic search

### RAG System
- **Vector Database**: ChromaDB for storing document embeddings
- **Semantic Search**: Find relevant information using natural language queries
- **Context Retrieval**: Retrieve relevant document chunks for form filling

### Conversational Engine
- **State Management**: Track conversation flow and form completion
- **Intent Recognition**: Understand user messages and extract information
- **Form Mapping**: Map extracted data to form fields
- **Natural Language Generation**: Generate human-like responses

### Validation System
- **Format Validation**: Email, phone, date, GPA validation
- **Content Validation**: Required fields, length constraints
- **Cross-field Validation**: Consistency checks across form fields

## 🎨 Demo Scenarios

### Scenario 1: Complete Application with Documents
1. Upload `sample_transcript.txt` and `sample_essay.txt`
2. Start conversation: "Hi, I want to apply for the scholarship"
3. Watch as the AI extracts information and guides you through the form

### Scenario 2: Manual Information Entry
1. Start without uploading documents
2. Provide information conversationally:
   - "My name is Jane Doe"
   - "I'm studying Computer Science at Stanford"
   - "My GPA is 3.9"
3. See real-time validation in action

### Scenario 3: Mixed Approach
1. Upload some documents
2. Provide additional information through chat
3. See how the system combines both sources

## 🛠️ Customization

### Adding New Form Fields
Edit `config.py` to add new fields to the scholarship form schema:

```python
SCHOLARSHIP_FORM_SCHEMA = {
    "new_category": {
        "new_field": {
            "type": "string",
            "required": True,
            "description": "Description of the field"
        }
    }
}
```

### Adding New Document Types
Extend `document_processor.py` to support new file formats:

```python
def _process_new_format(self, file_path: Path) -> Dict[str, Any]:
    # Implementation for new file format
    pass
```

### Customizing Validation Rules
Modify `validation.py` to add new validation rules:

```python
def _validate_custom_field(self, value: Any) -> Tuple[bool, str]:
    # Custom validation logic
    pass
```

## 🔍 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your API key is set correctly
   - Check that you have sufficient credits

2. **Document Processing Fails**
   - Verify file format is supported
   - Check file size (max 100MB)
   - Ensure file is not corrupted

3. **Vector Database Issues**
   - Delete `vector_db` folder to reset
   - Check disk space availability

4. **Memory Issues**
   - Reduce chunk size in `rag_system.py`
   - Process fewer documents at once

### Debug Mode
Enable debug logging by modifying the logging level in each Python file:

```python
logging.basicConfig(level=logging.DEBUG)
```

## 📚 Dependencies

- **Streamlit**: Web application framework
- **OpenAI**: Language model API
- **LangChain**: RAG orchestration
- **ChromaDB**: Vector database
- **PyPDF2**: PDF processing
- **python-docx**: Word document processing
- **Pillow**: Image processing
- **pytesseract**: OCR for images

## 🤝 Contributing

This is a demonstration project. Feel free to:
- Fork and modify for your needs
- Add new features and document types
- Improve the conversational interface
- Enhance validation rules

## 📄 License

This project is for demonstration purposes. Please ensure you comply with OpenAI's usage policies and any applicable terms of service.

## 🎯 Future Enhancements

- Multi-language support
- Voice interface integration
- Advanced document analysis
- Integration with scholarship databases
- Mobile app version
- Real-time collaboration features

---

**Note**: This is a demonstration system. For production use, consider additional security measures, error handling, and scalability improvements.




