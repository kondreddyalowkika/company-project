#!/usr/bin/env python3
"""
Simple test script for the RAG system components.
Run this to verify the system is working correctly.
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

def test_imports():
    """Test if all modules can be imported."""
    print("Testing imports...")
    
    try:
        from app.config import settings
        print("✓ Config module imported successfully")
        
        from app.utils import load_documents, create_document_chunks
        print("✓ Utils module imported successfully")
        
        from app.retrieval import DocumentRetriever
        print("✓ Retrieval module imported successfully")
        
        from app.generation import AnswerGenerator
        print("✓ Generation module imported successfully")
        
        from app.rag import RAGSystem
        print("✓ RAG module imported successfully")
        
        from app.main import app
        print("✓ Main FastAPI app imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_config():
    """Test configuration loading."""
    print("\nTesting configuration...")
    
    try:
        from app.config import settings
        
        print(f"✓ Groq LLM model: {settings.GROQ_MODEL}")
        print(f"✓ Text embedding model: {settings.TEXT_EMBEDDING_MODEL}")
        print(f"✓ Embedding dimension: {settings.EMBEDDING_DIMENSION}")
        print(f"✓ Vector DB type: {settings.VECTOR_DB_TYPE}")
        print(f"✓ Chunk size: {settings.CHUNK_SIZE}")
        print(f"✓ Documents path: {settings.DOCUMENTS_PATH}")
        print(f"✓ Vector store path: {settings.VECTOR_STORE_PATH}")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration error: {e}")
        return False

def test_document_loading():
    """Test document loading functionality."""
    print("\nTesting document loading...")
    
    try:
        from app.utils import load_documents, create_document_chunks, get_chunk_summary
        
        documents = load_documents("./data/documents")
        
        if documents:
            print(f"✓ Loaded {len(documents)} documents")
            for doc in documents:
                print(f"  - {doc.metadata['filename']} ({len(doc.text)} characters, {doc.metadata['file_type']})")
                if doc.metadata['file_type'] == 'pdf':
                    print(f"    Pages: {doc.metadata['total_pages']}")
            
            # Test chunking
            print("\nTesting document chunking...")
            chunks = create_document_chunks(documents, 1000, 200)
            print(f"✓ Created {len(chunks)} chunks")
            
            # Show chunk summary
            summary = get_chunk_summary(chunks)
            print(f"✓ Chunk Summary: {summary}")
            
        else:
            print("⚠ No documents found in ./data/documents/")
            print("  Please add some .txt or .pdf files to test the system")
        
        return True
        
    except Exception as e:
        print(f"✗ Document loading error: {e}")
        return False

def test_directory_structure():
    """Test if required directories exist."""
    print("\nTesting directory structure...")
    
    required_dirs = [
        "./app",
        "./data",
        "./data/documents",
        "./data/vector_store"
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✓ {dir_path} exists")
        else:
            print(f"✗ {dir_path} missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests."""
    print("RAG System Test Suite")
    print("=" * 50)
    
    tests = [
        test_directory_structure,
        test_imports,
        test_config,
        test_document_loading
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The RAG system is ready to use.")
        print("\nNext steps:")
        print("1. Create a .env file with your GROQ_API_KEY")
        print("2. Add documents to ./data/documents/")
        print("3. Run: python -m uvicorn app.main:app --reload")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
