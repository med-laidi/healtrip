from .constants import RED_FLAG_SYMPTOMS


def get_red_flags(symptoms: list[str]) -> list[str]:
    return [
        symptom
        for symptom in symptoms
        if symptom in RED_FLAG_SYMPTOMS
    ]


def has_red_flags(symptoms: list[str]) -> bool:
    return bool(get_red_flags(symptoms))