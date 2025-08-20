from typing import List, Dict, Any
from groq import Groq
from app.config import settings

class AnswerGenerator:
    def __init__(self):
        self.model = settings.GROQ_MODEL
        # Initialize Groq client with proper error handling
        try:
            if settings.GROQ_API_KEY:
                self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
                self.groq_available = True
            else:
                print("Warning: GROQ_API_KEY not set. LLM functionality will be limited.")
                self.groq_client = None
                self.groq_available = False
        except Exception as e:
            print(f"Warning: Failed to initialize Groq client: {e}")
            self.groq_client = None
            self.groq_available = False
    
    def generate_answer(self, query: str, relevant_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate an answer using the LLM based on retrieved context."""
        try:
            if not relevant_chunks:
                return {
                    "answer": "I couldn't find any relevant information to answer your question. Please try rephrasing your query or adding more documents to the knowledge base.",
                    "sources": [],
                    "confidence": "low",
                    "reasoning_steps": ["No relevant chunks found for the query"],
                    "model_used": self.model
                }
            
            # Prepare context from relevant chunks
            context = self._prepare_context(relevant_chunks)
            
            # Create prompt using the exact template requested
            prompt = self._create_prompt(query, context)
            
            # Generate response using Groq
            if not self.groq_available or not self.groq_client:
                print("Warning: Groq client not available. Using fallback response.")
                answer = f"[DEMO MODE] Based on the provided context, here's what I found:\n\n"
                answer += f"Query: {query}\n\n"
                answer += f"Context Summary: I found {len(relevant_chunks)} relevant document chunks. "
                answer += "The documents appear to contain information that could help answer your question. "
                answer += "However, I'm currently running in demo mode without access to the Groq LLM API. "
                answer += "To get a full AI-generated answer, please set your GROQ_API_KEY environment variable."
            else:
                response = self.groq_client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a helpful AI assistant that answers questions based on the provided context. Always cite your sources and provide accurate information. If the context doesn't contain enough information to answer the question completely, say so."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=settings.TEMPERATURE,
                    max_tokens=settings.MAX_TOKENS
                )
                
                answer = response.choices[0].message.content
            
            # Extract sources with enhanced metadata
            sources = self._extract_sources(relevant_chunks)
            
            # Determine confidence based on similarity scores
            confidence = self._determine_confidence(relevant_chunks)
            
            # Generate reasoning steps
            reasoning_steps = self._generate_reasoning_steps(query, relevant_chunks, confidence)
            
            return {
                "answer": answer,
                "sources": sources,
                "confidence": confidence,
                "reasoning_steps": reasoning_steps,
                "model_used": self.model,
                "query": query
            }
            
        except Exception as e:
            print(f"Error generating answer: {e}")
            return {
                "answer": f"Sorry, I encountered an error while generating your answer: {str(e)}",
                "sources": [],
                "confidence": "error",
                "reasoning_steps": [f"Error occurred: {str(e)}"],
                "error": str(e),
                "model_used": self.model
            }
    
    def _prepare_context(self, relevant_chunks: List[Dict[str, Any]]) -> str:
        """Prepare context string from relevant chunks with source information."""
        context_parts = []
        
        for i, chunk in enumerate(relevant_chunks, 1):
            metadata = chunk.get('metadata', {})
            filename = metadata.get('filename', 'Unknown')
            file_type = metadata.get('file_type', 'Unknown')
            chunk_id = metadata.get('chunk_id', 0)
            similarity = chunk.get('similarity_score', 0)
            content = chunk.get('content', '')
            
            # Create source header with metadata
            source_header = f"Source {i}: {filename}"
            if file_type == 'pdf':
                estimated_page = metadata.get('estimated_page')
                if estimated_page:
                    source_header += f" (Page ~{estimated_page})"
            
            source_header += f" [Chunk {chunk_id}, Relevance: {similarity:.3f}]"
            
            context_parts.append(f"{source_header}\n{content}\n")
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, query: str, context: str) -> str:
        """Create prompt using the exact template requested."""
        return f"""Given the following context, answer the question:

Context:
{context}

Question: {query}"""
    
    def _extract_sources(self, relevant_chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract comprehensive source information from relevant chunks."""
        sources = []
        
        for i, chunk in enumerate(relevant_chunks, 1):
            metadata = chunk.get('metadata', {})
            similarity = chunk.get('similarity_score', 0)
            
            source_info = {
                "rank": i,
                "filename": metadata.get('filename', 'Unknown'),
                "source_path": metadata.get('source', 'Unknown'),
                "chunk_id": metadata.get('chunk_id', 0),
                "file_type": metadata.get('file_type', 'Unknown'),
                "similarity_score": similarity,
                "content_preview": chunk.get('content', '')[:200] + "..." if len(chunk.get('content', '')) > 200 else chunk.get('content', ''),
                "is_complete_section": metadata.get('is_complete_section', False),
                "chunk_chars": metadata.get('chunk_chars', 0),
                "chunk_lines": metadata.get('chunk_lines', 0),
                "start_pos": metadata.get('start_pos', 0),
                "end_pos": metadata.get('end_pos', 0)
            }
            
            # Add PDF-specific information
            if metadata.get('file_type') == 'pdf':
                source_info.update({
                    "estimated_page": metadata.get('estimated_page'),
                    "total_pages": metadata.get('total_pages')
                })
            
            # Add retrieval metadata
            source_info.update({
                "retrieval_rank": chunk.get('retrieval_rank', i),
                "query": chunk.get('query', '')
            })
            
            sources.append(source_info)
        
        # Sort sources by similarity score (highest first)
        sources.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return sources
    
    def _determine_confidence(self, relevant_chunks: List[Dict[str, Any]]) -> str:
        """Determine confidence level based on similarity scores and chunk quality."""
        if not relevant_chunks:
            return "low"
        
        # Calculate average similarity score
        scores = [chunk.get('similarity_score', 0) for chunk in relevant_chunks]
        avg_score = sum(scores) / len(scores)
        max_score = max(scores)
        
        # Get chunk quality indicators
        complete_sections = sum(1 for chunk in relevant_chunks 
                              if chunk.get('metadata', {}).get('is_complete_section', False))
        total_chunks = len(relevant_chunks)
        section_completeness = complete_sections / total_chunks if total_chunks > 0 else 0
        
        # Determine confidence based on multiple factors
        threshold = settings.SIMILARITY_THRESHOLD
        
        # High confidence: high scores and good chunk quality
        if (avg_score >= threshold + 0.2 and 
            max_score >= 0.8 and 
            section_completeness >= 0.6):
            return "high"
        
        # Medium confidence: moderate scores or mixed quality
        elif (avg_score >= threshold or 
              max_score >= 0.6 or 
              section_completeness >= 0.4):
            return "medium"
        
        # Low confidence: poor scores and quality
        else:
            return "low"
    
    def _generate_reasoning_steps(self, query: str, relevant_chunks: List[Dict[str, Any]], confidence: str) -> List[str]:
        """Generate reasoning steps explaining the answer generation process."""
        steps = []
        
        # Step 1: Query analysis
        steps.append(f"Analyzed query: '{query}'")
        
        # Step 2: Retrieval summary
        total_chunks = len(relevant_chunks)
        avg_similarity = sum(chunk.get('similarity_score', 0) for chunk in relevant_chunks) / total_chunks if total_chunks > 0 else 0
        steps.append(f"Retrieved {total_chunks} relevant document chunks with average similarity score: {avg_similarity:.3f}")
        
        # Step 3: Source analysis
        if relevant_chunks:
            top_source = relevant_chunks[0]
            top_filename = top_source.get('metadata', {}).get('filename', 'Unknown')
            top_score = top_source.get('similarity_score', 0)
            steps.append(f"Top source: {top_filename} (similarity: {top_score:.3f})")
        
        # Step 4: Confidence reasoning
        if confidence == "high":
            steps.append("High confidence due to strong semantic similarity and complete context coverage")
        elif confidence == "medium":
            steps.append("Medium confidence due to moderate similarity scores or partial context coverage")
        else:
            steps.append("Low confidence due to weak semantic similarity or limited context")
        
        # Step 5: Answer generation
        steps.append(f"Generated answer using {self.model} based on retrieved context")
        
        return steps
