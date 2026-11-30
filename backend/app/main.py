
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from sqlalchemy import select, or_

from app.database import engine, Base, get_db

from app.models import (
    Job,
    City,
    Company,
    CompanyLocation,
    JobSource
)

from app.schemas.job import JobResponse, JobCreate
from app.schemas.company import (
    CompanyCreate,
    CompanyUpdate,
    CompanyResponse
)

from app.schemas.city import (
    CityCreate,
    CityUpdate,
    CityResponse
)

from app.schemas.company_location import (
    CompanyLocationCreate,
    CompanyLocationUpdate,
    CompanyLocationResponse
)

app = FastAPI(
    title="JobFinder API",
    description="Álláskereső alkalmazás API-ja",
    version="0.1.0"
)

Base.metadata.create_all(bind=engine)

# Engedélyezzük a React frontend hozzáférését
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "JobFinder API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }


@app.get("/jobs", response_model=list[JobResponse])
def get_jobs(
    q: str | None = None,
    location: str | None = None,
    db: Session = Depends(get_db)
):
    statement = select(Job).where(Job.is_active.is_(True))

    if q:
        keyword = f"%{q.strip()}%"
        statement = statement.where(
            or_(
                Job.title.ilike(keyword),
                Job.company.ilike(keyword),
                Job.description.ilike(keyword)
            )
        )

    if location:
        location_filter = f"%{location.strip()}%"
        statement = statement.where(
            Job.location.ilike(location_filter)
        )

    jobs = db.scalars(statement).all()

    return jobs


@app.post("/jobs", response_model=JobResponse, status_code=201)
def create_job(job: JobCreate, db: Session = Depends(get_db)):
    db_job = Job(**job.model_dump())

    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    return db_job


@app.put("/jobs/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job: JobCreate,
    db: Session = Depends(get_db)
):
    db_job = db.get(Job, job_id)

    if db_job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    job_data = job.model_dump()

    for key, value in job_data.items():
        setattr(db_job, key, value)

    db.commit()
    db.refresh(db_job)

    return db_job

@app.delete("/jobs/{job_id}", response_model=JobResponse)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    db_job = db.get(Job, job_id)

    if db_job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    db_job.is_active = False

    db.commit()
    db.refresh(db_job)

    return db_job

@app.patch("/jobs/{job_id}/activate", response_model=JobResponse)
def activate_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    db_job = db.get(Job, job_id)

    if db_job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    db_job.is_active = True

    db.commit()
    db.refresh(db_job)

    return db_job


# List all active companies
@app.get("/companies", response_model=list[CompanyResponse])
def get_companies(db: Session = Depends(get_db)):
    statement = select(Company).where(Company.is_active.is_(True))
    companies = db.scalars(statement).all()

    return companies


# Get a company by ID
@app.get("/companies/{company_id}", response_model=CompanyResponse)
def get_company(
    company_id: int,
    db: Session = Depends(get_db)
):
    company = db.get(Company, company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    return company


# Create a new company
@app.post(
    "/companies",
    response_model=CompanyResponse,
    status_code=201
)
def create_company(
    company: CompanyCreate,
    db: Session = Depends(get_db)
):
    existing_company = db.scalars(
        select(Company).where(
            Company.name.ilike(company.name.strip())
        )
    ).first()

    if existing_company:
        raise HTTPException(
            status_code=409,
            detail="Company already exists"
        )

    company_data = company.model_dump(mode="json")
    company_data["name"] = company_data["name"].strip()

    db_company = Company(**company_data)

    db.add(db_company)
    db.commit()
    db.refresh(db_company)

    return db_company


# Update an existing company
@app.put("/companies/{company_id}", response_model=CompanyResponse)
def update_company(
    company_id: int,
    company: CompanyUpdate,
    db: Session = Depends(get_db)
):
    db_company = db.get(Company, company_id)

    if db_company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    company_data = company.model_dump(mode="json")
    company_data["name"] = company_data["name"].strip()

    duplicate = db.scalars(
        select(Company).where(
            Company.name.ilike(company_data["name"]),
            Company.id != company_id
        )
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Company name already exists"
        )

    for key, value in company_data.items():
        setattr(db_company, key, value)

    db.commit()
    db.refresh(db_company)

    return db_company


# Deactivate a company
@app.delete("/companies/{company_id}", response_model=CompanyResponse)
def delete_company(
    company_id: int,
    db: Session = Depends(get_db)
):
    db_company = db.get(Company, company_id)

    if db_company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    db_company.is_active = False

    db.commit()
    db.refresh(db_company)

    return db_company

# List all cities
@app.get("/cities", response_model=list[CityResponse])
def get_cities(db: Session = Depends(get_db)):
    statement = select(City).order_by(City.name)
    cities = db.scalars(statement).all()
    return cities


# Get a city by ID
@app.get("/cities/{city_id}", response_model=CityResponse)
def get_city(city_id: int, db: Session = Depends(get_db)):
    city = db.get(City, city_id)

    if city is None:
        raise HTTPException(status_code=404, detail="City not found")

    return city


# Create a new city
@app.post("/cities", response_model=CityResponse, status_code=201)
def create_city(city: CityCreate, db: Session = Depends(get_db)):
    existing_city = db.scalars(
        select(City).where(City.name.ilike(city.name.strip()))
    ).first()

    if existing_city:
        raise HTTPException(status_code=409, detail="City already exists")

    city_data = city.model_dump()
    city_data["name"] = city_data["name"].strip()

    db_city = City(**city_data)

    db.add(db_city)
    db.commit()
    db.refresh(db_city)

    return db_city


# Update an existing city
@app.put("/cities/{city_id}", response_model=CityResponse)
def update_city(
    city_id: int,
    city: CityUpdate,
    db: Session = Depends(get_db)
):
    db_city = db.get(City, city_id)

    if db_city is None:
        raise HTTPException(status_code=404, detail="City not found")

    city_data = city.model_dump()
    city_data["name"] = city_data["name"].strip()

    duplicate = db.scalars(
        select(City).where(
            City.name.ilike(city_data["name"]),
            City.id != city_id
        )
    ).first()

    if duplicate:
        raise HTTPException(status_code=409, detail="City name already exists")

    for key, value in city_data.items():
        setattr(db_city, key, value)

    db.commit()
    db.refresh(db_city)

    return db_city

# List all company locations
@app.get("/company-locations", response_model=list[CompanyLocationResponse])
def get_company_locations(db: Session = Depends(get_db)):
    statement = select(CompanyLocation).order_by(CompanyLocation.id)
    locations = db.scalars(statement).all()
    return locations


# Get a company location by ID
@app.get("/company-locations/{location_id}", response_model=CompanyLocationResponse)
def get_company_location(
    location_id: int,
    db: Session = Depends(get_db)
):
    location = db.get(CompanyLocation, location_id)

    if location is None:
        raise HTTPException(
            status_code=404,
            detail="Company location not found"
        )

    return location


# Create a new company location
@app.post(
    "/company-locations",
    response_model=CompanyLocationResponse,
    status_code=201
)
def create_company_location(
    location: CompanyLocationCreate,
    db: Session = Depends(get_db)
):
    company = db.get(Company, location.company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    city = db.get(City, location.city_id)

    if city is None:
        raise HTTPException(
            status_code=404,
            detail="City not found"
        )

    location_data = location.model_dump()
    db_location = CompanyLocation(**location_data)

    db.add(db_location)
    db.commit()
    db.refresh(db_location)

    return db_location


# Update an existing company location
@app.put(
    "/company-locations/{location_id}",
    response_model=CompanyLocationResponse
)
def update_company_location(
    location_id: int,
    location: CompanyLocationUpdate,
    db: Session = Depends(get_db)
):
    db_location = db.get(CompanyLocation, location_id)

    if db_location is None:
        raise HTTPException(
            status_code=404,
            detail="Company location not found"
        )

    company = db.get(Company, location.company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    city = db.get(City, location.city_id)

    if city is None:
        raise HTTPException(
            status_code=404,
            detail="City not found"
        )

    location_data = location.model_dump()

    for key, value in location_data.items():
        setattr(db_location, key, value)

    db.commit()
    db.refresh(db_location)

    return db_location