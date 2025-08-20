from typing import Dict, Any
import time
from app.retrieval import DocumentRetriever
from app.generation import AnswerGenerator
from app.config import settings

class RAGSystem:
    def __init__(self):
        self.retriever = DocumentRetriever()
        self.generator = AnswerGenerator()
        self.initialized = False
    
    def initialize(self) -> bool:
        """Initialize the RAG system."""
        try:
            print("Initializing RAG system...")
            
            # Initialize document retriever
            if not self.retriever.initialize():
                print("Failed to initialize document retriever")
                return False
            
            self.initialized = True
            print("RAG system initialized successfully")
            return True
            
        except Exception as e:
            print(f"Error initializing RAG system: {e}")
            return False
    
    def query(self, question: str, top_k: int = None) -> Dict[str, Any]:
        """Process a query through the RAG system with timing measurements."""
        try:
            if not self.initialized:
                return {
                    "error": "RAG system not initialized",
                    "answer": "The RAG system is not ready. Please try again later.",
                    "sources": [],
                    "confidence": "error",
                    "retrieval_time_ms": 0,
                    "generation_time_ms": 0
                }
            
            print(f"\n🔍 Processing query: {question}")
            print("=" * 60)
            
            # Measure retrieval time
            retrieval_start = time.time()
            relevant_chunks = self.retriever.retrieve_relevant_chunks(question, top_k)
            retrieval_time_ms = int((time.time() - retrieval_start) * 1000)
            
            if not relevant_chunks:
                print("❌ No relevant chunks found")
                return {
                    "answer": "I couldn't find any relevant information to answer your question. Please try rephrasing your query or adding more documents to the knowledge base.",
                    "sources": [],
                    "confidence": "low",
                    "query": question,
                    "retrieval_time_ms": retrieval_time_ms,
                    "generation_time_ms": 0
                }
            
            print(f"✅ Retrieved {len(relevant_chunks)} relevant chunks in {retrieval_time_ms}ms")
            
            # Print debug information about top chunks
            print("\n📊 Top Retrieved Chunks:")
            print("-" * 40)
            for i, chunk in enumerate(relevant_chunks[:3], 1):  # Show top 3
                metadata = chunk.get('metadata', {})
                filename = metadata.get('filename', 'Unknown')
                chunk_id = metadata.get('chunk_id', 0)
                similarity = chunk.get('similarity_score', 0)
                content_preview = chunk.get('content', '')[:100] + "..." if len(chunk.get('content', '')) > 100 else chunk.get('content', '')
                
                print(f"Rank {i}: {filename} (Chunk {chunk_id})")
                print(f"  Similarity Score: {similarity:.4f}")
                print(f"  Content Preview: {content_preview}")
                print()
            
            # Measure generation time
            generation_start = time.time()
            result = self.generator.generate_answer(question, relevant_chunks)
            generation_time_ms = int((time.time() - generation_start) * 1000)
            
            result["query"] = question
            result["retrieval_time_ms"] = retrieval_time_ms
            result["generation_time_ms"] = generation_time_ms
            
            print(f"✅ Answer generated successfully in {generation_time_ms}ms")
            print(f"📈 Total processing time: {retrieval_time_ms + generation_time_ms}ms")
            print("=" * 60)
            
            return result
            
        except Exception as e:
            print(f"Error processing query: {e}")
            return {
                "error": str(e),
                "answer": f"Sorry, I encountered an error while processing your query: {str(e)}",
                "sources": [],
                "confidence": "error",
                "query": question
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the current status of the RAG system."""
        # Get basic system status
        status = {
            "initialized": self.initialized,
            "model": self.generator.model,
            "text_embedding_model": settings.TEXT_EMBEDDING_MODEL,
            "embedding_dimension": settings.EMBEDDING_DIMENSION,
            "chunk_size": settings.CHUNK_SIZE,
            "chunk_overlap": settings.CHUNK_OVERLAP,
            "top_k_retrieval": settings.TOP_K_RETRIEVAL,
            "vector_db_type": settings.VECTOR_DB_TYPE,
            "similarity_threshold": settings.SIMILARITY_THRESHOLD,
            "max_tokens": settings.MAX_TOKENS,
            "temperature": settings.TEMPERATURE
        }
        
        # Get detailed vector store information
        if self.retriever:
            vector_store_info = self.retriever.get_vector_store_info()
            status.update(vector_store_info)
        
        return status
    
    def reload_documents(self) -> Dict[str, Any]:
        """Reload documents and recreate the vector store."""
        try:
            print("Reloading documents...")
            
            # Reinitialize the retriever
            if not self.retriever.initialize():
                return {
                    "success": False,
                    "error": "Failed to reload documents"
                }
            
            self.initialized = True
            return {
                "success": True,
                "message": "Documents reloaded successfully",
                "total_chunks": len(self.retriever.chunks),
                "vector_store_size": self.retriever.vector_store.ntotal if self.retriever.vector_store else 0
            }
            
        except Exception as e:
            print(f"Error reloading documents: {e}")
            return {
                "success": False,
                "error": str(e)
            }
