# RAG System with FastAPI and Groq

A FastAPI-based backend for a simple RAG (Retrieval-Augmented Generation) system that uses Groq API for embeddings and LLM calls, with a local FAISS vector store for document retrieval.

## Features

- **Enhanced Document Processing**: Supports both `.txt` and `.pdf` files with comprehensive metadata
- **Intelligent Chunking**: Section-aware text splitting that maintains document coherence
- **PDF Page Tracking**: Automatic page number estimation and metadata extraction
- **Vector Storage**: Local FAISS vector store for efficient similarity search
- **Groq Integration**: Uses Groq API for embeddings and LLM generation
- **RESTful API**: FastAPI endpoints for querying and system management
- **Docker Support**: Containerized application for easy deployment
- **Background Processing**: Asynchronous document reloading
- **Advanced Metadata**: Rich chunk metadata including section boundaries and file information

## Project Structure

```
project/
├── app/
│   ├── main.py          # FastAPI application and endpoints
│   ├── rag.py           # Main RAG system orchestrator
│   ├── retrieval.py     # Document retrieval and vector store management
│   ├── generation.py    # LLM answer generation
│   ├── utils.py         # Utility functions for document processing
│   └── config.py        # Configuration and environment variables
├── data/
│   ├── documents/       # Place your .txt and .pdf files here
│   └── vector_store/    # FAISS index storage (auto-created)
├── Dockerfile           # Docker container configuration
├── docker-compose.yml   # Docker Compose configuration
├── .dockerignore        # Docker ignore file
├── nginx.conf           # Nginx reverse proxy configuration
├── docker-run.sh        # Docker management script (Linux/Mac)
├── docker-run.bat       # Docker management script (Windows)
├── docker-setup.md      # Detailed Docker setup guide
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Prerequisites

- Python 3.11+
- Groq API key
- Docker (optional)

## Setup

### Option 1: Docker Setup (Recommended)

#### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 2GB RAM available

#### Quick Start
```bash
# Create environment file
cp env.example .env
# Edit .env with your Groq API key

# Build and start services
docker-compose up --build

# Or use the helper script (Linux/Mac)
./docker-run.sh start

# Or use the helper script (Windows)
docker-run.bat start
```

#### Access the API
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

#### Docker Commands
```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f rag-api

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up --build

# Update documents
curl -X POST http://localhost:8000/reload
```

### Option 2: Local Python Setup

#### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# Groq API Configuration
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama3-8b-8192

# Text Embedding Model
TEXT_EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_DIMENSION=3072

# Vector Store Configuration
VECTOR_STORE_PATH=./data/vector_store
DOCUMENTS_PATH=./data/documents
VECTOR_DB_TYPE=FAISS

# RAG Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5

# Embedding Processing
EMBEDDING_BATCH_SIZE=10
SIMILARITY_THRESHOLD=0.6

# LLM Generation Settings
MAX_TOKENS=1000
TEMPERATURE=0.1

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Logging and Debugging
DEBUG=false
LOG_LEVEL=INFO
```

### 3. Add Documents

Place your `.txt` and `.pdf` files in the `data/documents/` directory.

### 4. Run the Application

```bash
# Run directly with Python
python -m uvicorn app.main:app --reload

# Or run the main file
python app/main.py
```

The API will be available at `http://localhost:8000`

## Docker Deployment

### Build and Run

```bash
# Build the Docker image
docker build -t rag-system .

# Run the container
docker run -p 8000:8000 \
  -e GROQ_API_KEY=your_api_key \
  -v $(pwd)/data:/app/data \
  rag-system
```

## API Endpoints

### Health and Status

- `GET /` - API information
- `GET /health` - Health check
- `GET /status` - RAG system status

### Query

- `POST /query` - Query the RAG system

**Request Body:**
```json
{
  "query": "What is the main topic of the documents?",
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "Based on the documents...",
  "reasoning_steps": [
    "Analyzed query: 'What is the main topic of the documents?'",
    "Retrieved 1 relevant document chunks with average similarity score: 0.850",
    "Top source: document1.txt (similarity: 0.850)",
    "High confidence due to strong semantic similarity and complete context coverage",
    "Generated answer using llama3-8b-8192 based on retrieved context"
  ],
  "citations": [
    {
      "filename": "document1.txt",
      "page": null,
      "chunk_id": 0,
      "similarity_score": 0.85,
      "content_preview": "This document discusses..."
    }
  ],
  "retrieval_time_ms": 150,
  "generation_time_ms": 2500,
  "total_time_ms": 2650,
  "query": "What is the main topic of the documents?",
  "model_used": "llama3-8b-8192",
  "confidence": "high"
}
```

### Document Management

- `POST /reload` - Reload documents and recreate vector store
- `GET /reload/status` - Check reload status

## Usage Examples

### Python Client

```python
import requests

# Query the RAG system
response = requests.post("http://localhost:8000/query", json={
    "question": "What are the key findings?",
    "top_k": 3
})

print(response.json()["answer"])
```

### cURL

```bash
# Query endpoint
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic?", "top_k": 5}'

# Check system status
curl "http://localhost:8000/status"

# Reload documents
curl -X POST "http://localhost:8000/reload"
```

## Configuration Options

### API and Model Configuration

- `GROQ_API_KEY`: Your Groq API key (required)
- `GROQ_MODEL`: LLM model for generation (default: `llama3-8b-8192`)
- `TEXT_EMBEDDING_MODEL`: Text embedding model (default: `text-embedding-3-large`)
- `EMBEDDING_DIMENSION`: Dimension of embeddings (default: 3072 for text-embedding-3-large)

### Vector Store Configuration

- `VECTOR_DB_TYPE`: Vector database type (default: `FAISS`)
- `VECTOR_STORE_PATH`: Path to store FAISS index
- `DOCUMENTS_PATH`: Path to document directory

### RAG Processing Parameters

- `CHUNK_SIZE`: Maximum size of text chunks (default: 1000)
- `CHUNK_OVERLAP`: Overlap between consecutive chunks (default: 200)
- `TOP_K_RETRIEVAL`: Number of top chunks to retrieve (default: 5)
- `EMBEDDING_BATCH_SIZE`: Batch size for embedding creation (default: 10)
- `SIMILARITY_THRESHOLD`: Minimum similarity score for confidence (default: 0.6)

### LLM Generation Settings

- `MAX_TOKENS`: Maximum tokens for LLM responses (default: 1000)
- `TEMPERATURE`: Creativity level for LLM (default: 0.1)

### Server and Logging

- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `DEBUG`: Enable debug mode (default: false)
- `LOG_LEVEL`: Logging level (default: INFO)

### Supported Groq Models

**LLM Models:**
- `llama3-8b-8192` (default)
- `llama3-70b-8192`
- `mixtral-8x7b-32768`
- `gemma2-9b-it`

**Embedding Models:**
- `text-embedding-3-small` (1536 dimensions)
- `text-embedding-3-large` (3072 dimensions)

## Troubleshooting

### Common Issues

1. **Groq API Key Error**
   - Ensure `GROQ_API_KEY` is set in your `.env` file
   - Verify the API key is valid and has sufficient credits

2. **No Documents Found**
   - Check that files are placed in `data/documents/`
   - Ensure files have `.txt` or `.pdf` extensions
   - Verify file permissions

3. **Vector Store Errors**
   - Delete the `data/vector_store/` directory to recreate
   - Check available disk space

4. **Memory Issues**
   - Reduce `CHUNK_SIZE` for large documents
   - Process documents in smaller batches

### Logs

The application provides detailed logging for debugging:
- Document loading progress
- Embedding creation status
- Vector store operations
- Query processing details

## Enhanced Utils Functionality

### Document Loading
- **Text Files**: Loaded with character count, line count, and file metadata
- **PDF Files**: Enhanced with page-level metadata, character counts per page, and automatic page estimation
- **Metadata Extraction**: Automatic detection of file type, source path, and content statistics

### Intelligent Chunking
- **Section Awareness**: Detects natural section boundaries (headers, numbered lists, titles)
- **Coherence Preservation**: Maintains document structure and logical flow
- **Flexible Sizing**: Configurable chunk size with intelligent sentence boundary detection
- **Overlap Control**: Configurable overlap between chunks for context continuity

### Rich Metadata
- **Chunk Information**: Position tracking, character count, line count, section completion status
- **Source Tracking**: File information, chunk ID, total chunks per document
- **PDF Features**: Page estimation, total page count, page-level metadata
- **Section Analysis**: Complete vs. partial section identification

### Analysis Tools
- **Chunk Summary**: Comprehensive statistics including file type distribution and section analysis
- **Boundary Detection**: Automatic identification of document structure and section breaks
- **Performance Metrics**: Average chunk size, total content analysis, and distribution statistics

## Enhanced Retrieval Functionality

### FAISS Vector Store
- **Index Creation**: Automatic FAISS index creation with optimal configuration for semantic search
- **Vector Storage**: Efficient storage of document chunk embeddings with metadata
- **Index Type**: Uses `IndexFlatIP` for inner product similarity (optimal for cosine similarity)
- **Normalization**: Automatic L2 normalization for consistent similarity scoring

### Groq Embedding Integration
- **Batch Processing**: Configurable batch size for efficient API usage
- **Error Handling**: Graceful fallback to zero vectors for failed embeddings
- **Dimension Validation**: Automatic validation of embedding dimensions
- **Model Configuration**: Support for different Groq embedding models

### Advanced Retrieval
- **Semantic Search**: Query embedding and similarity-based retrieval
- **Top-K Results**: Configurable number of relevant chunks returned
- **Score Ranking**: Automatic ranking by similarity score
- **Metadata Enrichment**: Enhanced chunk information with retrieval context

### Persistence and Caching
- **Vector Store Persistence**: FAISS index saved to disk for reuse
- **Metadata Persistence**: Separate storage of chunk metadata and content
- **Fast Reloading**: Quick restoration of existing vector stores
- **Data Integrity**: Validation of stored data consistency

### Performance Features
- **Efficient Search**: FAISS provides fast similarity search for large datasets
- **Memory Optimization**: Separate storage of vectors and metadata
- **Batch Operations**: Optimized embedding creation and storage
- **Scalability**: Designed to handle large document collections

## Enhanced API Functionality

### FastAPI Application
- **Modern Web Framework**: Built with FastAPI for high performance and automatic documentation
- **CORS Support**: Cross-origin request handling for web applications
- **Request Validation**: Automatic validation using Pydantic models
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **API Documentation**: Automatic OpenAPI/Swagger documentation at `/docs`

### Enhanced Query Endpoint
- **Input Format**: JSON with `query` string and optional `top_k` parameter
- **Response Structure**: Comprehensive response with answer, reasoning, and citations
- **Timing Measurements**: Detailed timing for retrieval, generation, and total processing
- **Citation Format**: Clean citation structure with filename, page, and chunk information
- **Performance Metrics**: Real-time performance monitoring and optimization insights

### Health and Monitoring
- **Health Check**: `/health` endpoint for system monitoring and load balancers
- **Status Endpoint**: `/status` for comprehensive system status and configuration
- **Real-time Metrics**: Live performance and system health information
- **Monitoring Ready**: Designed for integration with monitoring systems

## Enhanced Generation Functionality

### Groq LLM Integration
- **Model Selection**: Uses `llama3-8b-8192` by default with configurable alternatives
- **API Integration**: Direct integration with Groq's chat completions API
- **Error Handling**: Graceful fallback and comprehensive error reporting
- **Response Processing**: Automatic extraction and formatting of LLM responses

### Prompt Engineering
- **Exact Template**: Implements the requested prompt format precisely
- **Context Preparation**: Rich source information with metadata and relevance scores
- **Source Attribution**: Automatic source numbering and citation support
- **Query Integration**: Seamless integration of user questions with retrieved context

### Confidence Scoring
- **Multi-Factor Analysis**: Considers similarity scores, chunk quality, and section completeness
- **Threshold-Based**: Configurable confidence levels (high/medium/low)
- **Quality Indicators**: Evaluates chunk completeness and semantic relevance
- **Dynamic Assessment**: Adapts confidence based on available context quality

### Reasoning and Transparency
- **Step-by-Step Reasoning**: Detailed explanation of the answer generation process
- **Query Analysis**: Clear breakdown of how the query was processed
- **Retrieval Summary**: Comprehensive overview of retrieved chunks and scores
- **Source Analysis**: Detailed examination of top sources and their relevance
- **Confidence Explanation**: Clear reasoning behind confidence level assignment

### Enhanced Source Management
- **Rich Metadata**: Comprehensive source information including file details and chunk analysis
- **PDF Support**: Page estimation, total pages, and PDF-specific metadata
- **Ranking System**: Automatic sorting by similarity score and relevance
- **Content Preview**: Intelligent content snippets for source identification
- **Retrieval Context**: Full retrieval metadata including rank and query information

## Performance Considerations

- **Embedding Creation**: Initial setup may take time for large document collections
- **Vector Store**: FAISS provides fast similarity search for large datasets
- **Caching**: Vector store is persisted and reused across restarts
- **Batch Processing**: Embeddings are created in batches to optimize API usage
- **Section Detection**: Intelligent chunking reduces context fragmentation and improves retrieval quality

## Security Notes

- Keep your Groq API key secure
- Consider implementing authentication for production use
- Validate and sanitize user inputs
- Monitor API usage and costs

## Testing and Demonstration

### Basic Testing
```bash
# Run the test suite
python test_rag.py
```

### Enhanced Functionality Demo
```bash
# Explore the enhanced utils functionality
python demo_utils.py
```

This demo script showcases:
- Enhanced document loading with metadata
- Intelligent chunking with section awareness
- PDF page tracking and estimation
- Rich chunk metadata and analysis
- Section boundary detection

### Retrieval System Testing
```bash
# Test the enhanced retrieval functionality
python test_retrieval.py
```

This test script verifies:
- FAISS index creation with Groq embeddings
- Document chunk storage and metadata management
- Semantic search and retrieval functionality
- Vector store persistence and reloading
- Embedding quality and similarity scoring

### Generation System Testing
```bash
# Test the enhanced generation functionality
python test_generation.py
```

This test script verifies:
- Groq LLM integration with llama3-8b-8192 model
- Exact prompt template implementation
- Enhanced confidence scoring with multiple factors
- Comprehensive reasoning steps generation
- Rich source metadata extraction
- Source ranking and sorting

### API Testing
```bash
# Test the enhanced API functionality
python test_api.py
```

This test script verifies:
- FastAPI application with proper middleware
- Enhanced /query endpoint with timing measurements
- New response format with citations and reasoning steps
- Proper error handling and validation
- Health endpoint for monitoring
- Comprehensive data models with Pydantic

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.