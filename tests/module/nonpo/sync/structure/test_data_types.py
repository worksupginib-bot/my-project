"""
Validate database column data types against the configured specification.

Flow:
vendor_general.yaml
  -> test_data_types.py
  -> get_rows()
  -> SQL Server metadata
  -> compare expected type vs actual type
  -> PASS / FAIL
"""

import yaml

from config.environments.local.database_profiles import NONPO_DEV
from qa_framework.common.keywords.database_keywords import get_rows


SPEC_PATH = "config/module/nonpo/structure/vendor_general.yaml"


def test_data_types():
    # Load table specification from YAML.
    with open(SPEC_PATH, "r", encoding="utf-8") as file:
        spec = yaml.safe_load(file)

    table = spec["table"]
    schema = spec["schema"]

    # Build expected field/type mapping from YAML.
    expected_types = {
        field["name"]: field["type"]
        for field in spec["expected_fields"]
    }

    # Read actual column names and data types from SQL Server metadata.
    query = """
        SELECT
            COLUMN_NAME,
            DATA_TYPE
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

    # Build actual field/type mapping from database result.
    actual_types = {
        row["COLUMN_NAME"]: row["DATA_TYPE"]
        for row in rows
    }

    # Compare each expected field with the actual DB data type.
    results = []

    for field_name, expected_type in expected_types.items():
        actual_type = actual_types.get(field_name)

        status = (
            "PASS"
            if actual_type == expected_type
            else "FAIL"
        )

        results.append(
            {
                "field": field_name,
                "expected": expected_type,
                "actual": actual_type,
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

    # Test passes only when every field has the correct data type.
    is_valid = all(
        item["status"] == "PASS"
        for item in results
    )

    assert is_valid, (
        f"\nTable: {schema}.{table}"
        f"\nData Type comparison:"
        f"\n{comparison_text}"
    )