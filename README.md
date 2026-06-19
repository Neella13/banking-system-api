Banking System API

A REST API built with FastAPI and MySQL for basic banking operations.

Features
- Create user account
- User login authentication
- Deposit funds to account
- Withdraw funds with balance validation
- Check current balance
- Auto-creates MySQL table on startup

Tech Stack
- **Backend**: FastAPI, Python 3.10+
- **Database**: MySQL + mysql-connector-python
- **Validation**: Pydantic

Setup Instructions

1. Prerequisites
- Python 3.10+
- MySQL Server running locally

2. Database Setup
Create a MySQL database named `bank_db`:
```sql
CREATE DATABASE bank_db;
3. Install Dependencies
pip install fastapi uvicorn mysql-connector-python
4. Configure Database
Update the password in `main.py` line 14:
password="your_password" # Change this to your MySQL root password
5. Run the Server
uvicorn main:app --reload
API docs available at: `http://127.0.0.1:8000/docs`

API Endpoints
Method	Endpoint	Description
POST	`/create-account`	Register new user
POST	`/login`	Authenticate user
POST	`/deposit`	Add funds to account
POST	`/withdraw`	Withdraw funds from account
POST	`/balance`	Check account balance
Request Examples

*Create Account*
POST /create-account
{
  "username": "Niharika",
  "password": "Niha@123"
}
*Check Balance*
POST /balance
{
  "username": "Niharika", 
  "password": "Niha@123"
}

