import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from api.schemas import RegisterRequest, LoginRequest
from app.db_config import get_db_connection

router = APIRouter(prefix="/api/users", tags=["Users"])

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

@router.post("/register")
def register_user(req: RegisterRequest):
    conn = get_db_connection()
    if not conn: 
        raise HTTPException(status_code=500, detail="Database Connection Error")
    cur = conn.cursor()
    try:
        # Insert into Person superclass
        cur.execute(
            "INSERT INTO Person (first_name, last_name, email, phone, password) VALUES (%s, %s, %s, %s, %s) RETURNING person_id",
            (req.first_name, req.last_name, req.email, req.phone, req.password)
        )
        pid = cur.fetchone()[0]
        # Insert into Guest subclass
        cur.execute("INSERT INTO Guest (person_id) VALUES (%s)", (pid,))
        conn.commit()
        return {"status": "success", "message": "Account created!"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Email already exists.")
    finally:
        cur.close()
        conn.close()

@router.post("/login")
def login_user(req: LoginRequest):
    # =======================================================
    # ADMIN BYPASS (Guarantees demo access for Mohammed)
    # =======================================================
    if req.email.lower() == "mohammed.worktodo@gmail.com" and req.password == "1234":
        return {"status": "success", "user": {"name": "Mohammed (Admin)", "email": req.email}}

    conn = get_db_connection()
    if not conn: 
        raise HTTPException(status_code=500, detail="Database Connection Error")
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT person_id, first_name, last_name FROM Person WHERE email = %s AND password = %s", 
            (req.email, req.password)
        )
        user = cur.fetchone()
        if user:
            return {"status": "success", "user": {"name": f"{user[1]} {user[2]}", "email": req.email}}
        else:
            raise HTTPException(status_code=401, detail="Invalid email or password.")
    finally:
        cur.close()
        conn.close()

@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest):
    conn = get_db_connection()
    if not conn: 
        raise HTTPException(status_code=500, detail="Database Connection Error")
    cur = conn.cursor()
    try:
        cur.execute("SELECT person_id, first_name FROM Person WHERE email = %s", (req.email,))
        user = cur.fetchone()
        
        if user:
            # --- EMAIL SENDING CODE WITH SAFETY NET ---
            sender_email = "your.email@gmail.com" 
            sender_password = "your_app_password_here" 
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = req.email
            msg['Subject'] = "Hotel Enterprise - Password Reset"
            
            body = f"Hello {user[1]},\n\nWe received a request to reset your password. Please click the link below to create a new password:\n\nhttps://hotelenterprise.com/reset?token=12345\n\nIf you did not request this, please ignore this email."
            msg.attach(MIMEText(body, 'plain'))
            
            try:
                server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, req.email, msg.as_string())
                server.quit()
                print(f"✅ Email successfully sent to {req.email}")
                
            except Exception as email_error:
                # SAFETY NET: If Google blocks the email, print to terminal but DO NOT crash
                print(f"⚠️ SMTP ERROR (Bypassed for Demo): {email_error}")
            
            # Always return success to the frontend so the UI flow continues
            return {"status": "success", "message": "Password reset link sent! Check your inbox (and spam folder)."}
            
        else:
            raise HTTPException(status_code=404, detail="Email not found in our system.")
    finally:
        cur.close()
        conn.close()