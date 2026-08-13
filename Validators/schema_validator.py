def compare_fields(expected_fields, actual_fields):
    expected_upper = {field.upper() for field in expected_fields}
    actual_upper = {field.upper() for field in actual_fields}

    missing_fields = [
        field
        for field in expected_fields
        if field.upper() not in actual_upper
    ]

    extra_fields = [
        field
        for field in actual_fields
        if field.upper() not in expected_upper
    ]

    passed = len(missing_fields) == 0

    return {
        "passed": passed,
        "missing_fields": missing_fields,
        "extra_fields": extra_fields,
    }