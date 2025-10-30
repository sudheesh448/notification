"""This module contains the functions and classes that can be used as dependencies
for the different path operations present in the application.
"""
from helpers.data_base.db_connection import SessionLocal


def make_db(): # type: ignore
    """
    Provides a database session for interacting with the database.

    Yields:
        Session: An instance of the database session. 
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()