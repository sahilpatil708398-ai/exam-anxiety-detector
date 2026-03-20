# Exam Anxiety Detector

An AI-powered web application that assesses your exam anxiety level based on 8 key health and behavioural indicators, then provides personalised recommendations.

## Project Structure

```
exam-anxiety-detector/
├── backend/
│   ├── app.py              # Flask REST API
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Main UI
│   └── static/
│       ├── css/style.css   # Styles
│       └── js/main.js      # Frontend logic
├── start.bat               # Windows start script
├── start.sh                # Mac/Linux start script
└── README.md
```

## Requirements

- Python 3.8+
- pip

## Quick Start

### Windows
Double-click `start.bat` OR open CMD and run:
```
start.bat
```

### Mac / Linux
```bash
chmod +x start.sh
./start.sh
```

### Manual Setup

1. **Install backend dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Start the backend server:**
```bash
python app.py
```
Backend runs at: http://localhost:5000

3. **Open the frontend:**
Open `frontend/index.html` in your browser (double-click it).

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/health | Health check |
| POST | /api/analyze | Analyze anxiety |

### POST /api/analyze

**Request Body:**
```json
{
  "sleep_hours": 5.5,
  "heart_rate": 88,
  "study_hours": 10,
  "caffeine_cups": 3,
  "appetite_loss": 6,
  "concentration": 7,
  "physical_symptoms": 5,
  "negative_thoughts": 8
}
```

**Response:**
```json
{
  "score": 72.4,
  "level": "High",
  "color": "#f97316",
  "breakdown": { ... },
  "recommendations": [ ... ],
  "timestamp": "2025-01-01T10:00:00",
  "message": "Your anxiety is elevated..."
}
```

## Anxiety Levels

| Score | Level | Color |
|-------|-------|-------|
| 0–24 | Low | Green |
| 25–49 | Moderate | Amber |
| 50–74 | High | Orange |
| 75–100 | Severe | Red |

## Disclaimer

This tool is for informational purposes only. It does not replace professional medical or psychological advice.
