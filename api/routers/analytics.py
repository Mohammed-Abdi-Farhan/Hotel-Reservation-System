from fastapi import APIRouter, Response
from app.services.booking_service import (
    get_revenue_analytics, 
    get_top_rooms, 
    get_xml_analytics
)

# THIS IS THE MISSING VARIABLE THAT CAUSED THE ERROR
router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/revenue")
def revenue_analytics():
    results = get_revenue_analytics()
    return {"status": "success", "data": results}

@router.get("/top-rooms")
def top_rooms():
    results = get_top_rooms()
    return {"status": "success", "data": results}

@router.get("/xml", response_class=Response)
def xml_analytics():
    xml_data = get_xml_analytics()
    return Response(content=xml_data, media_type="application/xml")