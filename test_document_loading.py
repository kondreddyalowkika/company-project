#!/usr/bin/env python3
"""
Simple test script to demonstrate document loading and indexing.
This test works without requiring the Groq API key.
"""

import sys
import os
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.utils import load_documents, create_document_chunks
from app.config import settings

def test_document_loading():
    """Test document loading and chunking without API calls."""
    print("📚 Testing Document Loading and Chunking")
    print("=" * 60)
    
    try:
        # Check if documents directory exists
        docs_path = Path(settings.DOCUMENTS_PATH)
        if not docs_path.exists():
            print(f"❌ Documents directory not found: {docs_path}")
            return False
        
        # List available documents
        txt_files = list(docs_path.glob("*.txt"))
        pdf_files = list(docs_path.glob("*.pdf"))
        
        print(f"📁 Documents directory: {docs_path}")
        print(f"📄 Text files found: {len(txt_files)}")
        print(f"📕 PDF files found: {len(pdf_files)}")
        
        if not txt_files and not pdf_files:
            print("❌ No documents found in the documents directory")
            return False
        
        # List all documents
        all_files = txt_files + pdf_files
        print(f"\n📋 Available Documents:")
        for i, file_path in enumerate(all_files, 1):
            print(f"  {i}. {file_path.name}")
        
        # Load documents
        print(f"\n🚀 Loading documents...")
        documents = load_documents(settings.DOCUMENTS_PATH)
        
        if not documents:
            print("❌ No documents loaded")
            return False
        
        print(f"✅ Loaded {len(documents)} documents")
        
        # Show document details
        print(f"\n📊 Document Details:")
        for i, doc in enumerate(documents, 1):
            print(f"  {i}. {doc.metadata['filename']}")
            print(f"     Type: {doc.metadata['file_type']}")
            print(f"     Characters: {doc.metadata['total_chars']:,}")
            print(f"     Lines: {doc.metadata['total_lines']}")
            if doc.metadata['file_type'] == 'pdf':
                print(f"     Pages: {doc.metadata['total_pages']}")
            print()
        
        # Create chunks
        print(f"🔪 Creating document chunks...")
        chunks = create_document_chunks(documents, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
        
        if not chunks:
            print("❌ No chunks created")
            return False
        
        print(f"✅ Created {len(chunks)} chunks")
        
        # Show chunk details
        print(f"\n📊 Chunk Details:")
        for i, chunk in enumerate(chunks[:5], 1):  # Show first 5 chunks
            metadata = chunk['metadata']
            print(f"  {i}. {metadata.get('filename', 'Unknown')}")
            print(f"     Chunk ID: {metadata.get('chunk_id', 0)}")
            print(f"     Characters: {metadata.get('chunk_chars', 0)}")
            print(f"     Lines: {metadata.get('chunk_lines', 0)}")
            print(f"     Complete Section: {metadata.get('is_complete_section', False)}")
            if metadata.get('file_type') == 'pdf':
                print(f"     Estimated Page: {metadata.get('estimated_page', 'N/A')}")
            print()
        
        # Show chunk summary
        print(f"📈 Chunk Summary:")
        print(f"  - Total chunks: {len(chunks)}")
        
        # Count by file type
        file_types = {}
        for chunk in chunks:
            file_type = chunk['metadata'].get('file_type', 'unknown')
            file_types[file_type] = file_types.get(file_type, 0) + 1
        
        for file_type, count in file_types.items():
            print(f"  - {file_type.upper()} chunks: {count}")
        
        # Count complete sections
        complete_sections = sum(1 for chunk in chunks if chunk['metadata'].get('is_complete_section', False))
        print(f"  - Complete sections: {complete_sections}")
        print(f"  - Partial sections: {len(chunks) - complete_sections}")
        
        # Average chunk size
        avg_chars = sum(chunk['metadata'].get('chunk_chars', 0) for chunk in chunks) / len(chunks)
        print(f"  - Average chunk size: {avg_chars:.1f} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during document loading test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sample_queries_simulation():
    """Simulate query processing to show what would happen with real queries."""
    print("\n\n🔍 Simulating Query Processing")
    print("=" * 60)
    
    try:
        # Load documents and chunks
        documents = load_documents(settings.DOCUMENTS_PATH)
        if not documents:
            print("❌ No documents loaded")
            return False
        
        chunks = create_document_chunks(documents, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
        if not chunks:
            print("❌ No chunks created")
            return False
        
        # Simulate queries
        test_queries = [
            "What does the report say about data privacy?",
            "Summarize the findings from the financial section.",
            "What are the key AI technologies mentioned?",
            "What are the main security protocols described?",
            "What is the revenue growth in Q3 2024?"
        ]
        
        print(f"📝 Simulating {len(test_queries)} test queries...")
        print(f"📊 Available chunks: {len(chunks)}")
        print()
        
        for i, query in enumerate(test_queries, 1):
            print(f"Query {i}: {query}")
            print("-" * 50)
            
            # Simulate finding relevant chunks (this would normally use embeddings)
            # For now, we'll just show some chunks that might be relevant
            relevant_chunks = []
            
            # Simple keyword matching simulation
            query_lower = query.lower()
            for chunk in chunks:
                content_lower = chunk['content'].lower()
                relevance_score = 0
                
                # Simple relevance scoring based on keyword matches
                if 'data privacy' in query_lower and ('privacy' in content_lower or 'data' in content_lower):
                    relevance_score = 0.8
                elif 'financial' in query_lower and ('financial' in content_lower or 'revenue' in content_lower or 'profit' in content_lower):
                    relevance_score = 0.8
                elif 'ai' in query_lower and ('ai' in content_lower or 'artificial intelligence' in content_lower):
                    relevance_score = 0.8
                elif 'security' in query_lower and ('security' in content_lower or 'protocol' in content_lower):
                    relevance_score = 0.8
                elif 'revenue' in query_lower and ('revenue' in content_lower or 'growth' in content_lower):
                    relevance_score = 0.8
                
                if relevance_score > 0:
                    relevant_chunks.append({
                        'chunk': chunk,
                        'relevance_score': relevance_score
                    })
            
            # Sort by relevance score
            relevant_chunks.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            if relevant_chunks:
                print(f"✅ Found {len(relevant_chunks)} potentially relevant chunks:")
                for j, item in enumerate(relevant_chunks[:3], 1):  # Show top 3
                    chunk = item['chunk']
                    score = item['relevance_score']
                    
                    print(f"  {j}. {chunk['metadata'].get('filename', 'Unknown')} (Chunk {chunk['metadata'].get('chunk_id', 0)})")
                    print(f"     Relevance Score: {score:.2f}")
                    print(f"     Content Preview: {chunk['content'][:100]}...")
                    print()
            else:
                print("❌ No relevant chunks found")
            
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error during query simulation: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all document loading tests."""
    print("🧪 Document Loading and Indexing Test Suite")
    print("=" * 80)
    
    tests = [
        ("Document Loading", test_document_loading),
        ("Query Simulation", test_sample_queries_simulation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test passed")
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
        print()
    
    print("=" * 80)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The document loading system is working correctly.")
        print("\n🚀 Key Features Verified:")
        print("• Sample documents loaded successfully")
        print("• Document chunking with metadata")
        print("• File type detection and processing")
        print("• Chunk analysis and statistics")
        print("• Query simulation and relevance scoring")
        print("\n💡 Next Steps:")
        print("• Set GROQ_API_KEY environment variable for full functionality")
        print("• Run test_documents.py for complete RAG system testing")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    # Check if documents directory exists
    docs_path = Path("data/documents")
    if not docs_path.exists():
        print("❌ Documents directory not found. Creating it...")
        docs_path.mkdir(parents=True, exist_ok=True)
        print("✅ Documents directory created")
    
    # Check if sample documents exist
    sample_files = ["data_privacy_report.txt", "financial_analysis.txt", "ai_technology_overview.txt"]
    missing_files = []
    
    for filename in sample_files:
        file_path = docs_path / filename
        if not file_path.exists():
            missing_files.append(filename)
    
    if missing_files:
        print(f"⚠ Warning: Missing sample documents: {', '.join(missing_files)}")
        print("   Please ensure all sample documents are in the data/documents/ directory")
        print()
    
    sys.exit(main())
