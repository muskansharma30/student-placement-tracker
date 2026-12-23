from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import get_connection

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class ApplicationCreate(BaseModel):
    user_id: int
    company: str
    role: str
    applied_date: str
    status: str = "Applied"
    notes: str = ""    

class ApplicationUpdate(BaseModel):
    status: str
    notes: str = ""    

@app.get("/")
def home():
    return {"message": "Student Placement Tracker API is running"}

@app.get("/db-test")
def db_test():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    cursor.close()
    connection.close()
    return {"tables": [table[0] for table in tables]}

@app.post("/register")
def register(user: UserRegister):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (user.name, user.email, user.password)
        )
        connection.commit()
        return {"message": "User registered successfully"}
    except Exception:
        raise HTTPException(status_code=400, detail="Email already exists")
    finally:
        cursor.close()
        connection.close()

@app.post("/login")
def login(user: UserLogin):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, email FROM users WHERE email = %s AND password = %s",
        (user.email, user.password)
    )
    db_user = cursor.fetchone()
    cursor.close()
    connection.close()

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "message": "Login successful",
        "user": db_user
    }

@app.post("/applications")
def add_application(application: ApplicationCreate):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO applications
        (user_id, company, role, applied_date, status, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            application.user_id,
            application.company,
            application.role,
            application.applied_date,
            application.status,
            application.notes
        )
    )
    connection.commit()
    application_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return {
        "message": "Application added successfully",
        "application_id": application_id
    }

@app.get("/applications")
def get_applications(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT id, user_id, company, role, applied_date, status, notes
        FROM applications
        WHERE user_id = %s
        ORDER BY id DESC
        """,
        (user_id,)
    )
    applications = cursor.fetchall()
    cursor.close()
    connection.close()

    for application in applications:
        if application["applied_date"]:
            application["applied_date"] = str(application["applied_date"])

    return {"applications": applications}

@app.put("/applications/{application_id}")
def update_application(application_id: int, application: ApplicationUpdate):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE applications SET status = %s, notes = %s WHERE id = %s",
        (application.status, application.notes, application_id)
    )
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    connection.close()

    if updated == 0:
        raise HTTPException(status_code=404, detail="Application not found")

    return {"message": "Application updated successfully"}

@app.delete("/applications/{application_id}")
def delete_application(application_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "DELETE FROM applications WHERE id = %s",
        (application_id,)
    )
    connection.commit()
    deleted = cursor.rowcount
    cursor.close()
    connection.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Application not found")

    return {"message": "Application deleted successfully"}

@app.get("/dashboard")
def dashboard(user_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT status, COUNT(*) AS total
        FROM applications
        WHERE user_id = %s
        GROUP BY status
        """,
        (user_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()

    result = {
        "total_applications": 0,
        "Applied": 0,
        "Test": 0,
        "Interview": 0,
        "Offer": 0,
        "Rejected": 0
    }

    for row in rows:
        result[row["status"]] = row["total"]
        result["total_applications"] += row["total"]

    return result