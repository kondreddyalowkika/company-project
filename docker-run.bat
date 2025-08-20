@echo off
REM Docker run script for RAG System (Windows)
REM This script provides easy commands to manage the Docker containers

setlocal enabledelayedexpansion

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Get command
set COMMAND=%1
if "%COMMAND%"=="" set COMMAND=help

REM Execute command
if "%COMMAND%"=="build" goto build
if "%COMMAND%"=="start" goto start
if "%COMMAND%"=="stop" goto stop
if "%COMMAND%"=="restart" goto restart
if "%COMMAND%"=="logs" goto logs
if "%COMMAND%"=="status" goto status
if "%COMMAND%"=="clean" goto clean
if "%COMMAND%"=="update-docs" goto update_docs
if "%COMMAND%"=="shell" goto shell
if "%COMMAND%"=="help" goto help
goto unknown

:build
echo === Building Docker Image ===
echo [INFO] Creating necessary directories...
if not exist "data\documents" mkdir "data\documents"
if not exist "data\vector_store" mkdir "data\vector_store"
if not exist "logs" mkdir "logs"

echo [INFO] Building RAG System Docker image...
docker-compose build --no-cache
if %errorlevel% equ 0 (
    echo [INFO] Build completed successfully!
) else (
    echo [ERROR] Build failed!
    exit /b 1
)
goto end

:start
echo === Starting RAG System ===
echo [INFO] Checking for .env file...
if not exist ".env" (
    echo [WARNING] .env file not found. Creating from env.example...
    if exist "env.example" (
        copy "env.example" ".env" >nul
        echo [INFO] .env file created. Please edit it with your configuration.
    ) else (
        echo [ERROR] env.example file not found. Please create a .env file manually.
        exit /b 1
    )
)

echo [INFO] Creating necessary directories...
if not exist "data\documents" mkdir "data\documents"
if not exist "data\vector_store" mkdir "data\vector_store"
if not exist "logs" mkdir "logs"

echo [INFO] Starting RAG System services...
docker-compose up -d
if %errorlevel% equ 0 (
    echo [INFO] Services started successfully!
    echo [INFO] API available at: http://localhost:8000
    echo [INFO] API Documentation: http://localhost:8000/docs
    echo [INFO] Health Check: http://localhost:8000/health
) else (
    echo [ERROR] Failed to start services!
    exit /b 1
)
goto end

:stop
echo === Stopping RAG System ===
echo [INFO] Stopping RAG System services...
docker-compose down
if %errorlevel% equ 0 (
    echo [INFO] Services stopped successfully!
) else (
    echo [ERROR] Failed to stop services!
    exit /b 1
)
goto end

:restart
echo === Restarting RAG System ===
call :stop
call :start
goto end

:logs
echo === RAG System Logs ===
if "%2"=="-f" (
    echo [INFO] Following logs (Ctrl+C to exit)...
    docker-compose logs -f
) else (
    docker-compose logs
)
goto end

:status
echo === RAG System Status ===
echo [INFO] Container status:
docker-compose ps

echo.
echo [INFO] Health check:
curl -s http://localhost:8000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ API is healthy
) else (
    echo ✗ API is not responding
)
goto end

:clean
echo === Cleaning Up ===
echo [WARNING] This will remove all containers, images, and volumes.
set /p response="Are you sure? (y/N): "
if /i "!response!"=="y" (
    echo [INFO] Stopping and removing containers...
    docker-compose down -v --rmi all
    
    echo [INFO] Removing unused Docker resources...
    docker system prune -f
    
    echo [INFO] Cleanup completed!
) else (
    echo [INFO] Cleanup cancelled.
)
goto end

:update_docs
echo === Updating Documents ===
echo [INFO] Reloading documents via API...
curl -s -X POST http://localhost:8000/reload >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Documents reloaded successfully
) else (
    echo [WARNING] API reload failed. Restarting container...
    docker-compose restart rag-api
    echo [INFO] Container restarted. Documents will be reloaded on startup.
)
goto end

:shell
echo === Container Shell Access ===
echo [INFO] Opening shell in RAG API container...
docker-compose exec rag-api bash
goto end

:help
echo === RAG System Docker Management ===
echo.
echo Usage: %0 [COMMAND]
echo.
echo Commands:
echo   build       Build the Docker image
echo   start       Start the services
echo   stop        Stop the services
echo   restart     Restart the services
echo   logs        Show logs (use -f to follow)
echo   status      Show service status and health
echo   clean       Clean up containers, images, and volumes
echo   update-docs Reload documents
echo   shell       Open shell in container
echo   help        Show this help message
echo.
echo Examples:
echo   %0 build           # Build the image
echo   %0 start           # Start services
echo   %0 logs -f         # Follow logs
echo   %0 status          # Check status
goto end

:unknown
echo [ERROR] Unknown command: %COMMAND%
call :help
exit /b 1

:end
endlocal
