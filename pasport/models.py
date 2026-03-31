from sqlalchemy import Column, Integer, String, Text, LargeBinary
from database import Base


class Passport(Base):
    __tablename__ = "passports"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String)
    photo = Column(LargeBinary)
    ranking = Column(Integer)
    currency = Column(String)
    visa_free = Column(Integer)
    quality_of_life = Column(Integer)
    naturalization_years = Column(Integer)
    description = Column(Text)


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    password = Column(String)
