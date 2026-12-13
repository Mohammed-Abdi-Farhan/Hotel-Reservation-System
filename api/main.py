from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from api.routers import users, bookings, admin # Import admin

app = FastAPI(title="Enterprise Hotel API", version="2.0.0")

app.mount("/static", StaticFiles(directory="api/static"), name="static")
templates = Jinja2Templates(directory="api/templates")

app.include_router(users.router)
app.include_router(bookings.router)
app.include_router(admin.router) # Include the new admin API

@app.get("/")
def serve_frontend(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# NEW ROUTE FOR THE SEPARATE ADMIN PORTAL
@app.get("/admin")
def serve_admin(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})