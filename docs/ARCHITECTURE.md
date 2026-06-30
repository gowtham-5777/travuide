# Travuide System Architecture

## Overview

Travuide is a full-stack AI-powered travel guidance web application that combines Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), real-time public APIs, and deterministic backend logic to generate accurate, explainable, and actionable travel itineraries.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Layer                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Next.js 15+ (React + TypeScript + Tailwind CSS)       │ │
│  │                                                         │ │
│  │  • Landing Page (Value Proposition)                     │ │
│  │  • Authentication (Sign Up/Login)                       │ │
│  │  • Chat Interface (Message Bubbles, Typing Indicator)  │ │
│  │  • Itinerary Viewer (Day-wise Cards, CTA Buttons)      │ │
│  │  • Saved Itineraries (List & Filter)                    │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/REST API
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                 Backend Layer (FastAPI)                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Chat Handler (Intent Extraction + Context Memory)     │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  Itinerary Engine (Rule-based Logic)                    │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  Link Orchestrator (Redirect URL Generation)           │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  API Gateway (External Services Integration)           │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  Auth Service (JWT + Password Hashing)                 │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
          ┌───────────┼───────────┐
          │           │           │
          ▼           ▼           ▼
┌─────────────────┐ ┌─────────┐ ┌─────────────────┐
│   PostgreSQL    │ │  FAISS  │ │     Redis      │
│   (Users,       │ │  Vector │ │   (Caching)    │
│    Itineraries, │ │   DB    │ │                 │
│    Logs)        │ │         │ │                 │
└─────────────────┘ └─────────┘ └─────────────────┘
          ▲
          │
┌─────────────────────────────────────────────────────────────┐
│                 External APIs                               │
├─────────────────────────────────────────────────────────────┤
│  • Google Maps API (Places, Directions, Transit)           │
│  • Amadeus API (Hotels, Flights)                            │
│  • OpenWeather API (Weather Data)                           │
│  • LLM via Ollama (Local Inference)                         │
└─────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

### Frontend Layer
- **Presentation**: Clean, modern UI with chat-centric experience
- **State Management**: Client-side state for chat history, itineraries, and user auth
- **API Integration**: RESTful communication with backend
- **Responsive Design**: Desktop + mobile optimization

### Backend Layer
- **API Gateway**: Orchestrates external API calls (Google Maps, Amadeus)
- **Authentication**: JWT-based user management with secure password hashing
- **Business Logic**: Itinerary generation, link orchestration, user preferences
- **AI Integration**: RAG pipeline, LLM orchestration, intent extraction
- **Data Management**: Database operations, caching, logging

### AI Layer
- **Query Parser (LangChain)**: `ChatOpenAI` with Pydantic structured output → `ParsedTripRequest`; regex fallback when no API key
- **RAG Pipeline (LangChain)**: `DirectoryLoader`/`TextLoader` for markdown guides, `RecursiveCharacterTextSplitter`, `OpenAIEmbeddings` or `HuggingFaceEmbeddings`, `FAISS` vector store; keyword fallback when embeddings unavailable
- **Trip Orchestrator**: Single controller — parser → RAG → custom business logic (no agents/LangGraph)
- **Itinerary Engine**: Deterministic rule-based planning (Travel Intelligence, Recommendation, Optimizer, Cost, Generator)

### Data Layer
- **PostgreSQL**: Relational data (users, itineraries, logs)
- **FAISS**: Vector database for semantic search
- **Redis**: Caching layer for performance optimization

## Data Flow

### Trip Planning Flow
1. User sends natural language query via chat
2. `TripOrchestrator` invokes LangChain query parser → `ParsedTripRequest`
3. LangChain RAG retrieves relevant places from JSON knowledge base + markdown guides
4. Custom engines rank, optimize, estimate cost, and generate day-wise itinerary
5. External APIs enrich results (Google Maps distances, OpenWeather forecast)
6. Itinerary persisted and returned to frontend

### Authentication Flow
1. User registers/logs in via frontend
2. Backend validates credentials, generates JWT
3. Token stored in frontend, sent with API requests
4. Backend verifies token on protected routes

### Link Generation Flow
1. Itinerary contains location data
2. Link Orchestrator generates provider-specific URLs
3. Frontend renders CTA buttons with redirect URLs
4. User clicks → opens official platform (no booking, just guidance)

## Security Considerations
- JWT tokens with expiration
- Password hashing with bcrypt
- API key protection via environment variables
- CORS configuration
- Input validation and sanitization
- Rate limiting on external APIs

## Scalability Considerations
- Async/await architecture for concurrent API calls
- Redis caching for expensive operations
- Modular service design for horizontal scaling
- Database indexing and query optimization
- CDN for static frontend assets

## Deployment Architecture
- **Frontend**: Vercel/Netlify (static hosting)
- **Backend**: Render/Railway/AWS ECS (containerized)
- **Database**: Managed PostgreSQL (AWS RDS / Railway)
- **Vector DB**: Local FAISS index (upgrade to Pinecone for scale)
- **Cache**: Managed Redis (ElastiCache / Railway)