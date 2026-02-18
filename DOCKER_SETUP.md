# Docker Setup Guide

This project uses Docker and Docker Compose to containerize both the frontend and backend services.

## Prerequisites

- Docker Desktop installed ([Download here](https://www.docker.com/products/docker-desktop))
- Docker Compose (usually comes with Docker Desktop)

## Project Structure

```
backend/app/
├── Dockerfile           # Backend container configuration
├── docker-compose.yml   # Orchestrates both frontend and backend
├── requirements.txt     # Python dependencies
└── main.py

frontend/
├── Dockerfile          # Frontend container configuration
├── package.json        # Node.js dependencies
└── src/
```

## Quick Start

### Building and Running with Docker Compose

From the `backend/app/` directory, run:

```bash
docker-compose up --build
```

This command will:
1. Build the backend Docker image (if not already built)
2. Build the frontend Docker image (if not already built)
3. Start both services
4. Create a network connecting them

### Access the Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### Stopping the Services

Press `Ctrl+C` in the terminal, or run:

```bash
docker-compose down
```

To also remove the volumes:

```bash
docker-compose down -v
```

## Individual Container Commands

### Backend Only

```bash
# Build backend image
docker build -t rag-backend ./app

# Run backend container
docker run -p 8000:8000 rag-backend
```

### Frontend Only

```bash
# Build frontend image
docker build -t rag-frontend ../frontend

# Run frontend container
docker run -p 3000:3000 rag-frontend
```

## Environment Variables

You can set environment variables in the `docker-compose.yml` file or create a `.env` file:

```env
REACT_APP_API_URL=http://localhost:8000
PYTHONUNBUFFERED=1
```

## Troubleshooting

### Port Already in Use

If port 3000 or 8000 is already in use, modify the `docker-compose.yml`:

```yaml
ports:
  - "3001:3000"  # Maps port 3001 on host to 3000 in container
  - "8001:8000"  # Maps port 8001 on host to 8000 in container
```

### Build Issues

Clear Docker cache and rebuild:

```bash
docker-compose build --no-cache
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Production Deployment

For production, consider:
1. Using environment variables for API URLs
2. Using a reverse proxy like Nginx
3. Adding proper error handling and logging
4. Using proper database setup instead of in-memory storage
5. Implementing authentication and authorization

