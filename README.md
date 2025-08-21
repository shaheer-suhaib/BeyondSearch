# BeyondSearch - Three-Agent Workflow

A sophisticated search enhancement system using three specialized AI agents to understand, diversify, and present search results.

## 🎯 Overview

This project implements a three-agent workflow to enhance user search experiences:

1. **Detection Agent (Watcher)** - Understands user search intent and patterns
2. **Diversification Agent (Explorer)** - Expands search scope with related topics
3. **Output Agent (Presenter)** - Delivers insights in a user-friendly format

## 🏗️ Architecture

```
Backend (Python/OpenAI Agent SDK)
├── Agents (Detection, Diversification, Output)
├── Services (Search APIs, OpenAI, Analysis)
├── Core (Workflow Orchestration)
└── API (REST/GraphQL endpoints)

Frontend (Future)
├── Web Dashboard
├── Browser Extension
└── Mobile App
```

## 🚀 Quick Start

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and configure your API keys
4. Run notebooks in the `notebooks/` directory to test agents
5. Start with `01_detection_agent_test.ipynb`

## 📁 Project Structure

- `agents/` - Core agent implementations
- `core/` - Workflow orchestration and models
- `services/` - External API integrations
- `notebooks/` - Development and testing notebooks
- `api/` - Backend API endpoints (future)
- `frontend/` - Web interface (future)
- `tests/` - Unit and integration tests

## 🔧 Development

- Use notebooks for rapid prototyping
- Each agent can be tested independently
- Full workflow testing available
- Comprehensive test suite included

## 📝 License

MIT License
