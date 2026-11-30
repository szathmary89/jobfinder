from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class CompanyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    website: HttpUrl | None = None
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Company name cannot be empty")

        return value


class CompanyUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    website: HttpUrl | None = None
    description: str | None = None
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Company name cannot be empty")

        return value


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    website: str | None
    description: str | None
    is_active: bool