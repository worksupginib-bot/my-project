"""
Validate database column nullable settings against the configured specification.

Flow:
vendor_general.yaml
  -> test_nullable.py
  -> get_rows()
  -> SQL Server metadata
  -> compare expected nullable vs actual nullable
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_nullable():
    # Load table specification from YAML.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    schema = spec["schema"]

    # Build expected nullable mapping from YAML.
    expected_nullable = {
        field["name"]: field.get("nullable")
        for field in spec["expected_fields"]
    }

    # Read actual nullable settings from SQL Server metadata.
    query = """
        SELECT
            COLUMN_NAME,
            IS_NULLABLE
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

    # Convert SQL Server YES / NO into Python True / False.
    actual_nullable = {
        row["COLUMN_NAME"]: row["IS_NULLABLE"] == "YES"
        for row in rows
    }

    # Compare expected vs actual nullable setting by field name.
    results = []

    for field_name, expected_value in expected_nullable.items():
        actual_value = actual_nullable.get(field_name)

        status = (
            "PASS"
            if actual_value == expected_value
            else "FAIL"
        )

        results.append(
            {
                "field": field_name,
                "expected": expected_value,
                "actual": actual_value,
                "status": status,
            }
        )

    # Build readable output for pytest / HTML report.
    comparison_text = "\n".join(
        (
            f"Field={item['field']} | "
            f"Expected={item['expected']} | "
            f"Actual={item['actual']} | "
            f"Status={item['status']}"
        )
        for item in results
    )

    # Test passes only when all nullable settings match the spec.
    is_valid = all(
        item["status"] == "PASS"
        for item in results
    )

    assert is_valid, (
        f"\nTable: {schema}.{table}"
        f"\nNullable comparison:"
        f"\n{comparison_text}"
    )