from sqlalchemy import create_engine, Column, String, Integer, ForeignKey
from sqlalchemy.orm import sessionmaker, Session, relationship
from sqlalchemy.ext.declarative import declarative_base
from contextlib import contextmanager
from typing import Generator

PPED_TEST_DB_URL = "postgresql://postgres:JR_11065250@localhost:5432/p4_pped_test"

engine = create_engine(PPED_TEST_DB_URL)
pped_test_db_sessions = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

@contextmanager
def get_session() -> Generator[Session, None, None]:
    pped_test_db_session = pped_test_db_sessions()
    try:
        yield pped_test_db_session
    finally:
        pped_test_db_session.close()


class FineTuningData(Base):
    __tablename__ = "fine_tuning_data"

    run_name = Column(String, primary_key=True, index=True)
    model_name = Column(String)
    epochs = Column(Integer)
    device = Column(String)
    imgsz = Column(Integer)
    patience = Column(Integer)
    user_email = Column(
        String,
        ForeignKey("user_data.user_email", onupdate="CASCADE"),
        index=True
    )

    user = relationship("UserData", back_populates="fine_tune")


class UserData(Base):
    __tablename__ = "user_data"

    user_email = Column(String, primary_key=True, index=True)
    username = Column(String)
    password = Column(String)

    fine_tune = relationship("FineTuningData", back_populates="user")


Base.metadata.create_all(bind=engine)