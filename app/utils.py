import os
import PyPDF2
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass

@dataclass
class Document:
    """Document object with text content and metadata."""
    text: str
    metadata: Dict[str, Any]

def load_text_file(file_path: str) -> Document:
    """Load text from a .txt file with metadata."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            metadata = {
                "source": str(file_path),
                "filename": Path(file_path).name,
                "file_type": "txt",
                "total_chars": len(content),
                "total_lines": content.count('\n') + 1
            }
            return Document(text=content, metadata=metadata)
    except Exception as e:
        print(f"Error loading text file {file_path}: {e}")
        return Document(text="", metadata={"error": str(e)})

def load_pdf_file(file_path: str) -> Document:
    """Load text from a .pdf file with page-level metadata."""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            pages = []
            page_metadata = []
            
            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                if page_text.strip():
                    pages.append(page_text)
                    page_metadata.append({
                        "page_number": page_num + 1,
                        "page_chars": len(page_text),
                        "page_lines": page_text.count('\n') + 1
                    })
            
            # Combine all pages
            full_text = "\n\n".join(pages)
            
            metadata = {
                "source": str(file_path),
                "filename": Path(file_path).name,
                "file_type": "pdf",
                "total_pages": len(pdf_reader.pages),
                "total_chars": len(full_text),
                "page_metadata": page_metadata
            }
            
            return Document(text=full_text, metadata=metadata)
            
    except Exception as e:
        print(f"Error loading PDF file {file_path}: {e}")
        return Document(text="", metadata={"error": str(e)})

def load_documents(documents_path: str) -> List[Document]:
    """Load all documents from the documents directory."""
    documents = []
    documents_dir = Path(documents_path)
    
    if not documents_dir.exists():
        print(f"Documents directory {documents_path} does not exist")
        return documents
    
    for file_path in documents_dir.rglob("*"):
        if file_path.is_file():
            doc = None
            if file_path.suffix.lower() == '.txt':
                doc = load_text_file(str(file_path))
            elif file_path.suffix.lower() == '.pdf':
                doc = load_pdf_file(str(file_path))
            
            if doc and doc.text.strip():
                documents.append(doc)
                print(f"Loaded {doc.metadata['filename']} ({len(doc.text)} characters)")
    
    return documents

def find_section_boundaries(text: str) -> List[int]:
    """Find natural section boundaries in text for better chunking."""
    boundaries = []
    
    # Common section indicators
    section_patterns = [
        r'\n\s*#+\s+',           # Markdown headers
        r'\n\s*\d+\.\s+',        # Numbered sections
        r'\n\s*[A-Z][A-Z\s]+\n', # ALL CAPS section titles
        r'\n\s*[A-Z][^.!?]*:\n', # Title followed by colon
        r'\n\s*[A-Z][^.!?]*\n',  # Title lines
        r'\n\s*[-=*]{3,}\n',     # Separator lines
    ]
    
    for pattern in section_patterns:
        matches = re.finditer(pattern, text, re.MULTILINE)
        for match in matches:
            boundaries.append(match.start())
    
    # Add start and end boundaries
    boundaries = [0] + sorted(set(boundaries)) + [len(text)]
    return sorted(set(boundaries))

def chunk_text_with_sections(text: str, chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
    """Split text into chunks while maintaining section-level coherence."""
    if len(text) <= chunk_size:
        return [{"text": text, "start_pos": 0, "end_pos": len(text)}]
    
    # Find natural section boundaries
    section_boundaries = find_section_boundaries(text)
    chunks = []
    
    for i in range(len(section_boundaries) - 1):
        section_start = section_boundaries[i]
        section_end = section_boundaries[i + 1]
        section_text = text[section_start:section_end].strip()
        
        if not section_text:
            continue
        
        # If section is smaller than chunk size, keep it as one chunk
        if len(section_text) <= chunk_size:
            chunks.append({
                "text": section_text,
                "start_pos": section_start,
                "end_pos": section_end,
                "is_complete_section": True
            })
        else:
            # Split large sections into smaller chunks
            section_chunks = _split_section_into_chunks(
                section_text, section_start, chunk_size, chunk_overlap
            )
            chunks.extend(section_chunks)
    
    return chunks

def _split_section_into_chunks(section_text: str, section_start: int, chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
    """Split a section into smaller chunks while maintaining sentence boundaries."""
    chunks = []
    start = 0
    
    while start < len(section_text):
        end = start + chunk_size
        
        # If this isn't the last chunk, try to break at a sentence boundary
        if end < len(section_text):
            # Look for sentence endings within the last 150 characters of the chunk
            search_start = max(start, end - 150)
            search_text = section_text[search_start:end]
            
            # Find the last sentence ending
            sentence_endings = ['.', '!', '?', '\n\n', '\n']
            last_ending = -1
            for ending in sentence_endings:
                pos = search_text.rfind(ending)
                if pos > last_ending:
                    last_ending = pos
            
            if last_ending != -1:
                end = search_start + last_ending + 1
        
        chunk_text = section_text[start:end].strip()
        if chunk_text:
            chunks.append({
                "text": chunk_text,
                "start_pos": section_start + start,
                "end_pos": section_start + end,
                "is_complete_section": False
            })
        
        start = end - chunk_overlap
        
        # Ensure we don't go backwards
        if start <= 0:
            start = end
    
    return chunks

def create_document_chunks(documents: List[Document], chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
    """Create chunks from documents with enhanced metadata."""
    chunks = []
    
    for doc in documents:
        if not doc.text.strip():
            continue
            
        # Create chunks with section awareness
        doc_chunks = chunk_text_with_sections(doc.text, chunk_size, chunk_overlap)
        
        for i, chunk in enumerate(doc_chunks):
            # Enhanced metadata
            chunk_metadata = {
                "source": doc.metadata["source"],
                "filename": doc.metadata["filename"],
                "file_type": doc.metadata["file_type"],
                "chunk_id": i,
                "total_chunks": len(doc_chunks),
                "start_pos": chunk["start_pos"],
                "end_pos": chunk["end_pos"],
                "is_complete_section": chunk.get("is_complete_section", False),
                "chunk_chars": len(chunk["text"]),
                "chunk_lines": chunk["text"].count('\n') + 1
            }
            
            # Add PDF-specific metadata if available
            if doc.metadata["file_type"] == "pdf":
                chunk_metadata.update({
                    "total_pages": doc.metadata["total_pages"],
                    "page_metadata": doc.metadata["page_metadata"]
                })
                
                # Estimate page number based on position
                estimated_page = _estimate_page_number(
                    chunk["start_pos"], 
                    doc.metadata["page_metadata"]
                )
                if estimated_page:
                    chunk_metadata["estimated_page"] = estimated_page
            
            chunks.append({
                "content": chunk["text"],
                "metadata": chunk_metadata
            })
    
    return chunks

def _estimate_page_number(char_position: int, page_metadata: List[Dict[str, Any]]) -> Optional[int]:
    """Estimate which page a character position belongs to."""
    if not page_metadata:
        return None
    
    cumulative_chars = 0
    for page_info in page_metadata:
        cumulative_chars += page_info["page_chars"] + 2  # +2 for page separators
        if char_position <= cumulative_chars:
            return page_info["page_number"]
    
    # If position is beyond all pages, return last page
    return page_metadata[-1]["page_number"] if page_metadata else None

def get_chunk_summary(chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Get a summary of all chunks for debugging and monitoring."""
    if not chunks:
        return {"total_chunks": 0}
    
    total_chars = sum(len(chunk["content"]) for chunk in chunks)
    total_lines = sum(chunk["metadata"]["chunk_lines"] for chunk in chunks)
    
    file_types = {}
    for chunk in chunks:
        file_type = chunk["metadata"]["file_type"]
        file_types[file_type] = file_types.get(file_type, 0) + 1
    
    complete_sections = sum(
        1 for chunk in chunks 
        if chunk["metadata"].get("is_complete_section", False)
    )
    
    return {
        "total_chunks": len(chunks),
        "total_characters": total_chars,
        "total_lines": total_lines,
        "file_type_distribution": file_types,
        "complete_sections": complete_sections,
        "average_chunk_size": total_chars / len(chunks) if chunks else 0
    }
