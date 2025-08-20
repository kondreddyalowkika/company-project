# Docker Setup Guide

This guide explains how to run the RAG System using Docker and Docker Compose.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 2GB RAM available for containers

## Quick Start

### 1. Environment Setup

Create a `.env` file in the project root:

```bash
# Copy the example environment file
cp env.example .env

# Edit the .env file with your configuration
# At minimum, set your Groq API key:
GROQ_API_KEY=your_groq_api_key_here
```

### 2. Build and Run

```bash
# Build and start the services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

### 3. Access the API

- **API**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Configuration

### Environment Variables

The following environment variables can be configured in your `.env` file:

```env
# Groq API Configuration
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=llama3-8b-8192
TEXT_EMBEDDING_MODEL=text-embedding-3-large

# RAG System Settings
EMBEDDING_DIMENSION=3072
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5
SIMILARITY_THRESHOLD=0.6
MAX_TOKENS=1000
TEMPERATURE=0.1

# Application Settings
HOST=0.0.0.0
PORT=8000
DEBUG=false
LOG_LEVEL=info
```

### Volume Mounts

- `./data/documents:/app/data/documents:ro` - Document storage (read-only)
- `./data/vector_store:/app/data/vector_store` - Vector store persistence
- `./logs:/app/logs` - Application logs

## Docker Commands

### Basic Operations

```bash
# Start services
docker-compose up

# Start in background
docker-compose up -d

# Stop services
docker-compose down

# Rebuild and start
docker-compose up --build

# View logs
docker-compose logs -f rag-api

# Execute commands in container
docker-compose exec rag-api bash
```

### Development

```bash
# Build only
docker-compose build

# Start with file watching (development)
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Run tests in container
docker-compose exec rag-api python -m pytest

# Check container health
docker-compose ps
```

### Production

```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d

# Scale the API service
docker-compose up -d --scale rag-api=3
```

## Document Management

### Adding Documents

1. Place your documents in the `./data/documents/` directory
2. Supported formats: `.txt`, `.pdf`
3. Restart the container to reload documents:

```bash
docker-compose restart rag-api
```

### Document Reload API

You can also reload documents via the API:

```bash
curl -X POST http://localhost:8000/reload
```

## Troubleshooting

### Common Issues

1. **Port 8000 already in use**
   ```bash
   # Change the port in docker-compose.yml
   ports:
     - "8001:8000"  # Use port 8001 instead
   ```

2. **Permission denied for volumes**
   ```bash
   # Fix permissions
   sudo chown -R $USER:$USER data/
   ```

3. **Out of memory errors**
   ```bash
   # Increase Docker memory limit in Docker Desktop
   # Or reduce FAISS index size in configuration
   ```

### Logs and Debugging

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs rag-api

# Follow logs in real-time
docker-compose logs -f

# Debug container
docker-compose exec rag-api bash
```

### Health Checks

```bash
# Check service health
curl http://localhost:8000/health

# Check system status
curl http://localhost:8000/status

# Docker health status
docker-compose ps
```

## Performance Tuning

### Memory Optimization

```yaml
# In docker-compose.yml, add memory limits
services:
  rag-api:
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
```

### CPU Optimization

```yaml
# Limit CPU usage
services:
  rag-api:
    deploy:
      resources:
        limits:
          cpus: '2.0'
```

## Security Considerations

1. **Environment Variables**: Never commit `.env` files with secrets
2. **Network Security**: Use nginx reverse proxy for production
3. **SSL/TLS**: Configure HTTPS in nginx for production
4. **API Rate Limiting**: Configured in nginx.conf
5. **Container Security**: Runs as non-root user

## Monitoring

### Health Checks

The container includes built-in health checks:

```bash
# Check health status
docker inspect --format='{{.State.Health.Status}}' rag-system-api
```

### Metrics

For production monitoring, consider adding:

- Prometheus metrics endpoint
- Grafana dashboards
- Log aggregation (ELK stack)
- APM tools (New Relic, DataDog)

## Backup and Recovery

### Vector Store Backup

```bash
# Backup vector store
docker-compose exec rag-api tar -czf /tmp/vector_store_backup.tar.gz /app/data/vector_store/
docker cp rag-system-api:/tmp/vector_store_backup.tar.gz ./backups/
```

### Document Backup

```bash
# Documents are already persisted in ./data/documents/
tar -czf documents_backup.tar.gz data/documents/
```

## Development Workflow

1. Make code changes
2. Rebuild container: `docker-compose build`
3. Restart services: `docker-compose up -d`
4. Test changes: `curl http://localhost:8000/health`
5. View logs: `docker-compose logs -f rag-api`

## Production Deployment

1. Set up proper SSL certificates
2. Configure nginx reverse proxy
3. Set up monitoring and logging
4. Configure backup strategies
5. Set resource limits
6. Use Docker Swarm or Kubernetes for orchestration
