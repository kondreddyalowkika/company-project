#!/bin/bash

# Docker run script for RAG System
# This script provides easy commands to manage the Docker containers

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
}

# Check if .env file exists
check_env() {
    if [ ! -f .env ]; then
        print_warning ".env file not found. Creating from env.example..."
        if [ -f env.example ]; then
            cp env.example .env
            print_status ".env file created. Please edit it with your configuration."
        else
            print_error "env.example file not found. Please create a .env file manually."
            exit 1
        fi
    fi
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    mkdir -p data/documents data/vector_store logs
    
    # Create .gitkeep files
    touch data/documents/.gitkeep data/vector_store/.gitkeep logs/.gitkeep
}

# Build the Docker image
build() {
    print_header "Building Docker Image"
    check_docker
    create_directories
    
    print_status "Building RAG System Docker image..."
    docker-compose build --no-cache
    print_status "Build completed successfully!"
}

# Start the services
start() {
    print_header "Starting RAG System"
    check_docker
    check_env
    create_directories
    
    print_status "Starting RAG System services..."
    docker-compose up -d
    
    print_status "Services started successfully!"
    print_status "API available at: http://localhost:8000"
    print_status "API Documentation: http://localhost:8000/docs"
    print_status "Health Check: http://localhost:8000/health"
}

# Stop the services
stop() {
    print_header "Stopping RAG System"
    check_docker
    
    print_status "Stopping RAG System services..."
    docker-compose down
    print_status "Services stopped successfully!"
}

# Restart the services
restart() {
    print_header "Restarting RAG System"
    stop
    start
}

# View logs
logs() {
    print_header "RAG System Logs"
    check_docker
    
    if [ "$1" = "-f" ]; then
        print_status "Following logs (Ctrl+C to exit)..."
        docker-compose logs -f
    else
        docker-compose logs
    fi
}

# Check status
status() {
    print_header "RAG System Status"
    check_docker
    
    print_status "Container status:"
    docker-compose ps
    
    echo ""
    print_status "Health check:"
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ API is healthy${NC}"
    else
        echo -e "${RED}✗ API is not responding${NC}"
    fi
}

# Clean up
clean() {
    print_header "Cleaning Up"
    check_docker
    
    print_warning "This will remove all containers, images, and volumes. Are you sure? (y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_status "Stopping and removing containers..."
        docker-compose down -v --rmi all
        
        print_status "Removing unused Docker resources..."
        docker system prune -f
        
        print_status "Cleanup completed!"
    else
        print_status "Cleanup cancelled."
    fi
}

# Update documents
update_docs() {
    print_header "Updating Documents"
    check_docker
    
    print_status "Reloading documents via API..."
    if curl -s -X POST http://localhost:8000/reload > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Documents reloaded successfully${NC}"
    else
        print_warning "API reload failed. Restarting container..."
        docker-compose restart rag-api
        print_status "Container restarted. Documents will be reloaded on startup."
    fi
}

# Shell access
shell() {
    print_header "Container Shell Access"
    check_docker
    
    print_status "Opening shell in RAG API container..."
    docker-compose exec rag-api bash
}

# Show help
help() {
    print_header "RAG System Docker Management"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build       Build the Docker image"
    echo "  start       Start the services"
    echo "  stop        Stop the services"
    echo "  restart     Restart the services"
    echo "  logs        Show logs (use -f to follow)"
    echo "  status      Show service status and health"
    echo "  clean       Clean up containers, images, and volumes"
    echo "  update-docs Reload documents"
    echo "  shell       Open shell in container"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 build           # Build the image"
    echo "  $0 start           # Start services"
    echo "  $0 logs -f         # Follow logs"
    echo "  $0 status          # Check status"
}

# Main script logic
case "${1:-help}" in
    build)
        build
        ;;
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    logs)
        logs "$2"
        ;;
    status)
        status
        ;;
    clean)
        clean
        ;;
    update-docs)
        update_docs
        ;;
    shell)
        shell
        ;;
    help|--help|-h)
        help
        ;;
    *)
        print_error "Unknown command: $1"
        help
        exit 1
        ;;
esac
