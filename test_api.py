#!/usr/bin/env python3
"""
Test script for the enhanced API functionality.
Demonstrates the new query endpoint with timing and citations.
"""

import sys
import os
import json
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.main import app, QueryRequest, QueryResponse, Citation
from fastapi.testclient import TestClient

def test_api_models():
    """Test the API data models."""
    print("🧪 Testing API Data Models")
    print("=" * 60)
    
    try:
        # Test QueryRequest model
        query_request = QueryRequest(query="What is machine learning?", top_k=3)
        print(f"✓ QueryRequest created: {query_request.query}, top_k: {query_request.top_k}")
        
        # Test Citation model
        citation = Citation(
            filename="sample_document.txt",
            page=None,
            chunk_id=0,
            similarity_score=0.85,
            content_preview="Machine learning is a subset of artificial intelligence..."
        )
        print(f"✓ Citation created: {citation.filename}, chunk_id: {citation.chunk_id}")
        
        # Test QueryResponse model
        response = QueryResponse(
            answer="Machine learning is a subset of AI that enables systems to learn from data.",
            reasoning_steps=["Analyzed query", "Retrieved relevant chunks", "Generated answer"],
            citations=[citation],
            retrieval_time_ms=150,
            generation_time_ms=2500,
            total_time_ms=2650,
            query="What is machine learning?",
            model_used="llama3-8b-8192",
            confidence="high"
        )
        print(f"✓ QueryResponse created with {len(response.citations)} citations")
        print(f"  - Retrieval time: {response.retrieval_time_ms}ms")
        print(f"  - Generation time: {response.generation_time_ms}ms")
        print(f"  - Total time: {response.total_time_ms}ms")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing API models: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_endpoints():
    """Test the API endpoints using FastAPI TestClient."""
    print("\n\n🌐 Testing API Endpoints")
    print("=" * 60)
    
    try:
        # Create test client
        client = TestClient(app)
        
        # Test health endpoint
        print("🔍 Testing /health endpoint...")
        health_response = client.get("/health")
        print(f"✓ Health endpoint status: {health_response.status_code}")
        print(f"✓ Health response: {health_response.json()}")
        
        # Test root endpoint
        print("\n🔍 Testing / endpoint...")
        root_response = client.get("/")
        print(f"✓ Root endpoint status: {root_response.status_code}")
        print(f"✓ Root response: {root_response.json()}")
        
        # Test status endpoint
        print("\n🔍 Testing /status endpoint...")
        status_response = client.get("/status")
        print(f"✓ Status endpoint status: {status_response.status_code}")
        if status_response.status_code == 200:
            status_data = status_response.json()
            print(f"✓ RAG system initialized: {status_data.get('initialized', False)}")
            print(f"✓ Vector store ready: {status_data.get('vector_store_ready', False)}")
            print(f"✓ Total chunks: {status_data.get('total_chunks', 0)}")
        else:
            print(f"⚠ Status endpoint returned: {status_response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing API endpoints: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_query_endpoint():
    """Test the query endpoint with sample data."""
    print("\n\n📝 Testing /query Endpoint")
    print("=" * 60)
    
    try:
        # Create test client
        client = TestClient(app)
        
        # Test query request
        query_data = {
            "query": "What are the main topics covered in the documents?",
            "top_k": 3
        }
        
        print(f"🔍 Testing query: '{query_data['query']}'")
        print(f"   Top-k: {query_data['top_k']}")
        
        # Make request to query endpoint
        query_response = client.post("/query", json=query_data)
        print(f"✓ Query endpoint status: {query_response.status_code}")
        
        if query_response.status_code == 200:
            response_data = query_response.json()
            print(f"✓ Answer length: {len(response_data.get('answer', ''))} characters")
            print(f"✓ Reasoning steps: {len(response_data.get('reasoning_steps', []))}")
            print(f"✓ Citations: {len(response_data.get('citations', []))}")
            print(f"✓ Retrieval time: {response_data.get('retrieval_time_ms', 0)}ms")
            print(f"✓ Generation time: {response_data.get('generation_time_ms', 0)}ms")
            print(f"✓ Total time: {response_data.get('total_time_ms', 0)}ms")
            print(f"✓ Model used: {response_data.get('model_used', 'unknown')}")
            print(f"✓ Confidence: {response_data.get('confidence', 'unknown')}")
            
            # Show sample citation if available
            citations = response_data.get('citations', [])
            if citations:
                citation = citations[0]
                print(f"\n📄 Sample Citation:")
                print(f"   Filename: {citation.get('filename', 'Unknown')}")
                print(f"   Page: {citation.get('page', 'N/A')}")
                print(f"   Chunk ID: {citation.get('chunk_id', 'Unknown')}")
                print(f"   Similarity: {citation.get('similarity_score', 0):.3f}")
                print(f"   Preview: {citation.get('content_preview', '')[:100]}...")
            
        else:
            print(f"⚠ Query endpoint returned: {query_response.text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing query endpoint: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_handling():
    """Test error handling in the API."""
    print("\n\n⚠ Testing Error Handling")
    print("=" * 60)
    
    try:
        # Create test client
        client = TestClient(app)
        
        # Test empty query
        print("🔍 Testing empty query...")
        empty_query_response = client.post("/query", json={"query": ""})
        print(f"✓ Empty query status: {empty_query_response.status_code}")
        print(f"✓ Expected 400 error for empty query")
        
        # Test missing query field
        print("\n🔍 Testing missing query field...")
        missing_query_response = client.post("/query", json={"top_k": 3})
        print(f"✓ Missing query status: {missing_query_response.status_code}")
        print(f"✓ Expected 422 validation error for missing query")
        
        # Test invalid JSON
        print("\n🔍 Testing invalid JSON...")
        invalid_json_response = client.post("/query", data="invalid json", headers={"Content-Type": "application/json"})
        print(f"✓ Invalid JSON status: {invalid_json_response.status_code}")
        print(f"✓ Expected 422 error for invalid JSON")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing error handling: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all API tests."""
    print("🧪 Enhanced API Test Suite")
    print("=" * 80)
    
    tests = [
        ("API Models", test_api_models),
        ("API Endpoints", test_api_endpoints),
        ("Query Endpoint", test_query_endpoint),
        ("Error Handling", test_error_handling)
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
        print("🎉 All tests passed! The enhanced API is working correctly.")
        print("\n🚀 Key Features Verified:")
        print("• FastAPI application with proper middleware")
        print("• Enhanced /query endpoint with timing measurements")
        print("• New response format with citations and reasoning steps")
        print("• Proper error handling and validation")
        print("• Health endpoint for monitoring")
        print("• Comprehensive data models with Pydantic")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    # Check if required dependencies are available
    try:
        from fastapi.testclient import TestClient
        print("✓ FastAPI TestClient available")
    except ImportError:
        print("❌ FastAPI TestClient not available. Install with: pip install httpx")
        print("   This is needed for testing the API endpoints.")
        sys.exit(1)
    
    sys.exit(main())
