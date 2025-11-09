from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, User, Shop, BookingQueue
from utils import generate_otp

app = FastAPI()
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class LoginRequest(BaseModel):
    mobile: str
    role: str  # 'customer' or 'shopkeeper'

class VerifyOTPRequest(BaseModel):
    mobile: str
    otp: str

class ShopCreate(BaseModel):
    user_mobile: str
    name: str
    location: str
    description: str

class BookRequest(BaseModel):
    customer_mobile: str
    shop_id: int

@app.post("/login-request/")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(mobile=req.mobile).first()
    otp = generate_otp()

    if not user:
        user = User(mobile=req.mobile, role=req.role, otp=otp)
    else:
        user.otp = otp
    user.verified = False
    db.add(user)
    db.commit()

    print(f"OTP for {req.mobile}: {otp}")  # Replace with SMS gateway
    return {"msg": "OTP sent"}

@app.post("/verify-otp/")
def verify_otp(req: VerifyOTPRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(mobile=req.mobile, otp=req.otp).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid OTP")
    user.verified = True
    db.commit()
    return {"msg": "Login successful"}

@app.post("/create-shop/")
def create_shop(shop: ShopCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(mobile=shop.user_mobile, role="shopkeeper", verified=True).first()
    if not user:
        raise HTTPException(status_code=403, detail="Unauthorized")

    new_shop = Shop(user_id=user.id, name=shop.name, location=shop.location, description=shop.description)
    db.add(new_shop)
    db.commit()
    return {"msg": "Shop created"}

@app.post("/book/")
def book_queue(data: BookRequest, db: Session = Depends(get_db)):
    customer = db.query(User).filter_by(mobile=data.customer_mobile, role="customer", verified=True).first()
    if not customer:
        raise HTTPException(status_code=403, detail="Invalid customer")

    booking = BookingQueue(shop_id=data.shop_id, customer_id=customer.id)
    db.add(booking)
    db.commit()
    return {"msg": "Booking successful", "queue_number": booking.id}

@app.get("/queue/{shop_id}")
def get_queue(shop_id: int, db: Session = Depends(get_db)):
    queue = db.query(BookingQueue).filter_by(shop_id=shop_id, status="waiting").order_by(BookingQueue.id).all()
    return [{"queue_number": q.id, "customer_id": q.customer_id} for q in queue]

@app.post("/queue/complete/{booking_id}")
def complete_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(BookingQueue).filter_by(id=booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    booking.status = "completed"
    db.commit()
    return {"msg": "Customer marked as completed"}
