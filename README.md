# 🧠 Synapse

![Synapse Logo](docs/synapse.png)

**Intelligent Multi-Model LLM Orchestration Platform**

Synapse is a production-ready AI orchestration system that intelligently routes queries across multiple language models, managing context, tracking performance, and optimizing costs in real-time.


## What is Synapse?

Synapse solves a critical problem in AI systems: **choosing the right model for the right task**. Instead of relying on a single LLM, Synapse orchestrates multiple models—both local and API-based—to deliver optimal responses based on query complexity, latency requirements, and cost constraints.

![Synapse Dashboard](docs/dashboard.png)

### The Problem

- Different AI tasks require different models (code generation vs. simple chat)
- Using expensive models for simple queries wastes resources
- Managing multiple model APIs is complex
- Tracking performance and costs across models is difficult

### The Solution

Synapse automatically:
- **Classifies** incoming queries by task type (code, reasoning, chat, summarization)
- **Routes** requests to the optimal model based on configurable strategies
- **Manages** conversation context across multi-turn interactions
- **Tracks** performance metrics, token usage, and costs in real-time
- **Scales** from local development to production deployments



## Quick Demo

### Chat Interface
![Chat Interface](docs/chat.png)

Send natural language queries and watch Synapse automatically route to the optimal model. The interface shows which model handled each request, along with performance metrics.

### Model Comparison
![Model Comparison](docs/compare.png)

Compare responses from multiple models simultaneously to evaluate quality, speed, and cost trade-offs.

### Analytics Dashboard
![Analytics Dashboard](docs/analytics.png)

Real-time visualization of system performance, model usage, and cost tracking.



## Getting Started

See the [Documentation](docs/README.md) for detailed setup instructions, API reference, and deployment guides.

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/synapse.git
cd synapse

# Start backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8080

# Start frontend (in new terminal)
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173` to access the interface.


## Architecture Highlights

- **Backend**: FastAPI with async processing
- **Frontend**: React + TypeScript with real-time updates
- **Storage**: Redis for sessions and metrics
- **Models**: Pluggable adapter pattern for easy extensibility


