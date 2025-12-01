from datetime import datetime

from sqlalchemy import BigInteger, String, DateTime, Integer, ForeignKey, Float, Boolean
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)

    city: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    reports: Mapped[list["WeatherReport"]] = relationship(
        back_populates="owner", cascade="all, delete-orphan"
    )


class WeatherReport(Base):
    __tablename__ = "weather_reports"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    temp: Mapped[int] = mapped_column()
    feels_like: Mapped[int] = mapped_column()
    wind_speed: Mapped[float] = mapped_column()
    pressure_mm: Mapped[int] = mapped_column()

    # новые поля из fact
    temp_water: Mapped[int | None] = mapped_column(nullable=True)
    condition: Mapped[str | None] = mapped_column(String(50), nullable=True)
    icon: Mapped[str | None] = mapped_column(String(50), nullable=True)
    wind_gust: Mapped[float | None] = mapped_column(nullable=True)
    wind_dir: Mapped[str | None] = mapped_column(String(5), nullable=True)
    pressure_pa: Mapped[int | None] = mapped_column(nullable=True)
    humidity: Mapped[int | None] = mapped_column(nullable=True)
    cloudness: Mapped[float | None] = mapped_column(nullable=True)
    prec_type: Mapped[int | None] = mapped_column(nullable=True)
    prec_strength: Mapped[float | None] = mapped_column(nullable=True)
    phenom_icon: Mapped[str | None] = mapped_column(String(50), nullable=True)
    daytime: Mapped[str | None] = mapped_column(String(1), nullable=True)
    polar: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    obs_time: Mapped[int | None] = mapped_column(nullable=True)

    city: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    owner_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE")
    )
    owner: Mapped[User] = relationship(back_populates="reports")
