from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Passport, Admin
from auth import verify_password
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import UploadFile, File
import base64

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def b64encode_filter(data):
    if data:
        return base64.b64encode(data).decode("utf-8")
    return ""


templates.env.filters["b64encode"] = b64encode_filter


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    passports = db.query(Passport).order_by(Passport.ranking).all()
    return templates.TemplateResponse(
        "index.html", {"request": request, "passports": passports}
    )


@app.get("/passport/{passport_id}", response_class=HTMLResponse)
def passport_page(passport_id: int, request: Request, db: Session = Depends(get_db)):
    passport = db.query(Passport).get(passport_id)
    return templates.TemplateResponse(
        "passport.html", {"request": request, "passport": passport}
    )


@app.get("/compare", response_class=HTMLResponse)
def compare(
    request: Request, p1: int = None, p2: int = None, db: Session = Depends(get_db)
):
    passports = db.query(Passport).all()

    left = db.query(Passport).get(p1) if p1 else None
    right = db.query(Passport).get(p2) if p2 else None

    return templates.TemplateResponse(
        "compare.html",
        {"request": request, "passports": passports, "left": left, "right": right},
    )


@app.get("/admin", response_class=HTMLResponse)
def admin_login(request: Request):
    return templates.TemplateResponse("admin_login.html", {"request": request})


@app.post("/admin")
def login(
    username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)
):
    admin = db.query(Admin).filter(Admin.username == username).first()
    if admin and verify_password(password, admin.password):
        return RedirectResponse("/admin/dashboard", status_code=302)
    return RedirectResponse("/admin", status_code=302)


@app.get("/admin/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    passports = db.query(Passport).all()
    return templates.TemplateResponse(
        "admin_dashboard.html", {"request": request, "passports": passports}
    )


@app.post("/admin/add")
def add_passport(
    country: str = Form(...),
    ranking: int = Form(...),
    currency: str = Form(...),
    visa_free: int = Form(...),
    quality_of_life: int = Form(...),
    naturalization_years: int = Form(...),
    description: str = Form(...),
    photo: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    file = photo.file.read()

    new_passport = Passport(
        country=country,
        ranking=ranking,
        currency=currency,
        visa_free=visa_free,
        quality_of_life=quality_of_life,
        naturalization_years=naturalization_years,
        description=description,
        photo=file,
    )

    db.add(new_passport)
    db.commit()

    return RedirectResponse("/admin/dashboard", status_code=302)


@app.post("/admin/update/{id}")
def update_passport(
    id: int,
    country: str = Form(...),
    ranking: int = Form(...),
    currency: str = Form(...),
    visa_free: int = Form(...),
    quality_of_life: int = Form(...),
    naturalization_years: int = Form(...),
    description: str = Form(...),
    photo: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    passport = db.query(Passport).get(id)

    passport.country = country
    passport.ranking = ranking
    passport.currency = currency
    passport.visa_free = visa_free
    passport.quality_of_life = quality_of_life
    passport.naturalization_years = naturalization_years
    passport.description = description

    if photo:
        passport.photo = photo.file.read()

    db.commit()

    return RedirectResponse("/admin/dashboard", status_code=302)


@app.post("/admin/delete/{id}")
def delete_passport(id: int, db: Session = Depends(get_db)):
    passport = db.query(Passport).get(id)
    db.delete(passport)
    db.commit()
    return RedirectResponse("/admin/dashboard", status_code=302)
