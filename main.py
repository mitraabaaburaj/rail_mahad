from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import os
import shutil
from typing import Optional
from db import Database
from classifier import ComplaintClassifier

app = FastAPI(title="Rail Complaint System")
db = Database()
classifier = ComplaintClassifier()
security = HTTPBasic()

# Simple auth check
def verify_user(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username == "user" and credentials.password == "user123":
        return "user"
    raise HTTPException(status_code=401, detail="Invalid credentials")

def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username == "admin" and credentials.password == "admin123":
        return "admin"
    raise HTTPException(status_code=401, detail="Invalid credentials")

# Create uploads directory
os.makedirs("uploads", exist_ok=True)
os.makedirs("static", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/", response_class=HTMLResponse)
async def home():
    return FileResponse("static/login.html")

@app.get("/passenger", response_class=HTMLResponse)
async def passenger(user: str = Depends(verify_user)):
    return FileResponse("static/passenger.html")

@app.get("/admin", response_class=HTMLResponse)
async def admin(admin: str = Depends(verify_admin)):
    return FileResponse("static/admin.html")

@app.post("/api/complaints")
async def submit_complaint(
    description: str = Form(...),
    train_number: Optional[str] = Form(None),
    coach_number: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    user: str = Depends(verify_user)
):
    # Process image if uploaded
    image_path = None
    if image:
        image_path = f"uploads/{image.filename}"
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
    
    # Classify complaint
    classification = classifier.classify_complaint(description)
    
    # Use provided train/coach numbers if available
    if train_number:
        classification['train_number'] = train_number
    if coach_number:
        classification['coach_number'] = coach_number
    
    # Add to database
    complaint_data = {
        'description': description,
        'image_path': image_path,
        **classification
    }
    
    complaint_id = db.add_complaint(complaint_data)
    
    return {
        'complaint_id': complaint_id,
        'category': classification['category'],
        'priority': classification['priority'],
        'explanation': classification['explanation'],
        'train_number': classification['train_number'],
        'coach_number': classification['coach_number']
    }

@app.get("/api/complaints")
async def get_complaints():
    return db.get_complaints()

@app.put("/api/complaints/{complaint_id}")
async def update_complaint_status(complaint_id: int, status: str = Form(...), admin: str = Depends(verify_admin)):
    success = db.update_status(complaint_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return {"message": "Status updated successfully"}

@app.get("/api/complaints/{complaint_id}")
async def get_complaint(complaint_id: int):
    complaint = db.get_complaint_by_id(complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    return complaint

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)