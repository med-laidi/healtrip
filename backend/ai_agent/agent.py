REQUIRED_FIELDS = [
    "location",
    "symptoms",
    "severity",
    "duration",
]
OPTIONAL_FIELDS = [
    "patient_reported_cause",
]

def get_missing_fields(assessment_data):
    missing = []

    for field in REQUIRED_FIELDS:
        value = assessment_data.get(field)

        if value is None or value == "" or value == []:
            missing.append(field)
    for field in OPTIONAL_FIELDS:
            value = assessment_data.get(field)
    
            if value is None or value == "" or value == []:
                missing.append(field)

    return missing

def determine_next_step(assessment_data):
    missing_fields = get_missing_fields(assessment_data)

    if missing_fields:
        retur= {
            "status": "collecting_information",
            "missing_fields": missing_fields,
            "missing_other_fields": [field for field in OPTIONAL_FIELDS if field in missing_fields],
            "number_of_missing_fields": len(missing_fields),
        }
        print("retur next step  ",retur)
        return retur
    return {
        "status": "assessment_complete",
        "missing_fields": [],
        "number_of_missing_fields": 0,
    }