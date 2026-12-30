# CivicAI: Smart Operations & Analytics Platform

CivicAI uses the Claude API to classify citizen service requests and route them to the right department. A live dashboard helps administrators spot trends and problem areas.

## Features

- **Automated complaint classification:** an LLM reads each request and assigns it to a department, replacing manual sorting.
- **REST APIs:** requests are submitted and routed through a FastAPI backend.
- **Live analytics dashboard:** operational metrics, trends and geographic hotspots, built from PostgreSQL aggregations.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React.js |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| AI | Claude API |

## How It Works

```
Citizen request -> FastAPI -> Claude API (classification) -> PostgreSQL -> React dashboard
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL
- An Anthropic API key

### Configuration

Create `backend/.env`:

```
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/civicai
ANTHROPIC_API_KEY=your_api_key
```

Never commit this file.

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

API docs are served at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm start
```

## Author

**Vipul G**: [GitHub](https://github.com/vipul-girish) | [LinkedIn](https://linkedin.com/in/vipul-girish)
