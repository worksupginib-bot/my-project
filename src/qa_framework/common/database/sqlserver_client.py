"""
Common SQL Server client.

Purpose:
- Execute SQL queries using an existing database profile.
- Keep SQL Server specific logic out of tests and keywords.
- Reuse the same client for multiple database profiles.

Flow:
database_keywords.py
  -> sqlserver_client.py
  -> connection_factory.py
  -> Database
"""

from qa_framework.common.database.connection_factory import create_connection


def fetch_all(db_profile, query, params=None):
    """
    Execute a SELECT query and return all rows as a list of dictionaries.
    """

    # Create a database connection from the selected profile.
    with create_connection(db_profile) as conn:
        cursor = conn.cursor()

        # Execute query with or without parameters.
        if params is None:
            cursor.execute(query)
        else:
            cursor.execute(query, params)

        # Read column names from the query result.
        columns = [column[0] for column in cursor.description]

        # Convert each database row into a dictionary.
        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]