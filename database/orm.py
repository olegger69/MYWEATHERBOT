from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from .models import Base, User, WeatherReport
from settings import database_config


engine = create_engine(database_config.url, echo=True)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)


def add_user(tg_id: int) -> None:
    session = Session()
    try:
        user = session.query(User).filter(User.tg_id == tg_id).first()
        if user is None:
            session.add(User(tg_id=tg_id))
            session.commit()
    finally:
        session.close()


def set_user_city(tg_id: int, city: str) -> None:
    session = Session()
    try:
        user = session.query(User).filter(User.tg_id == tg_id).first()
        if user is None:
            user = User(tg_id=tg_id, city=city)
            session.add(user)
        else:
            user.city = city
        session.commit()
    finally:
        session.close()


def get_user_city(tg_id: int) -> str | None:
    session = Session()
    try:
        user = session.query(User).filter(User.tg_id == tg_id).first()
        return user.city if user else None
    finally:
        session.close()


def create_report(
    tg_id: int,
    temp: int,
    feels_like: int,
    wind_speed: float,
    pressure_mm: int,
    city: str,
    *,
    temp_water: int | None = None,
    condition: str | None = None,
    icon: str | None = None,
    wind_gust: float | None = None,
    wind_dir: str | None = None,
    pressure_pa: int | None = None,
    humidity: int | None = None,
    cloudness: float | None = None,
    prec_type: int | None = None,
    prec_strength: float | None = None,
    phenom_icon: str | None = None,
    daytime: str | None = None,
    polar: bool | None = None,
    obs_time: int | None = None,
) -> None:
    session = Session()
    try:
        user = session.query(User).filter(User.tg_id == tg_id).first()
        if user is None:
            user = User(tg_id=tg_id)
            session.add(user)
            session.flush()

        report = WeatherReport(
            temp=temp,
            feels_like=feels_like,
            wind_speed=wind_speed,
            pressure_mm=pressure_mm,
            city=city,
            owner=user,
            temp_water=temp_water,
            condition=condition,
            icon=icon,
            wind_gust=wind_gust,
            wind_dir=wind_dir,
            pressure_pa=pressure_pa,
            humidity=humidity,
            cloudness=cloudness,
            prec_type=prec_type,
            prec_strength=prec_strength,
            phenom_icon=phenom_icon,
            daytime=daytime,
            polar=polar,
            obs_time=obs_time,
        )
        session.add(report)
        session.commit()
    finally:
        session.close()


def get_reports(tg_id: int) -> list[WeatherReport]:
    session = Session()
    try:
        user = session.query(User).filter(User.tg_id == tg_id).first()
        if not user:
            return []
        reports = (
            session.query(WeatherReport)
            .filter(WeatherReport.owner_id == user.id)
            .order_by(WeatherReport.created_at.desc())
            .all()
        )
        return reports
    finally:
        session.close()


def delete_user_report(report_id: int) -> None:
    session = Session()
    try:
        report = session.get(WeatherReport, report_id)
        if report:
            session.delete(report)
            session.commit()
    finally:
        session.close()


def get_all_users():
    session = Session()
    try:
        rows = (
            session.query(
                User,
                func.count(WeatherReport.id).label("reports_count"),
            )
            .outerjoin(WeatherReport, WeatherReport.owner_id == User.id)
            .group_by(User.id)
            .order_by(User.created_at.asc())
            .all()
        )
        return rows
    finally:
        session.close()
