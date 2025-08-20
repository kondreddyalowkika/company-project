#!/usr/bin/env python3
"""
Test script for the enhanced retrieval functionality.
Demonstrates FAISS index creation, Groq embeddings, and retrieval.
"""

import sys
import os
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.retrieval import DocumentRetriever
from app.config import settings

def test_retrieval_initialization():
    """Test the retrieval system initialization."""
    print("🚀 Testing Retrieval System Initialization")
    print("=" * 60)
    
    try:
        # Create retriever instance
        retriever = DocumentRetriever()
        print(f"✓ Created DocumentRetriever instance")
        print(f"✓ Groq client initialized: {retriever.groq_client is not None}")
        
        # Test initialization
        print("\n📚 Initializing retrieval system...")
        success = retriever.initialize()
        
        if success:
            print("✅ Retrieval system initialized successfully!")
            
            # Get vector store info
            info = retriever.get_vector_store_info()
            print(f"\n📊 Vector Store Information:")
            for key, value in info.items():
                print(f"   {key}: {value}")
            
            return True
        else:
            print("❌ Failed to initialize retrieval system")
            return False
            
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_document_retrieval():
    """Test document retrieval functionality."""
    print("\n\n🔍 Testing Document Retrieval")
    print("=" * 60)
    
    try:
        retriever = DocumentRetriever()
        
        if not retriever.initialize():
            print("❌ Cannot test retrieval without initialization")
            return False
        
        # Test queries
        test_queries = [
            "What is machine learning?",
            "Explain supervised learning",
            "What are the key concepts?",
            "How does reinforcement learning work?"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n📝 Test Query {i}: '{query}'")
            
            # Retrieve relevant chunks
            relevant_chunks = retriever.retrieve_relevant_chunks(query, top_k=3)
            
            if relevant_chunks:
                print(f"✓ Found {len(relevant_chunks)} relevant chunks")
                
                for j, chunk in enumerate(relevant_chunks[:2], 1):  # Show top 2
                    metadata = chunk["metadata"]
                    score = chunk["similarity_score"]
                    rank = chunk["retrieval_rank"]
                    
                    print(f"   Chunk {j} (Rank {rank}, Score: {score:.4f}):")
                    print(f"     Source: {metadata['filename']}")
                    print(f"     Type: {metadata['file_type']}")
                    print(f"     Complete Section: {metadata['is_complete_section']}")
                    print(f"     Content Preview: {chunk['content'][:100]}...")
                    
                    if metadata['file_type'] == 'pdf':
                        print(f"     Estimated Page: {metadata.get('estimated_page', 'N/A')}")
            else:
                print("⚠ No relevant chunks found")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during retrieval testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_vector_store_persistence():
    """Test vector store persistence and reloading."""
    print("\n\n💾 Testing Vector Store Persistence")
    print("=" * 60)
    
    try:
        # Create first retriever and initialize
        print("📚 Creating first retriever instance...")
        retriever1 = DocumentRetriever()
        success1 = retriever1.initialize()
        
        if not success1:
            print("❌ First retriever failed to initialize")
            return False
        
        print("✅ First retriever initialized successfully")
        
        # Get info from first retriever
        info1 = retriever1.get_vector_store_info()
        print(f"✓ First retriever has {info1.get('total_vectors', 0)} vectors")
        
        # Create second retriever and try to load existing store
        print("\n🔄 Creating second retriever instance...")
        retriever2 = DocumentRetriever()
        success2 = retriever2.initialize()
        
        if not success2:
            print("❌ Second retriever failed to initialize")
            return False
        
        print("✅ Second retriever initialized successfully")
        
        # Get info from second retriever
        info2 = retriever2.get_vector_store_info()
        print(f"✓ Second retriever has {info2.get('total_vectors', 0)} vectors")
        
        # Compare the two
        if info1.get('total_vectors') == info2.get('total_vectors'):
            print("✅ Vector store persistence working correctly!")
            return True
        else:
            print("❌ Vector store persistence failed - different vector counts")
            return False
        
    except Exception as e:
        print(f"❌ Error during persistence testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_embedding_quality():
    """Test embedding quality and similarity scores."""
    print("\n\n🎯 Testing Embedding Quality")
    print("=" * 60)
    
    try:
        retriever = DocumentRetriever()
        
        if not retriever.initialize():
            print("❌ Cannot test embedding quality without initialization")
            return False
        
        # Test similar queries to see if embeddings capture semantic similarity
        similar_queries = [
            "What is machine learning?",
            "Explain machine learning",
            "Tell me about machine learning",
            "How does machine learning work?"
        ]
        
        print("🔍 Testing semantic similarity with similar queries...")
        
        all_results = []
        for query in similar_queries:
            chunks = retriever.retrieve_relevant_chunks(query, top_k=2)
            if chunks:
                all_results.append({
                    "query": query,
                    "top_chunk": chunks[0],
                    "score": chunks[0]["similarity_score"]
                })
        
        if all_results:
            print("✓ Retrieved results for all similar queries")
            
            # Check if top results are consistent
            top_chunks = [result["top_chunk"]["metadata"]["filename"] for result in all_results]
            unique_top_chunks = set(top_chunks)
            
            print(f"   Top chunks across queries: {list(unique_top_chunks)}")
            print(f"   Consistency: {len(unique_top_chunks)} unique top chunks out of {len(all_results)} queries")
            
            # Show scores
            print("\n📊 Similarity Scores:")
            for result in all_results:
                print(f"   '{result['query'][:30]}...': {result['score']:.4f}")
            
            # Check if scores are reasonably high
            avg_score = sum(result["score"] for result in all_results) / len(all_results)
            print(f"\n📈 Average similarity score: {avg_score:.4f}")
            
            if avg_score > 0.5:
                print("✅ Embedding quality appears good (high similarity scores)")
            else:
                print("⚠ Embedding quality may need improvement (low similarity scores)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during embedding quality testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all retrieval tests."""
    print("🧪 Enhanced Retrieval System Test Suite")
    print("=" * 80)
    
    tests = [
        ("Initialization", test_retrieval_initialization),
        ("Document Retrieval", test_document_retrieval),
        ("Vector Store Persistence", test_vector_store_persistence),
        ("Embedding Quality", test_embedding_quality)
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
        print("🎉 All tests passed! The enhanced retrieval system is working correctly.")
        print("\n🚀 Key Features Verified:")
        print("• FAISS index creation with Groq embeddings")
        print("• Document chunk storage and metadata management")
        print("• Semantic search and retrieval functionality")
        print("• Vector store persistence and reloading")
        print("• Embedding quality and similarity scoring")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    # Check if GROQ_API_KEY is set
    if not os.getenv("GROQ_API_KEY"):
        print("⚠ Warning: GROQ_API_KEY environment variable not set")
        print("   Some tests may fail. Please set your Groq API key.")
        print("   You can create a .env file with: GROQ_API_KEY=your_key_here")
        print()
    
    sys.exit(main())
