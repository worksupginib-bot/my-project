"""
Validate database table fields against the configured specification.

Flow:
vendor_general.yaml
  -> test_table_fields.py
  -> get_rows()
  -> SQL Server metadata
  -> validate_table_fields()
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows
from qa_framework.module_validate.nonpo.validators.table_fields_validator import (
    validate_table_fields,
)


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_table_fields():
    # Load expected table structure from YAML specification.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    schema = spec["schema"]
    expected_fields = spec["expected_fields"]

    # Read actual column names from SQL Server metadata.
    query = """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = ?
          AND TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
    """

    rows = get_rows(
        NONPO_DEV,
        query,
        (schema, table),
    )

    # Convert query result into a list of actual DB field names.
    actual_fields = [
        row["COLUMN_NAME"]
        for row in rows
    ]

    # Compare Spec vs DB one-by-one by position.
    result = validate_table_fields(
        expected_fields,
        actual_fields,
    )

    # Build readable field-by-field result.
    comparison_text = "\n".join(
        (
            f"Position {item['position']}: "
            f"Expected={item['expected']} | "
            f"Actual={item['actual']} | "
            f"Status={item['status']}"
        )
        for item in result["field_results"]
    )

    # Fail if any Spec field does not match the DB field
    # at the same position.
    assert result["is_valid"], (
        f"\nTable: {schema}.{table}"
        f"\nField comparison:"
        f"\n{comparison_text}"
    )