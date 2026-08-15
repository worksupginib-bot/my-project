"""
Create database connections from database profile data.

Flow:
database_profiles.py
  -> connection_factory.py
  -> Database
"""

import pyodbc


def create_connection(db_profile):
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={db_profile['server']},{db_profile['port']};"
        f"DATABASE={db_profile['database']};"
        f"UID={db_profile['username']};"
        f"PWD={db_profile['password']};"
        "Encrypt=no;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)

