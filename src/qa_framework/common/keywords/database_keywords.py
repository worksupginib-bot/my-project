"""
Common database keywords.

Purpose:
- Provide stable database actions for tests and modules.
- Hide database implementation details from callers.
- Accept database profile data as input.

Flow:
database_profiles.py
  -> database_keywords.py
  -> sqlserver_client.py
  -> connection_factory.py
  -> Database
"""

from qa_framework.common.database.connection_factory import create_connection
from qa_framework.common.database.sqlserver_client import fetch_all


def connect_database(db_profile):
    """
    Create and return a database connection
    using the selected database profile.
    """

    return create_connection(db_profile)


def get_rows(db_profile, query, params=None):
    """
    Execute a SELECT query and return all rows.

    The caller only needs to provide:
    - database profile
    - SQL query
    - optional query parameters
    """

    return fetch_all(
        db_profile=db_profile,
        query=query,
        params=params,
    )


