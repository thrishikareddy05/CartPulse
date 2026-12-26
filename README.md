
# CartPulse – Account Management System

## About the Project
CartPulse is a Python-based web application developed using FastAPI and SQLite. It provides a simple and secure account management system where users can create accounts, log in, and access their personal dashboard.

## Objectives
- To understand user authentication.
- To implement secure password storage.
- To learn database connectivity using SQLite.
- To develop a web application using FastAPI.

## Technologies Used
- Python
- FastAPI
- SQLite
- HTML
- CSS
- Jinja2 Templates

## Key Features
- User Registration
- Secure User Login
- Password Hashing
- Duplicate Email Validation
- Personal Dashboard
- Session Management
- Logout Functionality
- Database Storage

## Project Structure
```text
CartPulse/
├── app.py
├── main.py
├── templates/
│   ├── register.html
│   ├── login.html
│   └── dashboard.html
└── .gitignore
```

## How to Run the Project

1. Clone the repository.
2. Create a virtual environment.
3. Install the required dependencies.
4. Create a `.env` file and configure your secret key.
5. Start the application:

```bash
uvicorn app:app --reload
```

6. Visit `http://127.0.0.1:8000` in your browser.

## Learning Outcomes
Through this project, I learned the basics of Python web development, database operations, password hashing, user authentication, and session handling.

## Author
Thrishika Reddy
