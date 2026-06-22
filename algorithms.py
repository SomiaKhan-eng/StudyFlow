from datetime import date, datetime, timedelta

def generate_study_plan(exam_date: str, difficulty: int, total_topics: int, daily_hours: float) -> dict:
    try:
        exam = datetime.strptime(exam_date, "%Y-%m-%d").date()
    except Exception:
        return {"error": "Invalid exam date format. Use YYYY-MM-DD"}

    today = date.today()
    days_left = (exam - today).days

    if days_left <= 0:
        return {"message": "Exam date has passed or is today!", "schedule": []}

    if total_topics <= 0:
        return {"message": "All topics completed!", "schedule": []}
    diff_multiplier = {1: 0.5, 2: 0.75, 3: 1.0, 4: 1.3, 5: 1.6}.get(difficulty, 1.0)
    topics_per_hour = round(1.0 / diff_multiplier, 2)
    total_capacity = daily_hours * days_left * topics_per_hour

    # Scale factor if we have more topics than capacity
    scale = min(1.0, total_capacity / total_topics) if total_topics > 0 else 1.0

    schedule = []
    topics_remaining = total_topics

    for i in range(days_left):
        current_day = today + timedelta(days=i)
        day_label = current_day.strftime("%b %d (%A)")

        # Buffer: lighter load day before exam
        is_buffer_day = (i == days_left - 1)
        effective_hours = daily_hours * 0.5 if is_buffer_day else daily_hours

        # Early-loading: front-load more topics in first 60% of days
        if i < days_left * 0.6:
            load_factor = 1.2
        elif is_buffer_day:
            load_factor = 0.4
        else:
            load_factor = 0.9

        topics_today = min(
            topics_remaining,
            max(1, round(effective_hours * topics_per_hour * load_factor * scale))
        )

        if topics_remaining <= 0:
            break

        topics_today = min(topics_today, topics_remaining)
        hours_needed = round(topics_today / topics_per_hour, 1)

        schedule.append({
            "date": str(current_day),
            "day": day_label,
            "topics": topics_today,
            "hours": hours_needed,
            "note": "📖 Buffer day - light review" if is_buffer_day else f"📚 Study session"
        })

        topics_remaining -= topics_today

    return {
        "days_until_exam": days_left,
        "topics_per_day_avg": round(total_topics / max(days_left, 1), 1),
        "hours_per_day": daily_hours,
        "difficulty_level": difficulty,
        "schedule": schedule,
        "total_scheduled": total_topics - max(topics_remaining, 0)
    }


def calculate_burnout_score(work_hours: float, sleep_hours: float, stress_level: int) -> float:

    if work_hours <= 4:
        work_score = 10
    elif work_hours <= 6:
        work_score = 20
    elif work_hours <= 8:
        work_score = 45
    elif work_hours <= 10:
        work_score = 70
    elif work_hours <= 12:
        work_score = 85
    else:
        work_score = 100

    if sleep_hours >= 9:
        sleep_score = 5
    elif sleep_hours >= 7:
        sleep_score = 15
    elif sleep_hours >= 6:
        sleep_score = 40
    elif sleep_hours >= 5:
        sleep_score = 65
    elif sleep_hours >= 4:
        sleep_score = 85
    else:
        sleep_score = 100

    stress_score = (stress_level / 10) * 100

    final_score = (
        work_score  * 0.35 +
        sleep_score * 0.40 +
        stress_score * 0.25
    )

    return round(min(final_score, 100), 1)
