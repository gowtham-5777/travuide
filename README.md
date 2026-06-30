# Travuide 🚀

**AI-Powered Travel Guidance Web Application**

Travuide is a full-stack AI-integrated travel assistant that helps users plan complete trips through a chat-based interface. It combines Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), real-time public APIs, and deterministic backend logic to generate accurate, explainable, and actionable travel itineraries with clickable redirect links.

## 🌟 Features

### 🤖 AI-Powered Planning
- **Intent Extraction**: Understands natural language travel queries
- **RAG Pipeline**: Retrieves verified travel knowledge from knowledge base
- **Deterministic Engine**: Rule-based itinerary generation (no hallucinations)
- **Context Memory**: Multi-turn conversations with follow-up questions

### 🌍 Real-Time Data Integration
- **Google Maps API**: Places, directions, and transit routes
- **Amadeus API**: Hotel search and flight information
- **Weather Integration**: Current conditions and forecasts
- **Live Pricing**: Real-time transport and accommodation costs

### 🔗 Smart Redirect Links
- **Maps & Routes**: Direct links to Google Maps with waypoints
- **Public Transport**: Transit schedules and route planning
- **Cab Services**: Uber/Ola deep links with pickup/dropoff
- **Hotels & Restaurants**: Booking links with pre-filled dates
- **Click Tracking**: Analytics on user engagement

### 👤 User Experience
- **Chat Interface**: Natural conversation flow
- **Itinerary Visualization**: Day-wise cards with expandable sections
- **Responsive Design**: Desktop and mobile optimized
- **Saved Itineraries**: History and favorites management
- **User Preferences**: Budget, pace, interests customization

## 🏗️ Architecture

```
Frontend (Next.js) → Backend (FastAPI) → AI Layer (Ollama + RAG) → Data Layer (PostgreSQL + FAISS + Redis)
```

### Tech Stack
- **Frontend**: Next.js 16, React 19, TypeScript, Tailwind CSS
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL (users/itineraries), FAISS (vectors), Redis (cache)
- **AI**: Ollama (local LLM), sentence-transformers (embeddings)
- **APIs**: Google Maps, Amadeus, OpenWeather
- **Deployment**: Vercel (frontend), Render (backend), Railway (database)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL
- Ollama (for local AI models)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/travuide.git
   cd travuide
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   cp ../.env.example .env  # Configure your API keys
   ```

3. **Database Setup**
   ```bash
   # Create PostgreSQL database
   createdb travuide

   # Run migrations
   alembic upgrade head
   ```

4. **AI Setup**
   ```bash
   # Install Ollama and pull model
   ollama pull llama3.2:3b
   ```

5. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```

6. **Start Backend**
   ```bash
   cd ../backend
   uvicorn main:app --reload
   ```

### Environment Variables
Copy `.env.example` to `.env` and configure:
- Database connection
- API keys (Google Maps, Amadeus)
- JWT secrets
- AI model settings

## 📚 Documentation

- [Architecture Overview](docs/ARCHITECTURE.md)
- [API Specification](docs/API_SPEC.md)
- [RAG Pipeline](docs/RAG_PIPELINE.md)
- [Setup Guide](docs/SETUP.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## 🎯 Core Principles

### No Hallucinations
- All travel data comes from verified APIs or curated knowledge base
- LLMs used only for intent extraction and natural language formatting
- Deterministic itinerary engine ensures factual accuracy

### Explainable AI
- Every recommendation includes reasoning
- Source attribution for data and links
- Transparent pricing and availability

### Real-World Links
- Direct redirects to official platforms
- Pre-filled forms and search parameters
- No affiliate commissions or booking fees

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Maps Platform for location services
- Amadeus for travel data
- Ollama for local AI inference
- Open-source community for amazing tools

---

**Built with ❤️ for travelers who value authentic experiences**
