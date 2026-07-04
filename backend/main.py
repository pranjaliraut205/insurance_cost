
import os
import sqlite3
import joblib

from datetime import datetime
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import create_tables, get_connection


create_tables()

app = FastAPI()


# -------------------------
# Paths
# -------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FRONTEND_DIR = os.path.join(
    BASE_DIR,
    "../frontend"
)

app.mount(
    "/frontend",
    StaticFiles(directory=FRONTEND_DIR),
    name="frontend"
)


@app.get("/")
def home():
    return FileResponse(
        os.path.join(
            FRONTEND_DIR,
            "main.html"
        )
    )


# -------------------------
# CORS
# -------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# -------------------------
# Load ML Model
# -------------------------

model = joblib.load(
    os.path.join(
        BASE_DIR,
        "model.pkl"
    )
)


# -------------------------
# Schemas
# -------------------------

class InsuranceInput(BaseModel):
    fullname: str
    email: str
    age: int
    gender: str
    bmi: float
    children: int
    smoker: str
    region: str


class SignupData(BaseModel):
    fullname: str
    email: str
    password: str


class LoginData(BaseModel):
    email: str
    password: str


# -------------------------
# Signup
# -------------------------

@app.post("/signup")
def signup(data: SignupData):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO users
            (
                fullname,
                email,
                password
            )
            VALUES (?,?,?)
            """,

            (
                data.fullname,
                data.email,
                data.password
            )
        )

        conn.commit()

        return {
            "success": True,
            "message": "Signup successful"
        }

    except:

        return {
            "success": False,
            "message": "Email already exists"
        }

    finally:
        conn.close()


# -------------------------
# Login
# -------------------------

@app.post("/login")
def login(data: LoginData):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE email=?
        AND password=?
        """,

        (
            data.email,
            data.password
        )
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        return {
            "success": True,
            "fullname": user["fullname"],
            "role": user["role"]
        }

    return {
        "success": False,
        "message": "Invalid credentials"
    }


# -------------------------
# Predict
# -------------------------

@app.post("/predict")
def predict(data: InsuranceInput):

    gender = 1 if data.gender.lower() == "male" else 0
    smoker = 1 if data.smoker.lower() == "yes" else 0

    region_map = {
        "southeast": 0,
        "southwest": 1,
        "northwest": 2,
        "northeast": 3
    }

    prediction = model.predict([

        [
            data.age,
            gender,
            data.bmi,
            data.children,
            smoker,
            region_map[data.region.lower()]
        ]

    ])

    current_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO prediction_history
        (
            fullname,
            email,
            age,
            gender,
            bmi,
            children,
            smoker,
            region,
            predicted_cost,
            date
        )
        VALUES
        (?,?,?,?,?,?,?,?,?,?)
        """,

        (
            data.fullname,
            data.email,
            data.age,
            data.gender,
            data.bmi,
            data.children,
            data.smoker,
            data.region,
            float(prediction[0]),
            current_date
        )
    )

    conn.commit()
    conn.close()

    return {

        "predicted_cost":
        round(
            float(
                prediction[0]
            ),
            2
        ),

        "prediction_date":
        current_date,

        "prediction_status":
        "Success"
    }


# -------------------------
# Admin Dashboard
# -------------------------

@app.get("/admin-data")
def admin_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) total FROM users"
    )

    total_users = cursor.fetchone()["total"]

    cursor.execute(
        """
        SELECT COUNT(*)
        total
        FROM prediction_history
        """
    )

    total_predictions = cursor.fetchone()["total"]

    cursor.execute(
        """
        SELECT *
        FROM prediction_history
        ORDER BY id DESC
        """
    )
    

    history = cursor.fetchall()

    conn.close()

    return {

        "total_users":
        total_users,

        "total_predictions":
        total_predictions,

        "history":
        [dict(x) for x in history]
    }


# -------------------------
# Registered Users
# -------------------------

@app.get("/users")
def users():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
        id,
        fullname,
        email,
        role
        FROM users
        """
    )

    rows = cursor.fetchall()

    conn.close()

    return [
        dict(x)
        for x in rows
    ]


# -------------------------
# Delete Prediction
# -------------------------

@app.delete("/delete-history/{id}")
def delete_history(id: int):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(

        """
        DELETE
        FROM prediction_history
        WHERE id=?
        """,

        (id,)
    )

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    if deleted == 0:

        return {
            "success": False,
            "message":
            "Record not found"
        }

    return {
        "success": True,
        "message":
        "Deleted successfully"
    }
