from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from db_config import get_db_connection

router = APIRouter(prefix="/api/admin", tags=["Admin Portal"])

@router.get("/dashboard")
def get_dashboard_data():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # 1. Financial KPIs
        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM Payment WHERE payment_status = 'Completed';")
        total_income = float(cur.fetchone()[0])

        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM Payment WHERE payment_status = 'Completed' AND DATE(payment_date) = CURRENT_DATE;")
        today_income = float(cur.fetchone()[0])

        # 2. Reservation KPIs
        cur.execute("SELECT COUNT(*) FROM Reservation WHERE status = 'Paid';")
        pending_res = cur.fetchone()[0]
        
        cur.execute("SELECT COUNT(*) FROM Reservation WHERE status = 'Confirmed';")
        confirmed_res = cur.fetchone()[0]

        # 3. Operational KPIs (Rooms)
        cur.execute("SELECT status, COUNT(*) FROM Room GROUP BY status;")
        room_stats = dict(cur.fetchall())
        total_rooms = sum(room_stats.values())
        available_rooms = room_stats.get('Available', 0)
        occupied_rooms = room_stats.get('Occupied', 0)
        
        occupancy_rate = round((occupied_rooms / total_rooms * 100), 1) if total_rooms > 0 else 0

        # 4. Chart Data: Revenue last 6 months (Mocked for speed, you can build a real query)
        chart_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
        chart_data = [12000, 19000, 15000, 22000, 18000, today_income + 5000] 

        return {
            "kpis": {
                "total_income": total_income,
                "today_income": today_income,
                "pending_res": pending_res,
                "confirmed_res": confirmed_res,
                "total_rooms": total_rooms,
                "available_rooms": available_rooms,
                "occupied_rooms": occupied_rooms,
                "occupancy_rate": occupancy_rate
            },
            "chart": {
                "labels": chart_labels,
                "data": chart_data
            }
        }
    finally:
        cur.close()
        conn.close()

@router.get("/rooms")
def get_all_rooms_admin():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT r.room_id, r.room_number, rt.name, r.status, p.name
            FROM Room r
            JOIN RoomType rt ON r.type_id = rt.type_id
            JOIN Property p ON r.property_id = p.property_id
            ORDER BY p.name, r.room_number;
        """)
        rows = cur.fetchall()
        rooms = [{"id": r[0], "number": r[1], "type": r[2], "status": r[3], "property": r[4]} for r in rows]
        return {"rooms": rooms}
    finally:
        cur.close()
        conn.close()

class RoomStatusUpdate(BaseModel):
    status: str

@router.put("/rooms/{room_id}/status")
def update_room_status(room_id: int, payload: RoomStatusUpdate):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE Room SET status = %s WHERE room_id = %s", (payload.status, room_id))
        conn.commit()
        return {"status": "success", "message": "Room status updated"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

@router.get("/frontdesk")
def get_frontdesk_activity():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # Arrivals (Paid or Confirmed starting today)
        cur.execute("""
            SELECT r.reservation_id, p.first_name || ' ' || p.last_name, rm.room_number, r.check_in, r.status
            FROM Reservation r
            JOIN Guest g ON r.guest_id = g.person_id
            JOIN Person p ON g.person_id = p.person_id
            JOIN Room rm ON r.room_id = rm.room_id
            WHERE r.check_in = CURRENT_DATE AND r.status IN ('Paid', 'Confirmed')
        """)
        arrivals = [{"id": row[0], "guest": row[1], "room": row[2], "date": str(row[3]), "status": row[4]} for row in cur.fetchall()]
        
        return {"arrivals": arrivals}
    finally:
        cur.close()
        conn.close()