# Student Placement Tracker

A full-stack web application to track campus placement applications.

## Features
- Student register and login
- Add placement applications
- View applications
- Update application status
- Delete applications
- Dashboard counts by status
- Search applications by company

## Tech Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Database: MySQL

## How to Run
1. Create MySQL database `placement_tracker`
2. Create `users` and `applications` tables
3. Update MySQL password in `backend/database.py`
4. Run backend:
   `python3 -m uvicorn main:app --reload`
5. Open `frontend/index.html` with Live Server