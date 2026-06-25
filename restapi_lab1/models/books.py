from sqlalchemy import Column, Integer, String

from database import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(String(36), primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    author = Column(String(100), nullable=False)
    description = Column(String(500), nullable=False)
    status = Column(String(20), nullable=False)
    year = Column(Integer, nullable=False)