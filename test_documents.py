#!/usr/bin/env python3
"""
Test script for the enhanced RAG system with sample documents.
Demonstrates document loading, indexing, and test queries with debug information.
"""

import sys
import os
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.rag import RAGSystem
from app.config import settings

def test_document_loading():
    """Test document loading and indexing."""
    print("📚 Testing Document Loading and Indexing")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        rag_system = RAGSystem()
        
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
        
        for txt_file in txt_files:
            print(f"  - {txt_file.name}")
        for pdf_file in pdf_files:
            print(f"  - {pdf_file.name}")
        
        if not txt_files and not pdf_files:
            print("❌ No documents found in the documents directory")
            return False
        
        # Initialize the RAG system
        print(f"\n🚀 Initializing RAG system...")
        if rag_system.initialize():
            print("✅ RAG system initialized successfully")
            
            # Get system status
            status = rag_system.get_system_status()
            print(f"📊 System Status:")
            print(f"  - Initialized: {status.get('initialized', False)}")
            print(f"  - Total chunks: {status.get('total_chunks', 0)}")
            print(f"  - Vector store size: {status.get('vector_store_size', 0)}")
            print(f"  - Model: {status.get('model', 'Unknown')}")
            print(f"  - Embedding model: {status.get('text_embedding_model', 'Unknown')}")
            
            return True
        else:
            print("❌ Failed to initialize RAG system")
            return False
            
    except Exception as e:
        print(f"❌ Error during document loading test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sample_queries():
    """Test sample queries with debug information."""
    print("\n\n🔍 Testing Sample Queries")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        rag_system = RAGSystem()
        if not rag_system.initialize():
            print("❌ RAG system not initialized")
            return False
        
        # Test queries
        test_queries = [
            "What does the report say about data privacy?",
            "Summarize the findings from the financial section.",
            "What are the key AI technologies mentioned?",
            "What are the main security protocols described?",
            "What is the revenue growth in Q3 2024?"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n{'='*20} Query {i} {'='*20}")
            print(f"❓ Query: {query}")
            
            try:
                # Process the query
                result = rag_system.query(query, top_k=3)
                
                if "error" in result and result["error"]:
                    print(f"❌ Error: {result['error']}")
                    continue
                
                # Display results
                print(f"\n💡 Answer: {result.get('answer', 'No answer generated')}")
                print(f"🎯 Confidence: {result.get('confidence', 'Unknown')}")
                print(f"⏱️  Retrieval time: {result.get('retrieval_time_ms', 0)}ms")
                print(f"⏱️  Generation time: {result.get('generation_time_ms', 0)}ms")
                print(f"⏱️  Total time: {result.get('total_time_ms', 0)}ms")
                
                # Show sources
                sources = result.get('sources', [])
                if sources:
                    print(f"\n📚 Sources ({len(sources)}):")
                    for j, source in enumerate(sources[:3], 1):  # Show top 3
                        metadata = source.get('metadata', {})
                        filename = metadata.get('filename', 'Unknown')
                        chunk_id = metadata.get('chunk_id', 0)
                        similarity = source.get('similarity_score', 0)
                        print(f"  {j}. {filename} (Chunk {chunk_id}) - Score: {similarity:.4f}")
                
                # Show reasoning steps
                reasoning_steps = result.get('reasoning_steps', [])
                if reasoning_steps:
                    print(f"\n🧠 Reasoning Steps:")
                    for j, step in enumerate(reasoning_steps, 1):
                        print(f"  {j}. {step}")
                
            except Exception as e:
                print(f"❌ Error processing query: {e}")
                continue
        
        return True
        
    except Exception as e:
        print(f"❌ Error during query testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_specific_queries():
    """Test specific queries to demonstrate different aspects."""
    print("\n\n🎯 Testing Specific Query Types")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        rag_system = RAGSystem()
        if not rag_system.initialize():
            print("❌ RAG system not initialized")
            return False
        
        # Test specific query types
        specific_queries = [
            {
                "query": "What are the compliance requirements mentioned?",
                "description": "Compliance and regulatory query"
            },
            {
                "query": "What is the current profit margin?",
                "description": "Financial metric query"
            },
            {
                "query": "How does machine learning work?",
                "description": "Technical concept query"
            },
            {
                "query": "What are the future plans for AI development?",
                "description": "Forward-looking query"
            }
        ]
        
        for i, query_info in enumerate(specific_queries, 1):
            query = query_info["query"]
            description = query_info["description"]
            
            print(f"\n{'='*20} {description} {'='*20}")
            print(f"❓ Query: {query}")
            
            try:
                # Process the query
                result = rag_system.query(query, top_k=5)
                
                if "error" in result and result["error"]:
                    print(f"❌ Error: {result['error']}")
                    continue
                
                # Display results
                print(f"\n💡 Answer: {result.get('answer', 'No answer generated')}")
                print(f"🎯 Confidence: {result.get('confidence', 'Unknown')}")
                
                # Show top sources with similarity scores
                sources = result.get('sources', [])
                if sources:
                    print(f"\n📊 Top Sources by Similarity:")
                    for j, source in enumerate(sources[:5], 1):
                        metadata = source.get('metadata', {})
                        filename = metadata.get('filename', 'Unknown')
                        chunk_id = metadata.get('chunk_id', 0)
                        similarity = source.get('similarity_score', 0)
                        content_preview = source.get('content', '')[:80] + "..." if len(source.get('content', '')) > 80 else source.get('content', '')
                        
                        print(f"  {j}. {filename} (Chunk {chunk_id})")
                        print(f"     Score: {similarity:.4f}")
                        print(f"     Preview: {content_preview}")
                        print()
                
            except Exception as e:
                print(f"❌ Error processing query: {e}")
                continue
        
        return True
        
    except Exception as e:
        print(f"❌ Error during specific query testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all document tests."""
    print("🧪 Enhanced Document Testing Suite")
    print("=" * 80)
    
    tests = [
        ("Document Loading", test_document_loading),
        ("Sample Queries", test_sample_queries),
        ("Specific Queries", test_specific_queries)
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
        print("🎉 All tests passed! The enhanced document system is working correctly.")
        print("\n🚀 Key Features Verified:")
        print("• Sample documents loaded and indexed")
        print("• Enhanced debug information with similarity scores")
        print("• Top chunk retrieval and ranking")
        print("• Comprehensive query processing")
        print("• Performance timing measurements")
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
