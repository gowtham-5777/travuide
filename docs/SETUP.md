# Travuide Setup Guide

## Prerequisites

Before setting up Travuide, ensure you have the following installed:

- **Python 3.11+**: Download from [python.org](https://python.org)
- **PostgreSQL**: Install from [postgresql.org](https://postgresql.org) or use a cloud service
- **Node.js 18+**: Download from [nodejs.org](https://nodejs.org)
- **Ollama**: For local AI models (optional, download from [ollama.ai](https://ollama.ai))

## Backend Setup

### 1. Clone and Navigate
```bash
git clone <repository-url>
cd travuide/backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Database Setup
```bash
# Create PostgreSQL database
createdb travuide

# Run migrations
alembic upgrade head
```

### 6. AI Setup (Optional)
```bash
# Install Ollama and pull models
ollama pull llama3.2:3b
```

### 7. Run Backend
```bash
uvicorn main:app --reload
```

Backend will be available at `http://localhost:8000`

## Frontend Setup

### 1. Navigate to Frontend
```bash
cd ../frontend
```

### 2. Install Dependencies
```bash
npm install
```

### 3. Run Development Server
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## API Keys Setup

### Required for Full Functionality
1. **Google Maps API**: Enable Places API, Directions API, Geocoding API
2. **Amadeus API**: Sign up for developer account
3. **Ollama**: Local setup (no API key needed)

### Optional
- **Redis**: For caching (local or cloud)

## Testing the Setup

### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation

## Troubleshooting

### Common Issues

**Database Connection Error**
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists: `createdb travuide`

**Ollama Not Found**
- Install Ollama: `curl -fsSL https://ollama.ai/install.sh | sh`
- Pull model: `ollama pull llama3.2:3b`
- Check OLLAMA_BASE_URL in .env

**Port Already in Use**
- Backend: Change port in uvicorn command
- Frontend: Next.js will auto-assign available port

**Import Errors**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Development Workflow

1. **Backend Changes**: Restart uvicorn server
2. **Frontend Changes**: Hot reload enabled
3. **Database Changes**: Create new migration with `alembic revision -m "message"`
4. **AI Model Changes**: Update OLLAMA_MODEL in .env and restart services

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for production setup instructions.