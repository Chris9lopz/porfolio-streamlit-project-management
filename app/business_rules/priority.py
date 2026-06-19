from __future__ import annotations


def priority_score(urgency: int, importance: int) -> int:
    return urgency * importance


def classify_priority(urgency: int, importance: int) -> str:
    score = priority_score(urgency, importance)
    if score >= 20:
        return "Critica"
    if score >= 12:
        return "Alta"
    if score >= 6:
        return "Media"
    return "Baja"


def eisenhower_quadrant(urgency: int, importance: int) -> str:
    high_urgency = urgency >= 3
    high_importance = importance >= 3
    if high_urgency and high_importance:
        return "Hacer Ahora"
    if not high_urgency and high_importance:
        return "Planificar"
    if high_urgency and not high_importance:
        return "Delegar"
    return "Eliminar"
