#!/usr/bin/env python3
"""
Demonstration script for the enhanced utils.py functionality.
Shows document loading, chunking, and metadata extraction.
"""

import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.utils import (
    load_documents, 
    create_document_chunks, 
    get_chunk_summary,
    Document
)

def demo_document_loading():
    """Demonstrate enhanced document loading."""
    print("🔍 Document Loading Demo")
    print("=" * 50)
    
    documents = load_documents("./data/documents")
    
    for i, doc in enumerate(documents, 1):
        print(f"\n📄 Document {i}: {doc.metadata['filename']}")
        print(f"   Type: {doc.metadata['file_type']}")
        print(f"   Characters: {doc.metadata['total_chars']}")
        print(f"   Lines: {doc.metadata['total_lines']}")
        
        if doc.metadata['file_type'] == 'pdf':
            print(f"   Pages: {doc.metadata['total_pages']}")
            print(f"   Page Metadata: {len(doc.metadata['page_metadata'])} pages")
        
        # Show first 100 characters
        preview = doc.text[:100].replace('\n', ' ').strip()
        print(f"   Preview: {preview}...")

def demo_chunking():
    """Demonstrate enhanced chunking with section awareness."""
    print("\n\n✂️  Document Chunking Demo")
    print("=" * 50)
    
    documents = load_documents("./data/documents")
    chunks = create_document_chunks(documents, 800, 100)
    
    print(f"Created {len(chunks)} chunks from {len(documents)} documents")
    
    # Show detailed chunk information
    for i, chunk in enumerate(chunks[:5], 1):  # Show first 5 chunks
        metadata = chunk['metadata']
        print(f"\n📝 Chunk {i}:")
        print(f"   Source: {metadata['filename']}")
        print(f"   Chunk ID: {metadata['chunk_id']}")
        print(f"   Characters: {metadata['chunk_chars']}")
        print(f"   Lines: {metadata['chunk_lines']}")
        print(f"   Complete Section: {metadata['is_complete_section']}")
        print(f"   Position: {metadata['start_pos']} - {metadata['end_pos']}")
        
        if metadata['file_type'] == 'pdf':
            print(f"   Estimated Page: {metadata.get('estimated_page', 'N/A')}")
        
        # Show chunk content preview
        content = chunk['content'][:150].replace('\n', ' ').strip()
        print(f"   Content: {content}...")

def demo_chunk_summary():
    """Demonstrate chunk summary functionality."""
    print("\n\n📊 Chunk Summary Demo")
    print("=" * 50)
    
    documents = load_documents("./data/documents")
    chunks = create_document_chunks(documents, 800, 100)
    
    summary = get_chunk_summary(chunks)
    
    print("Chunk Analysis Summary:")
    print(f"   Total Chunks: {summary['total_chunks']}")
    print(f"   Total Characters: {summary['total_characters']}")
    print(f"   Total Lines: {summary['total_lines']}")
    print(f"   Complete Sections: {summary['complete_sections']}")
    print(f"   Average Chunk Size: {summary['average_chunk_size']:.1f} characters")
    
    print(f"\nFile Type Distribution:")
    for file_type, count in summary['file_type_distribution'].items():
        print(f"   {file_type.upper()}: {count} chunks")

def demo_section_boundaries():
    """Demonstrate section boundary detection."""
    print("\n\n🎯 Section Boundary Detection Demo")
    print("=" * 50)
    
    from app.utils import find_section_boundaries
    
    # Load a document and show section boundaries
    documents = load_documents("./data/documents")
    if documents:
        doc = documents[0]
        boundaries = find_section_boundaries(doc.text)
        
        print(f"Document: {doc.metadata['filename']}")
        print(f"Total length: {len(doc.text)} characters")
        print(f"Found {len(boundaries)} section boundaries")
        
        # Show some section boundaries
        for i, boundary in enumerate(boundaries[:5]):
            start = max(0, boundary - 20)
            end = min(len(doc.text), boundary + 20)
            context = doc.text[start:end].replace('\n', ' ')
            print(f"   Boundary {i}: Position {boundary} - Context: ...{context}...")

def main():
    """Run all demonstrations."""
    print("🚀 Enhanced Utils.py Functionality Demo")
    print("=" * 60)
    
    try:
        demo_document_loading()
        demo_chunking()
        demo_chunk_summary()
        demo_section_boundaries()
        
        print("\n" + "=" * 60)
        print("✅ All demonstrations completed successfully!")
        print("\nKey Features Demonstrated:")
        print("• Enhanced document loading with metadata")
        print("• PDF page tracking and estimation")
        print("• Section-aware chunking for coherence")
        print("• Comprehensive chunk metadata")
        print("• Section boundary detection")
        print("• Chunk analysis and summarization")
        
    except Exception as e:
        print(f"\n❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
