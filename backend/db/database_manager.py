from datetime import datetime
from typing import List, Dict
from sqlalchemy import create_engine, String, Integer, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


class Base(DeclarativeBase):
    pass


class Breach(Base):
    __tablename__ = "breaches"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(128))
    year: Mapped[int] = mapped_column(Integer)
    leaked_fields: Mapped[str] = mapped_column(String(512))  # comma-separated


class QueryLog(Base):
    __tablename__ = "queries"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_input: Mapped[str] = mapped_column(String(256))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    result_status: Mapped[str] = mapped_column(String(32))
    match_count: Mapped[int] = mapped_column(Integer, default=0)


class DatabaseManager:
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url, echo=False)

    def init_db(self):
        Base.metadata.create_all(self.engine)

    def seed_sample_data(self):
        with Session(self.engine) as s:
            if s.query(Breach).count() == 0:
                samples = [
                    Breach(source="LinkedIn", year=2012, leaked_fields="emails,passwords"),
                    Breach(source="Dropbox", year=2012, leaked_fields="emails,passwords"),
                    Breach(source="Adobe", year=2013, leaked_fields="emails,passwords,username"),
                    Breach(source="Collection #1", year=2019, leaked_fields="emails,passwords"),
                ]
                s.add_all(samples)
                s.commit()

    def get_breaches(self) -> List[Dict]:
        with Session(self.engine) as s:
            items = s.query(Breach).all()
            return [
                {
                    "id": b.id,
                    "source": b.source,
                    "year": b.year,
                    "leaked_fields": b.leaked_fields.split(",") if b.leaked_fields else [],
                }
                for b in items
            ]

    def record_query(self, user_input: str, result_status: str, match_count: int, timestamp: datetime):
        with Session(self.engine) as s:
            q = QueryLog(user_input=user_input, result_status=result_status, match_count=match_count, timestamp=timestamp)
            s.add(q)
            s.commit()

    def get_stats(self) -> Dict:
        with Session(self.engine) as s:
            total = s.query(QueryLog).count()
            compromised = s.query(QueryLog).filter(QueryLog.result_status == "compromised").count()
            safe = s.query(QueryLog).filter(QueryLog.result_status == "safe").count()
            return {
                "total_queries": total,
                "compromised": compromised,
                "safe": safe,
            }
