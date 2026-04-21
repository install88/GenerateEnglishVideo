from __future__ import annotations

import random


TOPICS = [
    ("ordering coffee", "polite requests and menu questions"),
    ("making weekend plans", "friendly suggestions and confirming details"),
    ("arriving late to meet a friend", "apologies and rescheduling"),
    ("shopping for groceries", "asking for help and comparing options"),
    ("visiting a bookstore", "recommendations and casual opinions"),
    ("talking before work", "small talk and daily routines"),
    ("choosing lunch", "preferences and quick decisions"),
    ("planning a short trip", "travel vocabulary and practical discussion"),
    ("studying in a cafe", "asking for favors and making conversation"),
    ("meeting after class", "follow-up questions and making plans"),
]


def pick_topic(user_topic: str | None) -> tuple[str, str]:
    if user_topic:
        return user_topic.strip(), "natural daily English conversation"
    return random.choice(TOPICS)
