from pydantic import BaseModel, ConfigDict, Field


class CompanyLocationCreate(BaseModel):
    company_id: int = Field(gt=0)
    city_id: int = Field(gt=0)
    address: str | None = Field(default=None, max_length=500)


class CompanyLocationUpdate(BaseModel):
    company_id: int = Field(gt=0)
    city_id: int = Field(gt=0)
    address: str | None = Field(default=None, max_length=500)
    is_active: bool = True


class CompanyLocationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    city_id: int
    address: str | None
    is_active: bool