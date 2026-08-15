"""
Compare expected table fields with actual database fields by position.

Purpose:
- Compare Spec field and DB field one-by-one.
- Return PASS when both names match.
- Return FAIL when names do not match.
- Preserve field order for reporting.
"""


def validate_table_fields(expected_fields, actual_fields):
    results = []

    max_length = max(
        len(expected_fields),
        len(actual_fields),
    )

    for index in range(max_length):
        expected = (
            expected_fields[index]
            if index < len(expected_fields)
            else None
        )

        actual = (
            actual_fields[index]
            if index < len(actual_fields)
            else None
        )

        status = "PASS" if expected == actual else "FAIL"

        results.append(
            {
                "position": index + 1,
                "expected": expected,
                "actual": actual,
                "status": status,
            }
        )

    return {
        "is_valid": all(
            item["status"] == "PASS"
            for item in results
        ),
        "field_results": results,
    }