import os
import faiss
import numpy as np
import json
from typing import List, Dict, Any, Tuple, Optional
from groq import Groq
from app.config import settings
from app.utils import load_documents, create_document_chunks, get_chunk_summary

class DocumentRetriever:
    def __init__(self):
        # Initialize Groq client with proper error handling
        try:
            if settings.GROQ_API_KEY:
                self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
                self.groq_available = True
            else:
                print("Warning: GROQ_API_KEY not set. Embedding functionality will be limited.")
                self.groq_client = None
                self.groq_available = False
        except Exception as e:
            print(f"Warning: Failed to initialize Groq client: {e}")
            self.groq_client = None
            self.groq_available = False
        
        self.vector_store = None
        self.chunks = []
        self.chunk_embeddings = []
        self.metadata_store = []  # Store metadata separately for better FAISS integration
        
    def load_and_process_documents(self) -> bool:
        """Load documents and create chunks with enhanced metadata."""
        try:
            print("Loading documents...")
            documents = load_documents(settings.DOCUMENTS_PATH)
            
            if not documents:
                print("No documents found in the documents directory")
                return False
            
            print(f"Loaded {len(documents)} documents")
            
            print("Creating document chunks...")
            self.chunks = create_document_chunks(
                documents, 
                settings.CHUNK_SIZE, 
                settings.CHUNK_OVERLAP
            )
            
            print(f"Created {len(self.chunks)} chunks")
            
            # Get and display chunk summary
            summary = get_chunk_summary(self.chunks)
            print(f"Chunk Summary: {summary['total_chunks']} chunks, "
                  f"{summary['total_characters']} characters, "
                  f"{summary['complete_sections']} complete sections")
            
            # Prepare metadata store for FAISS
            self._prepare_metadata_store()
            
            return True
            
        except Exception as e:
            print(f"Error loading and processing documents: {e}")
            return False
    
    def _prepare_metadata_store(self):
        """Prepare metadata store for better FAISS integration."""
        self.metadata_store = []
        for chunk in self.chunks:
            # Store essential metadata for retrieval
            metadata = {
                "chunk_id": chunk["metadata"]["chunk_id"],
                "filename": chunk["metadata"]["filename"],
                "source": chunk["metadata"]["source"],
                "file_type": chunk["metadata"]["file_type"],
                "is_complete_section": chunk["metadata"]["is_complete_section"],
                "chunk_chars": chunk["metadata"]["chunk_chars"],
                "chunk_lines": chunk["metadata"]["chunk_lines"],
                "start_pos": chunk["metadata"]["start_pos"],
                "end_pos": chunk["metadata"]["end_pos"]
            }
            
            # Add PDF-specific metadata if available
            if chunk["metadata"]["file_type"] == "pdf":
                metadata.update({
                    "estimated_page": chunk["metadata"].get("estimated_page"),
                    "total_pages": chunk["metadata"].get("total_pages")
                })
            
            self.metadata_store.append(metadata)
    
    def create_embeddings(self) -> bool:
        """Create embeddings for all chunks using Groq with enhanced error handling."""
        try:
            if not self.chunks:
                print("No chunks available for embedding")
                return False
            
            # Check if Groq is available
            if not self.groq_available or not self.groq_client:
                print("Warning: Groq client not available. Creating dummy embeddings for testing.")
                # Create dummy embeddings for testing purposes
                self.chunk_embeddings = [[0.0] * settings.EMBEDDING_DIMENSION for _ in self.chunks]
                print(f"Dummy embeddings created: {len(self.chunk_embeddings)} vectors")
                return True
            
            print("Creating embeddings using Groq...")
            chunk_texts = [chunk["content"] for chunk in self.chunks]
            
            # Create embeddings using Groq
            embeddings = []
            batch_size = settings.EMBEDDING_BATCH_SIZE
            total_batches = (len(chunk_texts) + batch_size - 1) // batch_size
            
            for i in range(0, len(chunk_texts), batch_size):
                batch = chunk_texts[i:i + batch_size]
                batch_num = i // batch_size + 1
                
                try:
                    print(f"Processing batch {batch_num}/{total_batches} ({len(batch)} chunks)")
                    
                    response = self.groq_client.embeddings.create(
                        input=batch,
                        model=settings.TEXT_EMBEDDING_MODEL
                    )
                    
                    batch_embeddings = [data.embedding for data in response.data]
                    embeddings.extend(batch_embeddings)
                    
                    print(f"✓ Batch {batch_num} completed successfully")
                    
                except Exception as e:
                    print(f"⚠ Error creating embeddings for batch {batch_num}: {e}")
                    print("Using zero vectors as fallback...")
                    
                    # Use zero vectors for failed embeddings
                    embedding_dim = settings.EMBEDDING_DIMENSION
                    batch_embeddings = [[0.0] * embedding_dim] * len(batch)
                    embeddings.extend(batch_embeddings)
            
            self.chunk_embeddings = embeddings
            print(f"✓ Created {len(embeddings)} embeddings")
            
            # Validate embedding dimensions
            if embeddings:
                expected_dim = settings.EMBEDDING_DIMENSION
                actual_dim = len(embeddings[0])
                if actual_dim != expected_dim:
                    print(f"⚠ Warning: Expected {expected_dim} dimensions, got {actual_dim}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating embeddings: {e}")
            return False
    
    def create_vector_store(self) -> bool:
        """Create and save FAISS vector store with enhanced functionality."""
        try:
            if not self.chunk_embeddings:
                print("No embeddings available for vector store creation")
                return False
            
            print("Creating FAISS vector store...")
            
            # Convert embeddings to numpy array
            embeddings_array = np.array(self.chunk_embeddings).astype('float32')
            print(f"Embeddings array shape: {embeddings_array.shape}")
            
            # Create FAISS index with appropriate configuration
            dimension = embeddings_array.shape[1]
            
            # Use IndexFlatIP for inner product (cosine similarity when normalized)
            # This provides the best accuracy for semantic search
            self.vector_store = faiss.IndexFlatIP(dimension)
            
            # Normalize vectors for cosine similarity
            faiss.normalize_L2(embeddings_array)
            
            # Add vectors to index
            self.vector_store.add(embeddings_array)
            
            print(f"✓ Created FAISS index with {self.vector_store.ntotal} vectors")
            print(f"✓ Index dimension: {dimension}")
            print(f"✓ Index type: {type(self.vector_store).__name__}")
            
            # Save vector store and metadata
            self.save_vector_store()
            return True
            
        except Exception as e:
            print(f"❌ Error creating vector store: {e}")
            return False
    
    def save_vector_store(self):
        """Save the vector store and metadata to disk."""
        try:
            os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
            
            # Save FAISS index
            index_path = f"{settings.VECTOR_STORE_PATH}/faiss_index.bin"
            faiss.write_index(self.vector_store, index_path)
            print(f"✓ Vector store saved to {index_path}")
            
            # Save metadata separately for better persistence
            metadata_path = f"{settings.VECTOR_STORE_PATH}/chunks_metadata.json"
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.metadata_store, f, indent=2, ensure_ascii=False)
            print(f"✓ Metadata saved to {metadata_path}")
            
            # Save chunk content for reconstruction
            chunks_data = []
            for chunk in self.chunks:
                chunks_data.append({
                    "content": chunk["content"],
                    "metadata": chunk["metadata"]
                })
            
            chunks_path = f"{settings.VECTOR_STORE_PATH}/chunks_data.json"
            with open(chunks_path, 'w', encoding='utf-8') as f:
                json.dump(chunks_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Chunks data saved to {chunks_path}")
            
        except Exception as e:
            print(f"❌ Error saving vector store: {e}")
    
    def load_vector_store(self) -> bool:
        """Load existing vector store and metadata from disk."""
        try:
            index_path = f"{settings.VECTOR_STORE_PATH}/faiss_index.bin"
            metadata_path = f"{settings.VECTOR_STORE_PATH}/chunks_metadata.json"
            chunks_path = f"{settings.VECTOR_STORE_PATH}/chunks_data.json"
            
            if not all(os.path.exists(p) for p in [index_path, metadata_path, chunks_path]):
                print("Some vector store files are missing, will recreate...")
                return False
            
            # Load FAISS index
            self.vector_store = faiss.read_index(index_path)
            print(f"✓ Loaded FAISS index with {self.vector_store.ntotal} vectors")
            
            # Load metadata
            with open(metadata_path, 'r', encoding='utf-8') as f:
                self.metadata_store = json.load(f)
            print(f"✓ Loaded metadata for {len(self.metadata_store)} chunks")
            
            # Load chunks data
            with open(chunks_path, 'r', encoding='utf-8') as f:
                chunks_data = json.load(f)
            
            # Reconstruct chunks with proper structure
            self.chunks = []
            for chunk_data in chunks_data:
                self.chunks.append({
                    "content": chunk_data["content"],
                    "metadata": chunk_data["metadata"]
                })
            print(f"✓ Loaded {len(self.chunks)} chunks")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading vector store: {e}")
            return False
    
    def retrieve_relevant_chunks(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks for a given query with enhanced functionality."""
        if not self.vector_store or not self.chunks:
            print("Vector store or chunks not available")
            return []
        
        try:
            print(f"🔍 Retrieving chunks for query: '{query[:50]}{'...' if len(query) > 50 else ''}'")
            
            # Create query embedding
            if not self.groq_available or not self.groq_client:
                print("Warning: Groq client not available. Using dummy query embedding.")
                # Create dummy query embedding for testing
                query_embedding = [0.0] * settings.EMBEDDING_DIMENSION
            else:
                response = self.groq_client.embeddings.create(
                    input=[query],
                    model=settings.TEXT_EMBEDDING_MODEL
                )
                query_embedding = response.data[0].embedding
            
            # Convert to numpy array and normalize
            query_vector = np.array([query_embedding]).astype('float32')
            faiss.normalize_L2(query_vector)
            
            # Search for similar vectors
            top_k = top_k or settings.TOP_K_RETRIEVAL
            scores, indices = self.vector_store.search(query_vector, top_k)
            
            print(f"✓ Found {len(indices[0])} relevant chunks")
            
            # Return relevant chunks with enhanced metadata
            relevant_chunks = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.chunks):
                    chunk_info = self.chunks[idx].copy()
                    chunk_info["similarity_score"] = float(score)
                    
                    # Add retrieval metadata
                    chunk_info["retrieval_rank"] = len(relevant_chunks) + 1
                    chunk_info["query"] = query
                    
                    relevant_chunks.append(chunk_info)
            
            # Sort by similarity score (highest first)
            relevant_chunks.sort(key=lambda x: x["similarity_score"], reverse=True)
            
            # Print retrieval summary
            if relevant_chunks:
                top_score = relevant_chunks[0]["similarity_score"]
                avg_score = sum(chunk["similarity_score"] for chunk in relevant_chunks) / len(relevant_chunks)
                print(f"✓ Top similarity score: {top_score:.4f}")
                print(f"✓ Average similarity score: {avg_score:.4f}")
            
            return relevant_chunks
            
        except Exception as e:
            print(f"❌ Error retrieving relevant chunks: {e}")
            return []
    
    def get_vector_store_info(self) -> Dict[str, Any]:
        """Get comprehensive information about the vector store."""
        if not self.vector_store:
            return {"status": "not_initialized"}
        
        info = {
            "status": "ready",
            "total_vectors": self.vector_store.ntotal,
            "index_type": type(self.vector_store).__name__,
            "chunks_loaded": len(self.chunks),
            "metadata_loaded": len(self.metadata_store),
            "embedding_dimension": self.vector_store.d if hasattr(self.vector_store, 'd') else "unknown"
        }
        
        if self.chunks:
            summary = get_chunk_summary(self.chunks)
            info.update(summary)
        
        return info
    
    def initialize(self) -> bool:
        """Initialize the retriever by loading documents and creating vector store."""
        print("🚀 Initializing document retriever...")
        
        # Try to load existing vector store first
        if self.load_vector_store():
            print("✓ Using existing vector store")
            return True
        
        print("📚 Creating new vector store...")
        
        # If no existing vector store, create a new one
        if not self.load_and_process_documents():
            print("❌ Failed to load and process documents")
            return False
        
        if not self.create_embeddings():
            print("❌ Failed to create embeddings")
            return False
        
        if not self.create_vector_store():
            print("❌ Failed to create vector store")
            return False
        
        print("✅ Document retriever initialized successfully")
        return True
