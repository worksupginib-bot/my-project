from pathlib import Path

import yaml

from clients.db_client import fetch_all
from Validators.schema_validator import compare_fields


def test_vendor_table_structure():
    # 1. อ่าน Expected Structure
    config_path = Path(
        "mappings/syncs/NonPo/Vendor_general/table_fields.yaml"
    )

    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    expected_fields = config["expected_fields"]
    schema = config["schema"]
    table = config["table"]

    # 2. อ่าน SQL
    query = Path(
        "sql/common/get_table_fields.sql"
    ).read_text()

    # 3. Query Actual Structure จาก DB
    rows = fetch_all(query, (schema, table))
    actual_fields = [row.COLUMN_NAME for row in rows]

    # 4. Compare Expected vs Actual
    result = compare_fields(
        expected_fields,
        actual_fields
    )

    # 5. แสดงผล
    print(f"\nTable: {schema}.{table}")
    print(f"Missing Fields: {result['missing_fields']}")
    print(f"Extra Fields: {result['extra_fields']}")

    # 6. ตัดสิน Test
    assert result["passed"], (
        f"Table structure validation failed. "
        f"Missing fields: {result['missing_fields']}"
    )