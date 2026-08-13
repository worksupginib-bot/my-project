from pathlib import Path

from clients.Database.DatabaseNonPo.sqlserver_client import SQLServerClient
from utils.sync.config_loader import load_yaml
from validators.table_fields_validator import validate_table_fields


PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_vendor_general_table_fields():

    # -------------------------------------------------
    # Step 1: Load Config + Expected Fields
    # -------------------------------------------------
    config = load_yaml(
        "mappings/syncs/NonPo/Vendor_general/table_fields.yaml"
    )

    database = config["target"]["database"]
    schema = config["target"]["schema"]
    table = config["target"]["table"]

    expected_fields = config["fields"]

    # -------------------------------------------------
    # Step 2: Load SQL
    # -------------------------------------------------
    query_path = (
        PROJECT_ROOT
        / "sql"
        / "common"
        / "get_table_fields.sql"
    )

    query = query_path.read_text(
        encoding="utf-8"
    )

    # -------------------------------------------------
    # Step 3: Query Actual Fields from DB
    # -------------------------------------------------
    db = SQLServerClient(
        database=database
    )

    rows = db.fetch_all(
        query,
        params=[
            schema,
            table
        ]
    )

    actual_fields = [
        row["COLUMN_NAME"]
        for row in rows
    ]

    # -------------------------------------------------
    # Step 4: Compare Expected vs Actual
    # -------------------------------------------------
    result = validate_table_fields(
        expected_fields,
        actual_fields
    )

    # -------------------------------------------------
    # Step 5: Verify Result
    # -------------------------------------------------
    assert result["passed"], (
        "\n"
        "Table field validation FAILED\n"
        f"Database       : {database}\n"
        f"Schema         : {schema}\n"
        f"Table          : {table}\n"
        f"Missing Fields : {result['missing_fields']}\n"
        f"Extra Fields   : {result['extra_fields']}\n"
    )