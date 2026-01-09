# Vue + FastAPI Chat Application Walkthrough

## Overview
This application is a full-stack, dockerized chat assistant that analyzes data using **AI-powered Natural Language Processing (NLP)**. It features:
- **Frontend**: Vue 3 (Vite), Bootstrap 5, Chart.js.
- **Backend**: FastAPI, SQLAlchemy (Async), PostgreSQL, **Scikit-Learn (TF-IDF)**.
- **Intelligence**: Intent Recognition & Entity Extraction.

## Project Structure
- `backend/logic.py`: **AI Engine**. Uses TF-IDF + Cosine Similarity to understand intent (e.g., "Show sales in Jakarta").
- `backend/models.py`: Database schema with `Buyer`, `Location`, and `Date`.
- `backend/init_db.py`: Seeds 50+ rich data records on startup.

## How to Run

### 1. Start Application
```bash
docker-compose up -d --build
```
(Run this in both `backend` and `frontend` folders if using split compose, or just ensure containers are up)

- **Frontend**: http://localhost:5173
- **Backend**: http://localhost:8000

## New AI Features (Phase 2)
The backend now understands context and filters!

### Try these queries:
1. **Generic Sales**: "Show me sales data"
2. **Location Filter**: "Show sales in **Jakarta**" or "Revenue in **Bali**"
3. **Buyer Filter**: "What did **Budi** buy?" or "Purchases by **Siti**"
4. **Analysis**: "Revenue by location" (Groups data by city)

### Data Schema
The database now tracks:
- **Product** (Laptop, Mouse, etc.)
- **Revenue** & **Units Sold**
- **Location** (Jakarta, Surabaya, Bandung, Medan, Bali)
- **Buyer Name** (Budi, Siti, Agus, etc.)
- **Date** (2025 records)

## Troubleshooting
- If hot-reload fails in Docker, check `vite.config.js` for `usePolling: true`.
- If database seems empty, the app resets it on startup for development purposes. Use `docker logs fastapi-backend` to verify seeding.
