import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, sessionmaker

DATABASE_URL: str = os.environ.get(
	"DATABASE_URL",
	"postgresql://postgres:postgres@db:5432/gradebook",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine)

class Base(DeclarativeBase):
	pass

def get_db() -> Generator[Session, None, None]:
	db: Session = SessionLocal()
	try:
		yield db
	finally:
		db.close()
