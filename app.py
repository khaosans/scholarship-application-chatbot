import streamlit as st
import os
import tempfile
from pathlib import Path
import json
from typing import Dict, Any, List
import logging
from datetime import datetime
import time

# Import our custom modules
from document_processor import DocumentProcessor
from rag_system import RAGSystem
from conversational_engine import ConversationalEngine, ConversationState
from validation import FormValidator
from config import SCHOLARSHIP_FORM_SCHEMA, UPLOAD_FOLDER, SUPPORTED_EXTENSIONS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Scholarship Application Chatbot",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'conversation_engine' not in st.session_state:
    st.session_state.conversation_engine = None
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = None
if 'document_processor' not in st.session_state:
    st.session_state.document_processor = None
if 'validator' not in st.session_state:
    st.session_state.validator = None
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'form_data' not in st.session_state:
    st.session_state.form_data = {}
if 'user_id' not in st.session_state:
    st.session_state.user_id = "demo_user"
if 'show_typing_indicator' not in st.session_state:
    st.session_state.show_typing_indicator = False
if 'last_message_time' not in st.session_state:
    st.session_state.last_message_time = {}

def inject_custom_css():
    """Inject custom CSS for modern UI/UX."""
    css = """
    <style>
    /* Design System Variables */
    :root {
        --primary-color: #6366f1;
        --primary-dark: #4f46e5;
        --secondary-color: #8b5cf6;
        --success-color: #10b981;
        --warning-color: #f59e0b;
        --error-color: #ef4444;
        --bg-primary: #ffffff;
        --bg-secondary: #f9fafb;
        --bg-tertiary: #f3f4f6;
        --text-primary: #111827;
        --text-secondary: #6b7280;
        --border-color: #e5e7eb;
        --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
        --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        --radius: 12px;
        --radius-sm: 8px;
    }
    
    body {
        background: radial-gradient(circle at top, #eef2ff, #f8fafc 55%, #ffffff 100%);
        color: var(--text-primary);
        font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    /* Main Container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
        background: var(--bg-primary);
        border-radius: var(--radius);
        border: 1px solid rgba(99, 102, 241, 0.08);
        box-shadow: var(--shadow-md);
        margin-top: 2rem;
        margin-bottom: 2rem;
    }

    .section-header {
        padding-bottom: 1rem;
        margin-bottom: 1.5rem;
        border-bottom: 1px solid var(--border-color);
    }

    .section-header h1, .section-header h2 {
        margin-bottom: 0.35rem;
        color: var(--text-primary);
    }

    .section-header p {
        margin: 0;
        color: var(--text-secondary);
        font-size: 0.95rem;
    }

    .section-header.section-header--sub {
        border-bottom: none;
        padding-bottom: 0;
        margin-top: 0;
        margin-bottom: 1.5rem;
    }

    .section-header.section-header--sub h2 {
        margin-bottom: 0.35rem;
    }

    .metric-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
        gap: 1rem;
        margin-bottom: 2rem;
    }

    .metric-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(139, 92, 246, 0.05));
        border: 1px solid rgba(99, 102, 241, 0.12);
        border-radius: var(--radius);
        padding: 1rem 1.25rem;
        display: flex;
        flex-direction: column;
        gap: 0.35rem;
        box-shadow: var(--shadow-sm);
    }

    .metric-card .metric-icon {
        font-size: 1.35rem;
    }

    .metric-card .metric-value {
        font-size: 1.85rem;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.2;
    }

    .metric-card .metric-label {
        font-size: 0.95rem;
        font-weight: 500;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .metric-card .metric-hint {
        font-size: 0.8rem;
        color: var(--text-secondary);
    }

    .chat-panel {
        background: var(--bg-primary);
        border-radius: var(--radius);
        border: 1px solid var(--border-color);
        box-shadow: var(--shadow-md);
        padding: 2rem;
    }

    .chat-panel > .element-container:last-child {
        margin-bottom: 0;
    }

    .chat-input-container {
        background: var(--bg-secondary);
        border-radius: var(--radius);
        border: 1px solid var(--border-color);
        padding: 1rem 1.25rem;
        margin-top: 1.25rem;
        box-shadow: var(--shadow-sm);
    }

    .chat-input-container form {
        margin-bottom: 0;
    }

    .chat-actions {
        margin-top: 1.5rem;
    }

    .chat-actions .stHorizontalBlock {
        gap: 1rem;
    }

    .chat-actions .stButton > button {
        width: 100%;
    }
    
    /* Chat Message Bubbles */
    .chat-message {
        display: flex;
        margin-bottom: 1.5rem;
        animation: fadeIn 0.3s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .chat-message.user {
        justify-content: flex-end;
    }
    
    .chat-message.assistant {
        justify-content: flex-start;
    }
    
    .message-bubble {
        max-width: 70%;
        padding: 1rem 1.25rem;
        border-radius: var(--radius);
        box-shadow: var(--shadow-sm);
        position: relative;
        word-wrap: break-word;
    }
    
    .message-bubble.user {
        background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 100%);
        color: white;
        border-bottom-right-radius: 4px;
    }
    
    .message-bubble.assistant {
        background: var(--bg-secondary);
        color: var(--text-primary);
        border: 1px solid var(--border-color);
        border-bottom-left-radius: 4px;
    }
    
    .message-content {
        margin: 0;
        line-height: 1.6;
        font-size: 0.95rem;
    }
    
    .message-time {
        font-size: 0.75rem;
        opacity: 0.7;
        margin-top: 0.5rem;
        display: block;
    }
    
    .message-bubble.user .message-time {
        color: rgba(255, 255, 255, 0.8);
    }
    
    .message-bubble.assistant .message-time {
        color: var(--text-secondary);
    }
    
    /* Chat Container */
    .chat-container {
        max-height: 60vh;
        min-height: 340px;
        overflow-y: auto;
        padding: 1.5rem;
        background: var(--bg-secondary);
        border-radius: var(--radius);
        border: 1px solid var(--border-color);
        margin-bottom: 1.5rem;
        scroll-behavior: smooth;
    }
    
    /* Improve accessibility for chat container */
    .chat-container:focus-within {
        outline: 2px solid var(--primary-color);
        outline-offset: 2px;
    }
    
    .chat-container::-webkit-scrollbar {
        width: 8px;
    }
    
    .chat-container::-webkit-scrollbar-track {
        background: var(--bg-tertiary);
        border-radius: 4px;
    }
    
    .chat-container::-webkit-scrollbar-thumb {
        background: var(--text-secondary);
        border-radius: 4px;
    }
    
    .chat-container::-webkit-scrollbar-thumb:hover {
        background: var(--text-primary);
    }
    
    /* Typing Indicator */
    .typing-indicator {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding: 1rem 1.25rem;
        background: var(--bg-secondary);
        border-radius: var(--radius);
        border: 1px solid var(--border-color);
        max-width: 70px;
        margin-bottom: 1.5rem;
    }
    
    .typing-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--text-secondary);
        animation: typing 1.4s infinite;
    }
    
    .typing-dot:nth-child(2) {
        animation-delay: 0.2s;
    }
    
    .typing-dot:nth-child(3) {
        animation-delay: 0.4s;
    }
    
    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
        30% { transform: translateY(-10px); opacity: 1; }
    }
    
    /* Form Data Cards */
    .form-card {
        background: var(--bg-primary);
        border: 1px solid var(--border-color);
        border-radius: var(--radius);
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
        transition: all 0.2s ease;
    }
    
    .form-card:hover {
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }
    
    .form-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 2px solid var(--border-color);
    }
    
    .form-card-title {
        font-weight: 600;
        font-size: 1.1rem;
        color: var(--text-primary);
        margin: 0;
    }
    
    .form-card-body {
        display: grid;
        gap: 0.75rem;
    }
    
    .form-field {
        display: flex;
        justify-content: space-between;
        align-items: start;
        padding: 0.75rem;
        background: var(--bg-secondary);
        border-radius: var(--radius-sm);
    }
    
    .form-field-label {
        font-weight: 500;
        color: var(--text-secondary);
        font-size: 0.875rem;
        min-width: 140px;
    }
    
    .form-field-value {
        color: var(--text-primary);
        text-align: right;
        flex: 1;
        word-break: break-word;
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .status-complete {
        background: #d1fae5;
        color: #065f46;
    }
    
    .status-pending {
        background: #fef3c7;
        color: #92400e;
    }
    
    .status-error {
        background: #fee2e2;
        color: #991b1b;
    }
    
    /* Progress Bar */
    .progress-container {
        margin: 1rem 0;
    }
    
    .progress-bar-wrapper {
        background: var(--bg-tertiary);
        border-radius: 9999px;
        height: 10px;
        overflow: hidden;
        position: relative;
    }
    
    .progress-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--primary-color) 0%, var(--secondary-color) 100%);
        border-radius: 9999px;
        transition: width 0.3s ease;
        position: relative;
    }
    
    .progress-bar-fill::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    .progress-text {
        display: flex;
        justify-content: space-between;
        margin-top: 0.5rem;
        font-size: 0.875rem;
        color: var(--text-secondary);
    }
    
    /* File Display */
    .file-item {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.75rem;
        background: var(--bg-secondary);
        border-radius: var(--radius-sm);
        margin-bottom: 0.5rem;
        border: 1px solid var(--border-color);
    }
    
    .file-icon {
        font-size: 1.5rem;
        flex-shrink: 0;
    }
    
    .file-info {
        flex: 1;
        min-width: 0;
    }
    
    .file-name {
        font-weight: 500;
        color: var(--text-primary);
        font-size: 0.875rem;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    
    .file-meta {
        font-size: 0.75rem;
        color: var(--text-secondary);
        margin-top: 0.25rem;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: var(--radius-sm);
        transition: all 0.2s ease;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: var(--shadow-md);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input {
        border-radius: var(--radius-sm);
        border: 1px solid var(--border-color);
        transition: all 0.2s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
        outline: none;
    }
    
    .stTextInput > div > div > input:focus-visible {
        outline: 2px solid var(--primary-color);
        outline-offset: 2px;
    }
    
    /* Improve button accessibility */
    .stButton > button:focus-visible {
        outline: 2px solid var(--primary-color);
        outline-offset: 2px;
    }
    
    .stButton > button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: var(--bg-secondary);
    }
    
    /* Toast Notifications */
    .toast {
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--bg-primary);
        border: 1px solid var(--border-color);
        border-radius: var(--radius);
        padding: 1rem 1.5rem;
        box-shadow: var(--shadow-lg);
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
        max-width: 400px;
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    .toast-success {
        border-left: 4px solid var(--success-color);
    }
    
    .toast-error {
        border-left: 4px solid var(--error-color);
    }
    
    .toast-warning {
        border-left: 4px solid var(--warning-color);
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .message-bubble {
            max-width: 85%;
            padding: 0.875rem 1rem;
        }
        
        .chat-container {
            max-height: 55vh;
            min-height: 320px;
            padding: 1rem;
        }

        .metric-grid {
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        }

        .chat-panel {
            padding: 1.5rem;
        }

        .chat-input-container {
            padding: 0.75rem 1rem;
        }
        
        .form-card {
            padding: 1rem;
        }
        
        .form-field {
            flex-direction: column;
            gap: 0.5rem;
        }
        
        .form-field-label {
            min-width: auto;
        }
        
        .form-field-value {
            text-align: left;
        }
        
        .stButton > button {
            font-size: 0.875rem;
            padding: 0.5rem 1rem;
        }
        
        /* Stack action buttons on mobile */
        .element-container:has(button) {
            width: 100%;
        }
    }
    
    @media (max-width: 480px) {
        .message-bubble {
            max-width: 90%;
            padding: 0.75rem 0.875rem;
        }
        
        .chat-container {
            max-height: 50vh;
            min-height: 280px;
            padding: 0.75rem;
        }

        .chat-panel {
            padding: 1.25rem;
        }

        .metric-grid {
            grid-template-columns: 1fr;
        }
        
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    
    /* Loading Spinner Enhancement */
    .stSpinner > div {
        border-color: var(--primary-color) transparent transparent transparent;
    }
    
    /* Accessibility */
    .sr-only {
        position: absolute;
        width: 1px;
        height: 1px;
        padding: 0;
        margin: -1px;
        overflow: hidden;
        clip: rect(0, 0, 0, 0);
        white-space: nowrap;
        border-width: 0;
    }
    
    /* Focus indicators */
    *:focus-visible {
        outline: 2px solid var(--primary-color);
        outline-offset: 2px;
        outline-style: solid;
    }
    
    /* Improve contrast for accessibility */
    .message-bubble.assistant {
        color: var(--text-primary);
        background: var(--bg-secondary);
    }
    
    .form-field-label {
        color: var(--text-secondary);
        font-weight: 500;
    }
    
    /* High contrast mode support */
    @media (prefers-contrast: high) {
        .message-bubble {
            border-width: 2px;
        }
        
        .form-card {
            border-width: 2px;
        }
        
        .status-badge {
            border: 1px solid currentColor;
        }
    }
    
    /* Reduced motion support */
    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def initialize_components():
    """Initialize all components if not already done."""
    if st.session_state.document_processor is None:
        st.session_state.document_processor = DocumentProcessor()
    
    if st.session_state.rag_system is None:
        try:
            st.session_state.rag_system = RAGSystem()
        except Exception as e:
            logger.warning(f"Failed to initialize RAG system: {str(e)}")
            # Don't show error to user - app can work without RAG
            # User can still upload documents and chat, but document extraction won't work
            st.session_state.rag_system = None
            # Optionally clear corrupted vector_db if it exists
            vector_db_path = "vector_db"
            if os.path.exists(vector_db_path) and "tenant" in str(e).lower():
                logger.info("Attempting to reset vector database due to tenant error...")
                try:
                    import shutil
                    shutil.rmtree(vector_db_path)
                    logger.info("Vector database cleared. Will recreate on next initialization.")
                except Exception as cleanup_error:
                    logger.error(f"Could not clear vector database: {cleanup_error}")
    
    if st.session_state.conversation_engine is None:
        st.session_state.conversation_engine = ConversationalEngine(
            rag_system=st.session_state.rag_system
        )
    
    if st.session_state.validator is None:
        st.session_state.validator = FormValidator()

def process_uploaded_files(uploaded_files: List) -> List[Dict[str, Any]]:
    """Process uploaded files and return document data."""
    processed_docs = []
    
    for uploaded_file in uploaded_files:
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_file_path = tmp_file.name
            
            # Process the document
            doc_data = st.session_state.document_processor.process_document(tmp_file_path)
            processed_docs.append(doc_data)
            
            # Add to RAG system if available
            if st.session_state.rag_system:
                st.session_state.rag_system.add_document(doc_data, st.session_state.user_id)
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
            logger.error(f"Error processing file {uploaded_file.name}: {str(e)}")
    
    return processed_docs

def get_file_icon(file_type: str) -> str:
    """Get icon for file type."""
    icons = {
        'pdf': '📄',
        'docx': '📝',
        'doc': '📝',
        'txt': '📃',
        'jpg': '🖼️',
        'jpeg': '🖼️',
        'png': '🖼️',
        'image': '🖼️'
    }
    file_ext = file_type.lower().replace('.', '')
    return icons.get(file_ext, '📎')

def display_chat_message(message: str, is_user: bool = False, timestamp: datetime = None):
    """Display a chat message with styled bubbles."""
    if timestamp is None:
        timestamp = datetime.now()
    
    time_str = timestamp.strftime("%I:%M %p")
    message_class = "user" if is_user else "assistant"
    role = "user" if is_user else "assistant"
    aria_label = f"Message from {role} at {time_str}"
    
    # Escape HTML in message content
    import html as html_module
    escaped_message = html_module.escape(message)
    
    html = f"""
    <div class="chat-message {message_class}" role="article" aria-label="{aria_label}">
        <div class="message-bubble {message_class}" role="group">
            <div class="message-content" role="text">{escaped_message}</div>
            <span class="message-time" aria-label="Time: {time_str}">{time_str}</span>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def display_typing_indicator():
    """Display typing indicator."""
    html = """
    <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def create_progress_bar(percentage: float, label: str = "") -> str:
    """Create a progress bar HTML."""
    html = f"""
    <div class="progress-container">
        <div class="progress-bar-wrapper">
            <div class="progress-bar-fill" style="width: {percentage}%"></div>
        </div>
        {f'<div class="progress-text"><span>{label}</span><span>{percentage:.1f}%</span></div>' if label else ''}
    </div>
    """
    return html

def display_form_card(category: str, fields: Dict[str, Any], validation_summary: Dict[str, Any] = None):
    """Display form data in a card format."""
    category_display = category.replace('_', ' ').title()
    
    # Determine status
    if validation_summary:
        category_errors = validation_summary.get('field_errors', {}).get(category, [])
        if category_errors:
            status_class = "status-error"
            status_text = f"{len(category_errors)} errors"
        else:
            status_class = "status-complete"
            status_text = "Complete"
    else:
        status_class = "status-pending"
        status_text = "Pending"
    
    html = f"""
    <div class="form-card">
        <div class="form-card-header">
            <h3 class="form-card-title">{category_display}</h3>
            <span class="status-badge {status_class}">{status_text}</span>
        </div>
        <div class="form-card-body">
    """
    
    for field_name, value in fields.items():
        display_name = field_name.replace('_', ' ').title()
        # Truncate long values
        display_value = str(value)
        if len(display_value) > 100:
            display_value = display_value[:100] + "..."
        
        html += f"""
            <div class="form-field">
                <span class="form-field-label">{display_name}</span>
                <span class="form-field-value">{display_value}</span>
            </div>
        """
    
    html += """
        </div>
    </div>
    """
    
    st.markdown(html, unsafe_allow_html=True)

def display_file_item(file_name: str, file_type: str, metadata: Dict[str, Any] = None):
    """Display file item with icon and metadata."""
    icon = get_file_icon(file_type)
    meta_text = ""
    
    if metadata:
        if 'total_pages' in metadata:
            meta_text = f"{metadata['total_pages']} pages"
        elif 'total_paragraphs' in metadata:
            meta_text = f"{metadata['total_paragraphs']} paragraphs"
    
    html = f"""
    <div class="file-item">
        <div class="file-icon">{icon}</div>
        <div class="file-info">
            <div class="file-name">{file_name}</div>
            {f'<div class="file-meta">{file_type.upper()} • {meta_text}</div>' if meta_text else f'<div class="file-meta">{file_type.upper()}</div>'}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def render_metric_cards(stats: List[Dict[str, str]]) -> str:
    """Build HTML for quick metric cards."""
    if not stats:
        return ""
    
    html = '<div class="metric-grid">'
    for stat in stats:
        icon = stat.get("icon", "")
        value = stat.get("value", "—")
        label = stat.get("label", "")
        hint = stat.get("hint", "")
        html += f"""
        <div class="metric-card">
            <span class="metric-icon" aria-hidden="true">{icon}</span>
            <span class="metric-value">{value}</span>
            <span class="metric-label">{label}</span>
            {f'<span class="metric-hint">{hint}</span>' if hint else ''}
        </div>
        """
    html += "</div>"
    return html

def display_form_data(validation_summary: Dict[str, Any] = None):
    """Display current form data in a card-based format."""
    if not st.session_state.form_data:
        st.info("No form data collected yet.")
        return
    
    st.subheader("📋 Collected Information")
    
    for category, fields in st.session_state.form_data.items():
        if fields:
            display_form_card(category, fields, validation_summary)

def main():
    """Main application function."""
    # Inject custom CSS
    inject_custom_css()
    
    # Initialize components
    initialize_components()
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        st.error("⚠️ OpenAI API key not found. Please set the OPENAI_API_KEY environment variable.")
        st.markdown("""
        To run this demo:
        1. Get an OpenAI API key from https://platform.openai.com/api-keys
        2. Set it as an environment variable: `export OPENAI_API_KEY=your_key_here`
        3. Or create a `.env` file with: `OPENAI_API_KEY=your_key_here`
        """)
        return
    
    # Pre-compute validation summary and metrics
    validation_summary = None
    if st.session_state.form_data:
        validation_summary = st.session_state.validator.get_validation_summary(st.session_state.form_data)
    
    uploaded_count = len(st.session_state.uploaded_files)
    total_fields = sum(len(fields) for fields in st.session_state.form_data.values())
    completion_percentage = validation_summary['completion_percentage'] if validation_summary else None
    if completion_percentage is not None:
        completion_value = f"{completion_percentage:.0f}%"
        completion_hint = "Great progress so far" if completion_percentage >= 50 else "Keep sharing details"
    else:
        completion_value = "—"
        completion_hint = "Start chatting to capture data"
    
    if validation_summary:
        status_icon = "✅" if validation_summary['is_valid'] else "⚠️"
        status_value = "Ready" if validation_summary['is_valid'] else f"{validation_summary['total_errors']} issue(s)"
        status_hint = "Form passes all checks" if validation_summary['is_valid'] else "Review highlighted fields"
    else:
        status_icon = "💡"
        status_value = "Pending"
        status_hint = "Validation runs after collecting data"
    
    st.markdown(
        '<div class="section-header"><h1>🎓 Scholarship Application Chatbot</h1>'
        '<p>AI-powered form filling and document understanding for scholarship teams.</p></div>',
        unsafe_allow_html=True
    )
    
    metric_cards = [
        {"icon": "📂", "value": str(uploaded_count), "label": "Documents", "hint": "Uploaded this session"},
        {"icon": "📝", "value": str(total_fields), "label": "Fields Captured", "hint": "Extracted from chat & docs"},
        {"icon": "📈", "value": completion_value, "label": "Completion", "hint": completion_hint},
        {"icon": status_icon, "value": status_value, "label": "Validation", "hint": status_hint},
    ]
    st.markdown(render_metric_cards(metric_cards), unsafe_allow_html=True)
    
    # Sidebar for file upload and form data
    with st.sidebar:
        # Document Upload Section
        with st.expander("📁 Document Upload", expanded=True):
            uploaded_files = st.file_uploader(
                "Upload your documents",
                type=['pdf', 'docx', 'txt', 'jpg', 'jpeg', 'png'],
                accept_multiple_files=True,
                help="Upload transcripts, essays, ID documents, etc.",
                label_visibility="collapsed"
            )
            
            if uploaded_files:
                if st.button("Process Documents", type="primary", use_container_width=True):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    total_files = len(uploaded_files)
                    processed_docs = []
                    
                    for i, uploaded_file in enumerate(uploaded_files):
                        status_text.text(f"Processing {uploaded_file.name} ({i+1}/{total_files})...")
                        progress_bar.progress((i + 1) / total_files)
                        
                        try:
                            # Create temporary file
                            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                                tmp_file.write(uploaded_file.getvalue())
                                tmp_file_path = tmp_file.name
                            
                            # Process the document
                            doc_data = st.session_state.document_processor.process_document(tmp_file_path)
                            processed_docs.append(doc_data)
                            
                            # Add to RAG system if available
                            if st.session_state.rag_system:
                                st.session_state.rag_system.add_document(doc_data, st.session_state.user_id)
                            
                            # Clean up temporary file
                            os.unlink(tmp_file_path)
                            
                        except Exception as e:
                            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                            logger.error(f"Error processing file {uploaded_file.name}: {str(e)}")
                    
                    st.session_state.uploaded_files = processed_docs
                    status_text.text(f"✅ Processed {len(processed_docs)} documents!")
                    progress_bar.empty()
                    st.success(f"Successfully processed {len(processed_docs)} document(s)!")
                    time.sleep(1)
                    st.rerun()
        
        # Display uploaded files
        if st.session_state.uploaded_files:
            with st.expander(f"📂 Uploaded Documents ({len(st.session_state.uploaded_files)})", expanded=False):
                for doc in st.session_state.uploaded_files:
                    metadata = {}
                    if 'total_pages' in doc:
                        metadata['total_pages'] = doc['total_pages']
                    elif 'total_paragraphs' in doc:
                        metadata['total_paragraphs'] = doc['total_paragraphs']
                    display_file_item(doc['file_name'], doc['file_type'], metadata)
        
        # Form data display
        with st.expander("📋 Form Data", expanded=bool(st.session_state.form_data)):
            if st.session_state.form_data:
                display_form_data(validation_summary)
            else:
                st.info("No form data collected yet.")
        
        # Validation summary
        if st.session_state.form_data and validation_summary:
            with st.expander("✅ Validation Status", expanded=False):
                completion = validation_summary['completion_percentage']
                st.markdown(create_progress_bar(completion, "Completion"), unsafe_allow_html=True)
                
                if validation_summary['is_valid']:
                    st.success("✅ All fields valid")
                else:
                    st.error(f"❌ {validation_summary['total_errors']} errors found")
                    for category, errors in validation_summary['field_errors'].items():
                        if errors:
                            with st.expander(f"Errors in {category.replace('_', ' ').title()}"):
                                for error in errors:
                                    st.error(error)
    
    st.markdown('<div class="chat-panel">', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-header section-header--sub"><h2>💬 Chat with the Assistant</h2>'
        '<p>Share your story, upload documents, and let the assistant handle the paperwork.</p></div>',
        unsafe_allow_html=True
    )
    
    # Chat container with scrollable area
    chat_container = st.container()
    
    with chat_container:
        st.markdown('<div class="chat-container" id="chat-container" role="log" aria-live="polite">', unsafe_allow_html=True)
        
        # Display chat history with timestamps
        for idx, message in enumerate(st.session_state.chat_history):
            msg_time = message.get('timestamp', datetime.now())
            if isinstance(msg_time, str):
                try:
                    msg_time = datetime.fromisoformat(msg_time)
                except:
                    msg_time = datetime.now()
            
            display_chat_message(message['content'], message['is_user'], msg_time)
        
        # Show welcome message if no history
        if not st.session_state.chat_history:
            welcome_msg = st.session_state.conversation_engine.process_message("", st.session_state.user_id)
            display_chat_message(welcome_msg, False, datetime.now())
            st.session_state.chat_history.append({
                "content": welcome_msg, 
                "is_user": False,
                "timestamp": datetime.now().isoformat()
            })
        
        # Show typing indicator if processing
        if st.session_state.show_typing_indicator:
            display_typing_indicator()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Auto-scroll JavaScript
        scroll_script = """
        <script>
        function scrollToBottom() {
            const container = document.getElementById('chat-container');
            if (container) {
                container.scrollTop = container.scrollHeight;
            }
        }
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', scrollToBottom);
        } else {
            scrollToBottom();
        }
        setTimeout(scrollToBottom, 200);
        window.addEventListener('resize', scrollToBottom);
        </script>
        """
        st.markdown(scroll_script, unsafe_allow_html=True)
    
    st.markdown('<div class="chat-input-container">', unsafe_allow_html=True)
    with st.form("chat_form", clear_on_submit=True):
        col1, col2 = st.columns([5, 1])
        
        with col1:
            user_input = st.text_input(
                "Type your message here...",
                placeholder="Tell me your name, upload documents, or ask questions...",
                key="chat_input",
                label_visibility="collapsed"
            )
        
        with col2:
            send_button = st.form_submit_button("Send", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Handle user input
    if send_button and user_input:
        # Add user message to history with timestamp
        user_msg = {
            "content": user_input,
            "is_user": True,
            "timestamp": datetime.now().isoformat()
        }
        st.session_state.chat_history.append(user_msg)
        
        # Show typing indicator
        st.session_state.show_typing_indicator = True
        
        # Process message with better loading feedback
        status_placeholder = st.empty()
        status_placeholder.info("🤔 Thinking...")
        
        try:
            response = st.session_state.conversation_engine.process_message(
                user_input, 
                st.session_state.user_id
            )
            
            # Hide typing indicator
            st.session_state.show_typing_indicator = False
            status_placeholder.empty()
            
            # Add assistant response to history with timestamp
            assistant_msg = {
                "content": response,
                "is_user": False,
                "timestamp": datetime.now().isoformat()
            }
            st.session_state.chat_history.append(assistant_msg)
            
            # Update form data
            st.session_state.form_data = st.session_state.conversation_engine.get_form_data()
            
        except Exception as e:
            st.session_state.show_typing_indicator = False
            status_placeholder.error(f"❌ Error processing message: {str(e)}")
            logger.error(f"Error processing message: {str(e)}")
        
        # Rerun to update the display
        st.rerun()
    
    # Action buttons
    st.markdown('<div class="chat-actions">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'confirm_reset' not in st.session_state:
            st.session_state.confirm_reset = False
        
        if st.session_state.confirm_reset:
            if st.button("⚠️ Confirm Reset", help="Confirm to clear all data", type="primary", use_container_width=True):
                st.session_state.conversation_engine.reset_conversation()
                st.session_state.chat_history = []
                st.session_state.form_data = {}
                st.session_state.uploaded_files = []
                st.session_state.confirm_reset = False
                st.session_state.show_typing_indicator = False
                st.success("✅ Chat reset successfully!")
                time.sleep(0.5)
                st.rerun()
            if st.button("❌ Cancel", help="Cancel reset", use_container_width=True):
                st.session_state.confirm_reset = False
                st.rerun()
        else:
            if st.button("🔄 Reset Chat", help="Clear all chat history and form data", use_container_width=True):
                st.session_state.confirm_reset = True
                st.warning("⚠️ Click 'Confirm Reset' to clear all chat history and form data.")
                st.rerun()
    
    with col2:
        if st.button("📊 Refresh Form Data", help="Refresh form data from conversation", use_container_width=True):
            st.session_state.form_data = st.session_state.conversation_engine.get_form_data()
            st.success("✅ Form data refreshed!")
            time.sleep(0.5)
            st.rerun()
    
    with col3:
        if st.button("✅ Validate Form", help="Validate all form fields", use_container_width=True):
            if st.session_state.form_data:
                validation_summary = st.session_state.validator.get_validation_summary(st.session_state.form_data)
                if validation_summary['is_valid']:
                    st.success("✅ Form is valid! All fields are correctly filled.")
                else:
                    st.error(f"❌ Found {validation_summary['total_errors']} error(s)")
                    with st.expander("View all errors", expanded=True):
                        for category, errors in validation_summary['field_errors'].items():
                            if errors:
                                st.markdown(f"**{category.replace('_', ' ').title()}:**")
                                for error in errors:
                                    st.error(f"  • {error}")
                        if validation_summary['cross_validation_errors']:
                            st.markdown("**Cross-field Validation:**")
                            for error in validation_summary['cross_validation_errors']:
                                st.warning(f"  • {error}")
            else:
                st.warning("⚠️ No form data to validate. Start a conversation to collect information.")
    
    with col4:
        if st.session_state.form_data:
            json_data = json.dumps(st.session_state.form_data, indent=2)
            st.download_button(
                label="📄 Export Data",
                data=json_data,
                file_name=f"scholarship_application_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                help="Download form data as JSON file",
                use_container_width=True
            )
        else:
            st.button("📄 Export Data", disabled=True, help="No form data to export", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Demo instructions
    with st.expander("📖 How to Use This Demo", expanded=False):
        st.markdown("""
        **Welcome to the Scholarship Application Chatbot Demo!**
        
        This demo showcases a RAG-based form-filling system that can:
        
        1. **📄 Process Documents**: Upload PDFs, Word docs, images, and text files
        2. **🤖 Extract Information**: Automatically extract names, emails, GPA, etc.
        3. **💬 Guide You**: Have a natural conversation to fill out the form
        4. **✅ Validate Data**: Real-time validation with helpful error messages
        
        **Try these sample interactions:**
        - "Hi, I want to apply for the scholarship"
        - "My name is John Smith and my email is john@email.com"
        - "I have a 3.8 GPA from University of Michigan"
        - "I'm studying Computer Science and graduating in 2024"
        
        **Upload sample documents** using the sidebar to see automatic information extraction!
        
        **Tips:**
        - Press Enter to send messages quickly
        - Use the sidebar to track your progress
        - All form data is automatically saved as you chat
        """)

if __name__ == "__main__":
    main()


