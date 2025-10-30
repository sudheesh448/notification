import datetime
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Float,
    UniqueConstraint,
    func,
    Boolean,
    event
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from sqlalchemy.orm import declared_attr


Base = declarative_base()


"""
Available Tables :
------------------
UserDetails
"""


##############------------- Main tables --------- ################

class UserDetails(Base):
    __tablename__ = "user_details"

    id = Column(Integer, primary_key=True)
    user_id = Column(String, nullable=False, unique=True)  # Make user_id unique
    username = Column(String, nullable=False, unique=True)
    role = Column(String, nullable=False)

    