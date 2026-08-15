"""
Test database connection and SELECT using shared database keywords.

Flow:
NONPO_DEV
  -> get_rows()
  -> fetch_all()
  -> create_connection()
  -> NonPO_dev
"""

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


def test_select_nonpo_dev():
    # Execute a simple SELECT query against NONPO_DEV.
    rows = get_rows(
        NONPO_DEV,
        "SELECT DB_NAME() AS DatabaseName"
    )

    # Verify that the query returned a result.
    assert rows[0]["DatabaseName"] == "NonPO_dev"