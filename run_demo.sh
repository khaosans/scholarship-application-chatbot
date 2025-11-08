#!/bin/bash

# RAG-Based Scholarship Application Chatbot Demo
# This script sets up and runs the demo application

echo "🎓 RAG-Based Scholarship Application Chatbot Demo"
echo "=================================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first:"
    echo "   python3 -m venv venv"
    echo "   source venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check for OpenAI API key
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY not set."
    echo "   Please set your OpenAI API key:"
    echo "   export OPENAI_API_KEY=your_key_here"
    echo ""
    echo "   Or create a .env file with:"
    echo "   OPENAI_API_KEY=your_key_here"
    echo ""
    read -p "Do you want to continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Run the Streamlit app
echo "🚀 Starting the demo application..."
echo "   The app will open in your browser at http://localhost:8501"
echo "   Press Ctrl+C to stop the application"
echo ""

streamlit run app.py




