"""
Validate unique key columns against the configured specification.

Flow:
vendor_general.yaml
  -> test_unique_key.py
  -> get_rows()
  -> SQL Server metadata
  -> compare expected unique key vs actual unique key
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_unique_key():
    # Load table specification.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    schema = spec["schema"]
    expected_unique_key = spec["unique_key"]

    # Read unique index / unique constraint columns from SQL Server.
    query = """
        SELECT
            c.name AS COLUMN_NAME,
            ic.key_ordinal AS KEY_POSITION
        FROM sys.indexes i
        INNER JOIN sys.index_columns ic
            ON i.object_id = ic.object_id
            AND i.index_id = ic.index_id
        INNER JOIN sys.columns c
            ON ic.object_id = c.object_id
            AND ic.column_id = c.column_id
        INNER JOIN sys.tables t
            ON i.object_id = t.object_id
        INNER JOIN sys.schemas s
            ON t.schema_id = s.schema_id
        WHERE s.name = ?
          AND t.name = ?
          AND i.is_unique = 1
          AND ic.key_ordinal > 0
        ORDER BY ic.key_ordinal;
    """

    rows = get_rows(
        NONPO_DEV,
        query,
        (schema, table),
    )

    # Convert DB result into ordered list of unique key columns.
    actual_unique_key = [
        row["COLUMN_NAME"]
        for row in rows
    ]

    # Compare expected vs actual unique key exactly by order.
    assert expected_unique_key == actual_unique_key, (
        f"\nTable: {schema}.{table}"
        f"\nExpected unique key: {expected_unique_key}"
        f"\nActual unique key:   {actual_unique_key}"
    )