from __future__ import annotations


def capacity_percentage(assigned_effort: float, weekly_availability: float) -> float:
    if weekly_availability <= 0:
        return 0.0
    return round((assigned_effort / weekly_availability) * 100, 2)


def capacity_status(percentage: float) -> str:
    if percentage < 80:
        return "Verde"
    if percentage <= 100:
        return "Amarillo"
    return "Rojo"
