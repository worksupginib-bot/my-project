"""
Validate table schema against the configured specification.

Flow:
vendor_general.yaml
  -> test_schema.py
  -> get_rows()
  -> SQL Server metadata
  -> compare expected schema vs actual schema
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_schema():
    # Load table specification from YAML.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    expected_schema = spec["schema"]

    # Read the actual schema of the configured table from SQL Server metadata.
    query = """
        SELECT
            TABLE_SCHEMA,
            TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME = ?
        ORDER BY TABLE_SCHEMA
    """

    rows = get_rows(
        NONPO_DEV,
        query,
        (table,),
    )

    # Collect all schemas where this table name exists.
    actual_schemas = [
        row["TABLE_SCHEMA"]
        for row in rows
    ]

    # PASS when the expected schema contains the configured table.
    is_valid = expected_schema in actual_schemas

    assert is_valid, (
        f"\nTable: {table}"
        f"\nExpected schema: {expected_schema}"
        f"\nActual schemas: {actual_schemas or ['None']}"
    )