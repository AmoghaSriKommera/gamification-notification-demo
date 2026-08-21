from threading import Lock

_lock = Lock()

_state = {
    "user_id": "student-1",
    "user_name": "Amogha",
    "xp": 0,
    "completed_lessons": 0,
    "completed_quizzes": 0,
    "completed_courses": 0,
    "badges": [],
    "events": [],
}


def get_state():
    with _lock:
        return {
            **_state,
            "badges": list(_state["badges"]),
            "events": list(_state["events"]),
        }


def reset():
    with _lock:
        _state["xp"] = 0
        _state["completed_lessons"] = 0
        _state["completed_quizzes"] = 0
        _state["completed_courses"] = 0
        _state["badges"] = []
        _state["events"] = []


def apply_event(event_type: str, item_name: str):
    with _lock:
        xp = {
            "LESSON_COMPLETED": 10,
            "QUIZ_COMPLETED": 50,
            "COURSE_COMPLETED": 500,
        }.get(event_type, 0)

        _state["xp"] += xp

        if event_type == "LESSON_COMPLETED":
            _state["completed_lessons"] += 1
        elif event_type == "QUIZ_COMPLETED":
            _state["completed_quizzes"] += 1
        elif event_type == "COURSE_COMPLETED":
            _state["completed_courses"] += 1

        # Local demo rules mirror the type of rules we want OASIS to own.
        if _state["completed_quizzes"] >= 5 and "Quiz Master" not in _state["badges"]:
            _state["badges"].append("Quiz Master")

        if _state["completed_lessons"] >= 10 and "Quick Learner" not in _state["badges"]:
            _state["badges"].append("Quick Learner")

        _state["events"].append({
            "event_type": event_type,
            "item_name": item_name,
            "xp": xp,
        })

        return xp, list(_state["badges"])
