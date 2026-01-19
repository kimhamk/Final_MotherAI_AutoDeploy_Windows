
import math
import time

def basal_metabolic_rate(weight_kg, height_cm, age, sex='male'):
    # Mifflin-St Jeor Equation
    if sex == 'male':
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

def circadian_factor(timestamp=None):
    # simplified: peak productivity at midday (12:00) local, low at midnight
    if timestamp is None:
        timestamp = time.time()
    local_hour = (timestamp / 3600) % 24
    # cosine shape: max at 14h, min at 2h
    peak = 14
    diff = abs(local_hour - peak)
    # scaled between 0.5 and 1.5
    return 1 + 0.5 * math.cos((diff / 24) * 2 * math.pi)

def stress_modifier(stress_level):
    # stress_level between 0 (none) and 1 (max); high stress reduces effective throughput
    return max(0.1, 1 - 0.5 * stress_level)
