
#  FOOTBALL IQ

**An AI-powered NFL statistics explorer.**

FOOTBALL IQ lets users explore NFL player and team statistics by asking questions in natural language. Built with React, FastAPI, PostgreSQL, and Groq.

##  Features

- **AI-Powered Search:** Ask natural-language questions about NFL players, teams, and games.
- **Player Leaderboards:** Find statistical leaders in rushing, passing, and receiving.
- **Player Statistics:** Explore individual player performance by season.
- **Player vs. Team:** Analyze how a player performs against a specific opponent.
- **Player Comparisons:** Compare statistics between two players.
- **Game Logs:** View individual player performances across games.
- **Team Matchups:** Compare teams and their head-to-head results.
- **Team Standings:** Explore team records and season performance.

##  Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| AI | Groq API |
| Database | PostgreSQL |
| Data Processing | Pandas |

## 📁 Project Structure

```text
nfl-stat-explorer/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── database/
│   │   ├── data/
│   │   ├── routes/
│   │   ├── services/
│   │   └── main.py
│   ├── .env.example
│   └── requirements.txt
├── database/
│   └── nfl_stats.dump
├── frontend/
│   └── ...
└── README.md
```

##  Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- PostgreSQL
- [Groq API Key](https://console.groq.com/)

### 1. Clone the Repository

```bash
git clone https://github.com/skk133-git/nfl-stat-explorer.git
cd nfl-stat-explorer
```

## Database Setup

FOOTBALL IQ uses PostgreSQL through Docker. You do not need to install PostgreSQL separately.

### Requirements
- Docker Desktop
- Python 3.10+
- Node.js and npm
- Groq API key(add it to .env)

### Start the Database

From the project root:

```bash
docker compose up -d

### 3. Configure the Backend

```bash
cd backend

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Update your `.env` file:

```env
DB_NAME=nfl_stats
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

GROQ_API_KEY=your_groq_api_key
```

### 4. Start the Backend

From the `backend/` directory:

```bash
uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000

### 5. Start the Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## 🗄️ Database

The repository includes a PostgreSQL custom-format backup at `database/nfl_stats.dump`.

The backup contains:

- **475,629** player game statistics records
- **7,276** NFL games

To restore the database:

```bash
createdb nfl_stats
pg_restore -d nfl_stats database/nfl_stats.dump
```

##  License

No license has been specified yet.
