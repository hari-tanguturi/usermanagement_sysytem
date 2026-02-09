from sqlalchemy import Column, Integer, String, DateTime, Sequence
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    user_id_seq = Sequence('user_id_seq', start=1000, increment=1)
    id = Column(Integer, user_id_seq, primary_key=True, server_default=user_id_seq.next_value(), index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    mobile_number = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)
    status = Column(String, default="INACTIVE", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
