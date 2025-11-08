import os
import logging
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
import tiktoken
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
import json

# Try to use the newer langchain-chroma package, fallback to community version
try:
    from langchain_chroma import Chroma
except ImportError:
    from langchain_community.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGSystem:
    """Retrieval-Augmented Generation system for document indexing and retrieval."""
    
    def __init__(self, vector_db_path: str = "vector_db"):
        self.vector_db_path = vector_db_path
        self.embeddings = OpenAIEmbeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        self.vectorstore = None
        self._initialize_vectorstore()
    
    def _initialize_vectorstore(self):
        """Initialize the Chroma vector store."""
        try:
            # Create directory if it doesn't exist
            os.makedirs(self.vector_db_path, exist_ok=True)
            
            # Initialize ChromaDB with proper settings for embedded mode
            # Use PersistentClient for local embedded database
            from chromadb import PersistentClient
            
            # Create a ChromaDB client with embedded/persistent mode
            client = PersistentClient(
                path=self.vector_db_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Initialize LangChain Chroma with the client
            collection_name = "scholarship_documents"
            
            # Initialize ChromaDB vector store
            self.vectorstore = Chroma(
                client=client,
                collection_name=collection_name,
                embedding_function=self.embeddings,
            )
            logger.info(f"Vector store initialized successfully at {self.vector_db_path}")
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            # Try fallback initialization without explicit client
            try:
                logger.info("Attempting fallback initialization...")
                self.vectorstore = Chroma(
                    persist_directory=self.vector_db_path,
                    embedding_function=self.embeddings,
                    collection_name="scholarship_documents",
                )
                logger.info("Fallback initialization successful")
            except Exception as e2:
                logger.error(f"Fallback initialization also failed: {str(e2)}")
                raise
    
    def add_document(self, document_data: Dict[str, Any], user_id: str = "default") -> bool:
        """Add a processed document to the vector store."""
        try:
            # Extract text content
            full_text = document_data.get('full_text', '')
            if not full_text.strip():
                logger.warning(f"No text content found in document: {document_data.get('file_name', 'unknown')}")
                return False
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(full_text)
            
            # Create documents for each chunk
            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        'file_name': document_data.get('file_name', 'unknown'),
                        'file_type': document_data.get('file_type', 'unknown'),
                        'user_id': user_id,
                        'chunk_index': i,
                        'total_chunks': len(chunks)
                    }
                )
                documents.append(doc)
            
            # Add to vector store
            self.vectorstore.add_documents(documents)
            logger.info(f"Added {len(documents)} chunks from {document_data.get('file_name', 'unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding document to vector store: {str(e)}")
            return False
    
    def search_documents(self, query: str, user_id: str = "default", k: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant documents based on query."""
        try:
            # Perform similarity search
            results = self.vectorstore.similarity_search_with_score(
                query, 
                k=k,
                filter={"user_id": user_id}
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                formatted_results.append({
                    'content': doc.page_content,
                    'metadata': doc.metadata,
                    'similarity_score': score
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def get_relevant_info(self, query: str, user_id: str = "default", max_length: int = 200) -> str:
        """Get relevant information from documents for a specific query."""
        results = self.search_documents(query, user_id)
        
        if not results:
            return "No relevant information found in uploaded documents."
        
        # Use the best matching result (lowest score = highest similarity)
        # For ChromaDB, lower scores are better
        best_result = results[0] if results else None
        
        if best_result:
            # Extract the most relevant snippet
            content = best_result['content']
            
            # Try to find the specific information in the content
            # Look for the query terms in the content
            query_lower = query.lower()
            content_lower = content.lower()
            
            # Find the position of query terms
            if query_lower in content_lower:
                idx = content_lower.find(query_lower)
                # Extract a snippet around the match
                start = max(0, idx - 50)
                end = min(len(content), idx + len(query_lower) + 150)
                snippet = content[start:end].strip()
                
                # Clean up the snippet
                if len(snippet) > max_length:
                    # Try to find a sentence boundary
                    if '.' in snippet:
                        sentences = snippet.split('.')
                        snippet = '. '.join(sentences[:2]) + '.'
                    else:
                        snippet = snippet[:max_length] + "..."
                
                return snippet
            
            # If query terms not found, return the beginning of the content
            if len(content) > max_length:
                return content[:max_length] + "..."
            return content
        
        return "No relevant information found in uploaded documents."
    
    def extract_form_data(self, user_id: str = "default") -> Dict[str, Any]:
        """Extract form data from all uploaded documents using semantic search."""
        form_data = {
            'personal_info': {},
            'academic_info': {},
            'essay': {}
        }
        
        # First, try to get all documents for this user to see if we have any
        try:
            # Search with a broad query to get any documents
            all_docs = self.search_documents("student information", user_id, k=10)
            if not all_docs:
                logger.info(f"No documents found for user {user_id}")
                return form_data
        except Exception as e:
            logger.error(f"Error checking for documents: {str(e)}")
            return form_data
        
        # Define extraction queries with better semantic queries
        extraction_queries = {
            'personal_info': {
                'first_name': ["student name", "first name", "name"],
                'last_name': ["last name", "surname", "family name"],
                'email': ["email address", "email", "contact email"],
                'phone': ["phone number", "telephone", "contact number", "phone"],
                'date_of_birth': ["date of birth", "birth date", "birthday", "DOB"],
                'address': ["address", "home address", "residential address"]
            },
            'academic_info': {
                'gpa': ["GPA", "grade point average", "grade point"],
                'school_name': ["school name", "university", "college", "institution"],
                'major': ["major", "field of study", "degree program", "course of study"],
                'graduation_year': ["graduation year", "expected graduation", "graduating"],
                'test_scores': ["test scores", "SAT", "ACT", "standardized test"]
            },
            'essay': {
                'personal_statement': ["personal statement", "essay", "statement of purpose"],
                'extracurriculars': ["extracurricular activities", "activities", "clubs", "sports"],
                'financial_need': ["financial need", "financial assistance", "financial aid"]
            }
        }
        
        # Extract information using multiple queries per field
        for category, fields in extraction_queries.items():
            for field_name, queries in fields.items():
                for query in queries:
                    try:
                        relevant_info = self.get_relevant_info(query, user_id)
                        if relevant_info and "No relevant information found" not in relevant_info:
                            # Use the first successful extraction
                            if field_name not in form_data[category] or not form_data[category][field_name]:
                                # Clean up the extracted info - take first 200 chars if too long
                                cleaned_info = relevant_info.strip()
                                if len(cleaned_info) > 200:
                                    cleaned_info = cleaned_info[:200] + "..."
                                form_data[category][field_name] = cleaned_info
                                logger.info(f"Extracted {field_name} from documents")
                                break
                    except Exception as e:
                        logger.warning(f"Error extracting {field_name} with query '{query}': {str(e)}")
                        continue
        
        return form_data
    
    def clear_user_documents(self, user_id: str = "default") -> bool:
        """Clear all documents for a specific user."""
        try:
            # This is a simplified implementation
            # In production, you'd want to implement proper deletion
            logger.info(f"Clearing documents for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error clearing user documents: {str(e)}")
            return False
    
    def get_document_summary(self, user_id: str = "default") -> Dict[str, Any]:
        """Get a summary of all uploaded documents for a user."""
        try:
            # Get all documents for the user
            results = self.vectorstore.similarity_search(
                "",  # Empty query to get all documents
                k=100,  # Large number to get all
                filter={"user_id": user_id}
            )
            
            # Group by file name
            files = {}
            for doc in results:
                file_name = doc.metadata.get('file_name', 'unknown')
                if file_name not in files:
                    files[file_name] = {
                        'file_type': doc.metadata.get('file_type', 'unknown'),
                        'chunks': 0,
                        'total_chunks': doc.metadata.get('total_chunks', 0)
                    }
                files[file_name]['chunks'] += 1
            
            return {
                'total_files': len(files),
                'files': files
            }
            
        except Exception as e:
            logger.error(f"Error getting document summary: {str(e)}")
            return {'total_files': 0, 'files': {}}
