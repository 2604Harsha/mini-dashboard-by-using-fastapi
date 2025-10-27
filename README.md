# FastAPI Student & Employee Management System

This project implements a Student and Employee Management System with user authentication, role-based access control, task, and leave management, built using FastAPI and PostgreSQL.

### Technologies

- FastAPI
- Pydantic
- SQLAlchemy
- PostgreSQL
- Passlib (for password hashing)
- JWT (JSON Web Tokens)

### Installation

1. **Clone the repository**
2. **Install dependencies**  
   `pip install -r requirements.txt`
3. **Configure Database**  
   Update your PostgreSQL connection string in `db.py` under `DATABASE_URL`[attached_file:2].
4. **Environment Variables**  
   Update `config.py` with your `SECRET_KEY` and settings for your environment[attached_file:6].
5. **Run the Application**  
   `uvicorn main:app --reload`

### Usage

- The API server runs by default on `http://127.0.0.1:8000`[attached_file:3].
- Use endpoints for user registration, login, tasks, roles, and leave requests.
- API documentation is available at `/docs` once the server is running[attached_file:3].

### API Endpoints

Endpoints are included through FastAPI routers, such as:
- `/auth` for authentication
- `/roles` for role management
- `/tasks` for managing tasks
- `/leaves` for managing leave requests[attached_file:3]

### Database Models

- **User:** Handles user information, roles, and authentication[attached_file:3].
- **Task:** Represents tasks assigned to users[attached_file:3].
- **LeaveRequest:** Represents leave applications submitted by users[attached_file:3].

### Security

- Passwords are hashed using Passlib's bcrypt[attached_file:7].
- JWT tokens are used for authentication[attached_file:6][attached_file:7].
- Role-based dependencies check permissions for sensitive endpoints[attached_file:5].


