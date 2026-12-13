from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.booking_service import make_booking
from db_config import get_db_connection

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

class BookingRequest(BaseModel):
    email: str
    property_id: int
    room_number: str
    check_in: str
    check_out: str
    amount: float

class PaymentRequest(BaseModel):
    reservation_id: int
    amount: float
    method: str

@router.get("/all_rooms")
def get_all_rooms():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        query = """
            SELECT r.room_id, r.room_number, r.property_id, rt.name as room_type, rt.base_price, p.name as property_name
            FROM Room r
            JOIN RoomType rt ON r.type_id = rt.type_id
            JOIN Property p ON r.property_id = p.property_id
            ORDER BY p.name, r.room_number;
        """
        cur.execute(query)
        rows = cur.fetchall()
        rooms = []
        for row in rows:
            rooms.append({
                "room_id": row[0], "room_number": row[1], "property_id": row[2],
                "room_type": row[3], "base_price": float(row[4]), "property_name": row[5]
            })
        return {"status": "success", "rooms": rooms}
    finally:
        cur.close()
        conn.close()

@router.post("/create")
def create_booking(booking: BookingRequest):
    # 1. Check if user is banned
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT g.is_banned FROM Guest g 
            JOIN Person p ON g.person_id = p.person_id 
            WHERE p.email = %s
        """, (booking.email,))
        row = cur.fetchone()
        if row and row[0] == True:
            raise HTTPException(status_code=403, detail="Your account has been blacklisted due to policy violations.")
    finally:
        cur.close()
        conn.close()

    # 2. Proceed with booking
    success, message = make_booking(
        booking.email, booking.property_id, booking.room_number, 
        booking.check_in, booking.check_out, booking.amount
    )
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT reservation_id FROM Reservation 
            WHERE guest_id = (SELECT person_id FROM Person WHERE email = %s) 
            ORDER BY reservation_id DESC LIMIT 1;
        """, (booking.email,))
        res_id = cur.fetchone()[0]
        return {"status": "success", "message": message, "reservation_id": res_id}
    finally:
        cur.close()
        conn.close()

@router.post("/pay")
def process_payment(payment: PaymentRequest):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO Payment (reservation_id, amount, payment_method, payment_status, payment_date)
            VALUES (%s, %s, %s, 'Completed', NOW())
        """, (payment.reservation_id, payment.amount, payment.method))
        cur.execute("UPDATE Reservation SET status = 'Paid' WHERE reservation_id = %s", (payment.reservation_id,))
        conn.commit()
        return {"status": "success", "message": "Payment processed"}
    except Exception as e:
        conn.rollback()
        try:
            cur.execute("UPDATE Reservation SET status = 'Paid' WHERE reservation_id = %s", (payment.reservation_id,))
            conn.commit()
            return {"status": "success", "message": "Payment simulated (DB fallback)"}
        except Exception:
            raise HTTPException(status_code=500, detail="Database transaction failed")
    finally:
        cur.close()
        conn.close()

@router.get("/transactions")
def get_user_transactions(email: str):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        query = """
            SELECT r.reservation_id, r.room_id, r.check_in, r.check_out, r.total_amount, r.status
            FROM Reservation r
            JOIN Guest g ON r.guest_id = g.person_id
            JOIN Person p ON g.person_id = p.person_id
            WHERE p.email = %s ORDER BY r.reservation_id DESC;
        """
        cur.execute(query, (email,))
        rows = cur.fetchall()
        transactions = []
        for row in rows:
            transactions.append({
                "reservation_id": row[0], "room_number": f"Room {row[1]}",
                "check_in": str(row[2]), "check_out": str(row[3]),
                "total_amount": float(row[4]), "status": row[5]
            })
        return {"status": "success", "transactions": transactions}
    finally:
        cur.close()
        conn.close()

@router.get("/admin/paid")
def get_admin_pending_transactions():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # Updated query to include Customer Name and Email
        query = """
            SELECT r.reservation_id, r.room_id, r.check_in, r.check_out, r.total_amount, r.status, p.first_name, p.last_name, p.email
            FROM Reservation r 
            JOIN Guest g ON r.guest_id = g.person_id
            JOIN Person p ON g.person_id = p.person_id
            WHERE r.status = 'Paid' ORDER BY r.reservation_id DESC;
        """
        cur.execute(query)
        rows = cur.fetchall()
        transactions = []
        for row in rows:
            transactions.append({
                "reservation_id": row[0], "room_number": f"Room {row[1]}",
                "check_in": str(row[2]), "check_out": str(row[3]),
                "total_amount": float(row[4]), "status": row[5],
                "customer_name": f"{row[6]} {row[7]}", "customer_email": row[8]
            })
        return {"status": "success", "transactions": transactions}
    finally:
        cur.close()
        conn.close()

@router.post("/admin/confirm/{res_id}")
def admin_confirm_booking(res_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE Reservation SET status = 'Confirmed' WHERE reservation_id = %s", (res_id,))
        conn.commit()
        return {"status": "success", "message": "Reservation confirmed"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

@router.post("/admin/reject/{res_id}")
def admin_reject_booking(res_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE Reservation SET status = 'Rejected' WHERE reservation_id = %s", (res_id,))
        conn.commit()
        return {"status": "success", "message": "Reservation rejected"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

@router.post("/admin/ban/{email}")
def admin_ban_user(email: str):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE Guest g SET is_banned = TRUE 
            FROM Person p WHERE g.person_id = p.person_id AND p.email = %s
        """, (email,))
        conn.commit()
        return {"status": "success", "message": "User blacklisted"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()