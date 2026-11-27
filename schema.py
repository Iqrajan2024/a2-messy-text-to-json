# Import BaseModel from the Python validation library pydantic to define the data model 
from pydantic import BaseModel

# Define the pydantic model with the required fields
class Extracted(BaseModel):
    job_title: str | None = None
    company: str | None = None
    location: str | None = None
    experience_years: float | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    salary_period: str | None = None
    salary_currency: str | None = None
    work_mode: str | None = None
    employment_type: str | None = None
    application_email: str | None = None