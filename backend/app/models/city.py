
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class City(Base):
    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )
    county: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    locations = relationship(
        "CompanyLocation",
        back_populates="city"
    )
