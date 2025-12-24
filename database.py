from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://postgres:password@localhost/opportunities_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    company = Column(String, nullable=True)  # <--- NEW COLUMN
    link = Column(String, unique=True)
    description = Column(Text, nullable=True)
    source_domain = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.drop_all(bind=engine)  # <--- WIPES OLD DATA TO ADD NEW COLUMN
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database Reset & Upgraded!")
