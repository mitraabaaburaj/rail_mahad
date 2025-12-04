# AI-Powered Rail Complaint System

A knowledge-based system for handling railway passenger complaints with ML classification and admin dashboard.

## Features

### Passenger Portal
- Chatbot interface for complaint submission
- Auto-classification of complaints (category + priority)
- Train/coach number extraction
- Image upload support
- "My Complaints" tracking

### Admin Dashboard
- View all complaints with filtering
- Update complaint status
- Knowledge-based explanations for classifications
- Real-time status updates

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

3. Open browser to: http://localhost:8000

## API Endpoints

- `POST /api/complaints` - Submit new complaint
- `GET /api/complaints` - Get all complaints
- `PUT /api/complaints/{id}` - Update complaint status
- `GET /api/complaints/{id}` - Get specific complaint

## Classification System

The system uses keyword-based ML classification with rule-based priority assignment:

**Categories:** cleanliness, food, staff, technical, safety, general
**Priorities:** High, Medium, Low

**Knowledge Rules:**
- Safety issues → High priority
- Emergency keywords → High priority  
- Toilet/hygiene issues → Medium priority with explanation

## Database Schema

SQLite database with complaints table:
- id, description, image_path, category, priority
- confidence, explanation, train_number, coach_number
- status, created_at

## File Structure

- `main.py` - FastAPI backend
- `db.py` - Database operations
- `classifier.py` - ML + rule-based classification
- `static/index.html` - Frontend interface
- `uploads/` - Image storage
- `complaints.db` - SQLite database