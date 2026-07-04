# Portfolio 2026

Modern, high-performance developer portfolio built with Vue 3 and Flask.

## Tech Stack
- **Frontend**: Vue 3, Tailwind CSS v4, GSAP
- **Backend**: Flask, Python, SQLAlchemy, SQLite
- **Infrastructure**: Docker, GitHub Actions

## Setup

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Accessible at http://localhost:5173 (proxies `/api` to port 5002).

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
Accessible at http://localhost:5002.

### Admin Access
- **URL**: http://localhost:5173/
- **Credentials**: `admin` / `password` (Click the "Admin" button in top-right)


