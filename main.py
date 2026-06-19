from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
import mysql.connector
from mysql.connector import Error

app = FastAPI(title="Banking System API")


def get_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="bank_db"
        )
        return conn
    except Error as e:
        print("Database Error:", e)
        return None


def create_table():
    conn = get_db()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts(
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            balance DECIMAL(15,2) DEFAULT 0.00
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


create_table()


class CreateAccount(BaseModel):
    username: str
    password: str


class Login(BaseModel):
    username: str
    password: str


class Transaction(BaseModel):
    username: str
    password: str
    amount: float = Field(gt=0)


@app.post("/create-account", status_code=status.HTTP_201_CREATED)
def create_account(data: CreateAccount):

    conn = get_db()

    if conn is None:
        raise HTTPException(500, "Database connection failed")

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM accounts WHERE username=%s",
            (data.username,)
        )

        if cursor.fetchone():
            raise HTTPException(
                status_code=409,
                detail="Username already exists"
            )

        hashed_password = data.password

        cursor.execute(
            """
            INSERT INTO accounts(username,password,balance)
            VALUES(%s,%s,%s)
            """,
            (data.username, hashed_password, 0)
        )

        conn.commit()

        return {
            "message": "Account created successfully",
            "username": data.username
        }

    finally:
        cursor.close()
        conn.close()


@app.post("/login")
def login(data: Login):

    conn = get_db()

    if conn is None:
        raise HTTPException(500, "Database connection failed")

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT password FROM accounts WHERE username=%s",
            (data.username,)
        )

        result = cursor.fetchone()

        if not result:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        if data.password!= result[0]:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        return {"message": "Login successful"}

    finally:
        cursor.close()
        conn.close()


@app.post("/deposit")
def deposit(data: Transaction):

    conn = get_db()

    if conn is None:
        raise HTTPException(500, "Database connection failed")

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT password,balance FROM accounts WHERE username=%s",
            (data.username,)
        )

        result = cursor.fetchone()

        if not result:
            raise HTTPException(401, "Invalid username")

        stored_password = result[0]
        balance = float(result[1])

        if data.password!= stored_password:
            raise HTTPException(401, "Invalid password")

        new_balance = balance + data.amount

        cursor.execute(
            "UPDATE accounts SET balance=%s WHERE username=%s",
            (new_balance, data.username)
        )

        conn.commit()

        return {
            "message": "Amount deposited successfully",
            "current_balance": new_balance
        }

    finally:
        cursor.close()
        conn.close()


@app.post("/withdraw")
def withdraw(data: Transaction):

    conn = get_db()

    if conn is None:
        raise HTTPException(500, "Database connection failed")

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT password,balance FROM accounts WHERE username=%s",
            (data.username,)
        )

        result = cursor.fetchone()

        if not result:
            raise HTTPException(401, "Invalid username")

        stored_password = result[0]
        balance = float(result[1])

        if data.password !=stored_password:
            raise HTTPException(401, "Invalid password")

        if balance < data.amount:
            raise HTTPException(
                status_code=400,
                detail="Insufficient balance"
            )

        new_balance = balance - data.amount

        cursor.execute(
            "UPDATE accounts SET balance=%s WHERE username=%s",
            (new_balance, data.username)
        )

        conn.commit()

        return {
            "message": "Amount withdrawn successfully",
            "current_balance": new_balance
        }

    finally:
        cursor.close()
        conn.close()


@app.post("/balance")
def check_balance(data: Login):

    conn = get_db()

    if conn is None:
        raise HTTPException(500, "Database connection failed")

    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT password,balance FROM accounts WHERE username=%s",
            (data.username,)
        )

        result = cursor.fetchone()

        if not result:
            raise HTTPException(401, "Invalid username")

        if data.password!= result[0]:
            raise HTTPException(401, "Invalid password")

        return {
            "username": data.username,
            "current_balance": float(result[1])
        }

    finally:
        cursor.close()
        conn.close()