"""
Validate database column max length against the configured specification.

Flow:
vendor_general.yaml
  -> test_max_length.py
  -> get_rows()
  -> SQL Server metadata
  -> compare expected max_length vs actual max_length
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_max_length():
    # Load table specification from YAML.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    schema = spec["schema"]

    # Build expected field/max_length mapping from YAML.
    expected_lengths = {
        field["name"]: field.get("max_length")
        for field in spec["expected_fields"]
    }

    # Read actual column names and max lengths from SQL Server metadata.
    query = """
        SELECT
            COLUMN_NAME,
            CHARACTER_MAXIMUM_LENGTH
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

    # Build actual field/max_length mapping from database result.
    actual_lengths = {
        row["COLUMN_NAME"]: row["CHARACTER_MAXIMUM_LENGTH"]
        for row in rows
    }

    # Compare expected vs actual max length by field name.
    results = []

    for field_name, expected_length in expected_lengths.items():
        actual_length = actual_lengths.get(field_name)

        status = (
            "PASS"
            if actual_length == expected_length
            else "FAIL"
        )

        results.append(
            {
                "field": field_name,
                "expected": expected_length,
                "actual": actual_length,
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

    # Test passes only when all max lengths match the spec.
    is_valid = all(
        item["status"] == "PASS"
        for item in results
    )

    assert is_valid, (
        f"\nTable: {schema}.{table}"
        f"\nMax Length comparison:"
        f"\n{comparison_text}"
    )