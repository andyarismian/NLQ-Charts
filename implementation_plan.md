# Implementation Plan - Intelligent Chat & Chart Application

## Goal Description
Build a web application with a **Vue.js** frontend and **FastAPI** backend. The app will feature a chat interface where users input natural language. The backend will process this input, query a database, and return a response containing both text and data visualization (charts). The frontend will dynamically render these responses.

## Proposed Changes

### Project Structure
- `backend/`: Python FastAPI application
- `frontend/`: Vue.js application (Vite)

### Backend (FastAPI)
- **Dependencies**: `fastapi`, `uvicorn`, `sqlalchemy` + `asyncpg`, `pandas`.
- **Database**: PostgreSQL (Dockerized).
- **API Structure**:
    - `POST /api/chat`: Accepts `{ message: str }`. Returns `{ response_type: 'text'|'mixed', content: str, data: dict|null }`.
    - **Logic (input understanding)**:
        - **Intent Recognition**: Analyze user text to detect intent (e.g., `greeting`, `query_data`, `unknown`).
        - **Keyword Extraction**: Identify key entities (e.g., "sales", "revenue", "products") to filter database queries.
        - **Query Mapping**: Map accepted intents to specific SQL queries.
        - If chart needed: query DB, format data for Chart.js.

### Frontend (Vue.js)
- **Tech Stack**: Vue 3, Vite, Bootstrap 5 (for styling), Chart.js (via `vue-chartjs`).
- **Components**:
    - `ChatContainer.vue`: Main layout.
    - `MessageBubble.vue`: Renders individual messages.
    - `ChartRenderer.vue`: Dynamic component to render Bar/Line/Pie charts based on API data.

### Infrastructure (Docker)
- **Strategy**: Separate Docker configuration for each service to ensure modularity.
- **Backend**:
    - `backend/Dockerfile`: Python environment.
    - `backend/docker-compose.yml`: Orchestrates FastAPI + PostgreSQL.
- **Frontend**:
    - `frontend/Dockerfile`: Node/Nginx environment.
    - `frontend/docker-compose.yml`: Orchestrates Vue.js (Vite) service.
- **Hot Reload**:
    - Backend: Configured in `backend/docker-compose.yml` (Volume mount).
    - Frontend: Configured in `frontend/docker-compose.yml` (Volume mount).
- **Database**: PostgreSQL (defined in `backend/docker-compose.yml` dependency).

## Verification Plan

### Automated Tests
- Backend: `pytest` to check API response formats.

### Manual Verification
1. Run `docker-compose up --build`.
2. Verify Backend Logs: Uvicorn starts.
3. Verify Frontend Logs: Vite server starts.
4. Verify DB: Connection successful.
5. **Hot Reload Test**: Change a file in `backend/` and `frontend/` and verify auto-restart/update.
6. Open Browser (localhost:xxxx).
7. Execute Chat Flow.
