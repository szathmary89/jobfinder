from pydantic import BaseModel, ConfigDict, Field, field_validator


class CityCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    county: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("City name cannot be empty")

        return value


class CityUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    county: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("City name cannot be empty")

        return value


class CityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    county: str | None