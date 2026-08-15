"""
Database profiles for local environment.

Purpose:
- Define database connection profiles used by the QA framework.
- Values are loaded from environment variables defined in `.env`.
- Do not hardcode passwords or other secrets in this file.
- Profiles are passed to the common database keyword/client layer.

Example flow:
.env
  -> database_profiles.py
  -> database_keywords.py
  -> sqlserver_client.py
  -> connection_factory.py
  -> Database
"""

import os
from dotenv import load_dotenv


load_dotenv()


NONPO_DEV = {
    "server": os.getenv("DB_SERVER"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_DATABASE"),
    "username": os.getenv("DB_USERNAME"),
    "password": os.getenv("DB_PASSWORD"),
}


NONPO_MOCK_2 = {
    "server": os.getenv("DB_B_SERVER"),
    "port": os.getenv("DB_B_PORT"),
    "database": os.getenv("DB_B_DATABASE"),
    "username": os.getenv("DB_B_USERNAME"),
    "password": os.getenv("DB_B_PASSWORD"),
}