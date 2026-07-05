from database import Base

from sqlalchemy import Integer,String,Column,ForeignKey

from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "User"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True)
    username = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)

    # One user can have many notes
    notes = relationship("Notes", back_populates="owner")


class Notes(Base):
    __tablename__ = "Notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)

    # Foreign Key
    owner_id = Column(Integer, ForeignKey("User.id"))

    # Relationship
    owner = relationship("User", back_populates="notes")