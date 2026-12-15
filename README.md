# Decision Intelligence Platform

An AI-powered data analysis and decision-support platform that transforms uploaded datasets into actionable insights through machine learning, natural-language querying, data visualization, and mathematical optimization.

**Live Demo:** https://decision-intelligence-platform-sigma.vercel.app/  
**Backend API:** https://decision-intelligence-platform-sflj.onrender.com/  
**GitHub:** https://github.com/harsh-808/decision-intelligence-platform

## Overview

Decision Intelligence Platform brings multiple data intelligence capabilities into one application. Users can upload datasets, explore and clean data, run machine learning tasks, query information using natural language, and generate optimization-based recommendations.

The platform combines traditional data analytics with LLM-powered assistance and a LangGraph-based agent workflow.

## Features

- **Dataset Management:** Upload and manage datasets for analysis.
- **AI Data Analyst:** Ask questions about datasets using natural language.
- **SQL Workspace:** Query datasets using SQL powered by DuckDB.
- **Data Cleaning:** Handle missing values and prepare datasets for analysis.
- **Data Visualization:** Generate interactive charts and visual representations.
- **Machine Learning Lab:**
  - Regression
  - Classification
  - Clustering
  - Forecasting
  - Anomaly Detection
- **Decision Intelligence:** Optimize production decisions using mathematical optimization.
- **What-If Analysis:** Evaluate how changes in resource constraints affect outcomes.
- **AI Recommendations:** Generate recommendations based on optimization results.
- **Agentic AI:** Use LangGraph to plan tasks, select tools, execute operations, and generate responses.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Visualization | Plotly.js |
| Backend | Python, FastAPI |
| AI / LLM | Groq |
| Agent Framework | LangGraph |
| Data Processing | Pandas, NumPy |
| SQL Engine | DuckDB |
| Machine Learning | Scikit-learn, Statsmodels |
| Optimization | PuLP, CBC |
| Database / Storage | Supabase |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |

## Architecture

```text
                 User
                  |
                  v
          Next.js Frontend
                  |
                  v
             FastAPI
                  |
       +----------+----------+
       |          |          |
       v          v          v
   Analytics   AI Agent   Optimization
       |          |          |
       v          v          v
    Pandas     LangGraph   PuLP / CBC
    DuckDB      Groq       What-If
       |          |       Recommendations
       +----------+----------+
                  |
                  v
             Supabase
```

## Project Structure

```text
decision-intelligence-platform/
│
├── backend/
│   ├── agent/
│   ├── ai/
│   ├── analytics/
│   ├── api/
│   ├── ml/
│   ├── models/
│   ├── optimization/
│   ├── storage/
│   ├── dependencies.py
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   └── lib/
│   └── package.json
│
├── data/
├── docs/
├── notebooks/
├── pyproject.toml
├── uv.lock
└── README.md
```

## Running Locally

### Prerequisites

- Python 3.11+
- Node.js and npm
- uv package manager
- Required API credentials and Supabase configuration

### Backend

From the project root:

```bash
uv sync
```

Configure the required environment variables in the root `.env` file, using the variable names expected by the backend configuration.

Start the backend:

```bash
uv run uvicorn backend.main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

### Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Configure the frontend environment variables in `frontend/.env.local` using the project's existing configuration.

Start the frontend:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

## Deployment

The application is deployed using free-tier services:

- **Frontend:** Vercel
- **Backend:** Render
- **Storage:** Supabase

Free-tier availability, resource limits, and service sleeping behavior may affect response times.

## Project Objective

The goal of this project is to demonstrate how data analytics, machine learning, AI agents, and mathematical optimization can work together in a unified decision-support system.

Rather than treating data analysis as an isolated task, the platform connects analytical workflows with AI-assisted insights and optimization-driven recommendations.

## Author

**Harshvardhan Pillay**

GitHub: https://github.com/harsh-808  
LinkedIn: https://linkedin.com/in/harshvardhan-pillay/
