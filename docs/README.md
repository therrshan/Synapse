# Synapse Documentation

Technical documentation for setup, configuration, and API reference.


## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- Redis (for session management)
- NVIDIA GPU (optional, for local models)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment (optional)
echo "VITE_API_URL=http://localhost:8080" > .env
```

### Start Services

```bash
# Terminal 1: Start Redis (if not already running)
redis-server

# Terminal 2: Start Backend
cd backend
uvicorn app.main:app --reload --port 8080

# Terminal 3: Start Frontend
cd frontend
npm run dev
```

Access the application at `http://localhost:5173`

---

## Configuration

### Environment Variables

#### Backend (.env)

```bash
# API Keys
OPENAI_API_KEY=your_openai_key_here
GROQ_API_KEY=your_groq_key_here

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379

# Application Settings
LOG_LEVEL=INFO
DEFAULT_TEMPERATURE=0.7
MAX_TOKENS=2048
```

#### Frontend (.env)

```bash
VITE_API_URL=http://localhost:8080
```

---

## API Reference

**Base URL:** `http://localhost:8080`

**Interactive Docs:** `http://localhost:8080/docs`

### Endpoints

| Method | Endpoint | Description | Key Parameters |
|--------|----------|-------------|----------------|
| **POST** | `/chat/` | Generate chat completion with intelligent routing | `query`, `max_tokens`, `temperature` |
| **POST** | `/chat/compare` | Compare responses from multiple models | `query`, `num_models`, `max_tokens` |
| **GET** | `/models/` | List all registered models | - |
| **GET** | `/models/health` | Check health status of all models | - |
| **GET** | `/models/strategy` | Get current routing strategy | - |
| **POST** | `/models/strategy` | Update routing strategy | `strategy` |
| **GET** | `/models/metrics/summary` | Get metrics summary (24h) | - |
| **GET** | `/models/metrics/timeseries` | Get time-series metrics for charts | `hours`, `interval_minutes` |
| **GET** | `/chat/session/{session_id}` | Get session info and statistics | `session_id` (path) |
| **DELETE** | `/chat/session/{session_id}` | Clear session history | `session_id` (path) |

### Routing Strategies

Available values for `/models/strategy`:
- `balanced` - Smart routing based on task complexity (default)
- `cost_optimized` - Always use cheapest model
- `speed_optimized` - Always use fastest model  
- `quality_optimized` - Use best model for each task
- `round_robin` - Distribute load evenly

### Session Management

Include `X-Session-ID` header in chat requests to maintain conversation context across multiple turns.


## Adding Custom Models

1. Create adapter in `backend/app/models/your_adapter.py`
2. Extend `BaseModelAdapter` class
3. Register in `backend/app/models/registry.py`

Example:
```python
def _register_your_model(self):
    config = ModelConfig(
        name="your-model",
        model_type=ModelType.YOUR_TYPE,
        model_id="model-id",
        api_key=settings.your_key,
        capabilities=[TaskCapability.CHAT, TaskCapability.CODE],
        avg_latency_ms=1000.0,
        cost_per_1k_tokens=0.001
    )
    self._register_model(YourAdapter(config))
```
