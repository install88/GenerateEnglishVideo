from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
import math
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .models import DialogueLine, EpisodeScript, Speaker


CHANNEL_NAME = "Daily English with Winnie and Aster"
FEMALE_SPEAKER = Speaker("female", "Winnie", "warm, expressive, friendly")
MALE_SPEAKER = Speaker("male", "Aster", "calm, expressive, thoughtful")

OPENERS = [
    ("Hey, you made it.", "Sorry, the line outside was longer than I expected."),
    ("Hi, thanks for waiting.", "No problem. I just sat down a minute ago."),
    ("This cafe looks cozy today.", "Yeah, it feels quieter than usual, which is nice."),
]

MOODS = ["cheerful", "friendly", "relaxed", "thoughtful", "encouraging"]

TRANSITIONS = [
    (
        "Maybe we should turn this into a real example instead of only talking about it.",
        "Good idea. A realistic example is easier to remember after the video ends.",
    ),
    (
        "I also want to learn answers that sound calm and natural, not too formal.",
        "Then let's use everyday wording that feels warm and easy to copy.",
    ),
    (
        "Sometimes I understand the question, but I still need a second to organize my answer.",
        "That is normal, so we can practice short response patterns you can reuse quickly.",
    ),
    (
        "If I only memorize one sentence, I get nervous when the conversation changes.",
        "Right, so it helps to learn a few flexible phrases instead of only one perfect line.",
    ),
    (
        "I like expressions that buy me a little time while I think.",
        "Those are useful because they make you sound engaged even when you need a moment.",
    ),
    (
        "Can we keep the tone friendly but still clear?",
        "Absolutely. Friendly and clear is usually the best combination in daily English.",
    ),
    (
        "It also helps when I can picture the situation in my head.",
        "That is why scene-based practice works so well for listening and speaking.",
    ),
    (
        "I want people to feel comfortable talking with me, even if my English is simple.",
        "A warm tone does that. Simple English with good tone often sounds better than complicated English.",
    ),
]

PRACTICE_EXCHANGES = [
    (
        "If I wanted to start politely, I could say, 'Hi, could I ask you something?'",
        "Yes, and that opening sounds natural because it is soft, clear, and easy to respond to.",
    ),
    (
        "Then maybe I could add one detail, so the other person understands what I mean.",
        "Exactly. One useful detail keeps the sentence practical without making it too long.",
    ),
    (
        "If the other person speaks quickly, I could say, 'Sorry, could you say that one more time?'",
        "That works well because it is direct, polite, and very common in real conversations.",
    ),
    (
        "And if I need time, I could say, 'Let me think for a second.'",
        "That is great because it sounds natural and gives you breathing room without silence.",
    ),
    (
        "I also want to react in a more natural way instead of answering too suddenly.",
        "Small reactions like 'I see,' 'That makes sense,' or 'Oh, got it' help a lot.",
    ),
    (
        "So the conversation becomes smoother even if my vocabulary is not advanced.",
        "Exactly. Smooth rhythm is often more important than difficult words in daily conversation.",
    ),
    (
        "I notice that when I smile, my voice sounds more open too.",
        "It does, and listeners can often hear that warmth even in a short sentence.",
    ),
    (
        "Maybe I should practice the same idea in two or three different ways.",
        "That is one of the fastest ways to sound flexible instead of memorized.",
    ),
    (
        "For example, I could say, 'That sounds good,' or 'That works for me,' or 'I'm okay with that.'",
        "Yes, and each one gives you a slightly different feeling while keeping the same meaning.",
    ),
    (
        "I like learning phrases that make me sound relaxed.",
        "That is smart, because relaxed speakers are easier to understand and easier to talk to.",
    ),
]

RECAP_EXCHANGES = [
    (
        "Let me check if I remember the key idea from today.",
        "Go ahead. Summarizing out loud is a great way to lock it in.",
    ),
    (
        "First, I should keep my sentences short and clear.",
        "Right, and then use a friendly tone so the conversation feels easy.",
    ),
    (
        "Second, I can use small reaction phrases before giving a full answer.",
        "Exactly. That makes your English sound more natural and connected.",
    ),
    (
        "Third, if I need more time, I can say that honestly instead of freezing.",
        "Yes. A simple time-buying phrase is better than a long silence.",
    ),
    (
        "And finally, I should practice useful lines that fit real life.",
        "That is the best kind of practice because you can use it right away.",
    ),
]


def _build_learning_arc(topic: str, focus: str) -> list[tuple[str, str]]:
    base_pairs = [
        (
            f"I've been thinking about {topic} all morning.",
            f"Really? That sounds like a good chance to practice {focus}.",
        ),
        (
            "I know the basic words, but I still want to sound more natural.",
            "Then let's keep it simple and say things the way people really talk.",
        ),
        (
            "Good idea. I want sentences I can actually use this week.",
            "Perfect. Real conversations are better when they feel specific and easy to remember.",
        ),
        (
            "If I get stuck, I usually pause too long.",
            "That's normal. A short, clear sentence is better than waiting for a perfect one.",
        ),
        (
            "Can we practice a few different ways to say the same thing?",
            "Sure. That helps you sound flexible instead of memorized.",
        ),
        (
            "I also want to sound polite without sounding too formal.",
            "Then we should mix natural phrases with a friendly tone.",
        ),
        (
            "Sometimes I understand everything, but I don't know how to reply quickly.",
            "In that case, having a few ready-made responses can really help.",
        ),
        (
            "I like learning expressions that make the conversation flow better.",
            "Right. Small linking phrases make you sound more comfortable and confident.",
        ),
        (
            "I guess confidence is a big part of speaking well.",
            "Definitely. If your tone is calm, even simple English sounds strong.",
        ),
        (
            "Let's make this feel like a real conversation, then.",
            "I'm in. We'll keep it natural and useful.",
        ),
        (
            "What would be a good first sentence in this situation?",
            "Start with something clear, friendly, and easy to answer.",
        ),
        (
            "And after that, I can ask a follow-up question, right?",
            "Exactly. That keeps the conversation moving without pressure.",
        ),
        (
            "I notice native speakers often react before giving a full answer.",
            "Yes, even a small reaction like 'That makes sense' or 'Sounds good' helps a lot.",
        ),
        (
            "That sounds easier than trying to make every sentence impressive.",
            "It is. Good conversation is usually about connection, not performance.",
        ),
        (
            "I want to remember a few lines from today after we leave.",
            "Then let's repeat the strongest phrases in a natural way.",
        ),
        (
            "Maybe I should also listen for tone, not just vocabulary.",
            "Absolutely. Tone carries feeling, and feeling makes your English sound alive.",
        ),
        (
            "When I speak too fast, I make more mistakes.",
            "Then slow down just enough to stay clear and comfortable.",
        ),
        (
            "I like that this doesn't feel like a textbook lesson.",
            "That's the goal. Useful English should fit into your real life.",
        ),
        (
            "Can we end with a short version I could actually use today?",
            "Of course. A practical ending makes the whole conversation easier to remember.",
        ),
        (
            "Thanks. I already feel more relaxed about speaking.",
            "You should. You're doing better every time we practice.",
        ),
    ]
    return base_pairs + TRANSITIONS + PRACTICE_EXCHANGES + RECAP_EXCHANGES


def _scene_intro(topic: str) -> list[DialogueLine]:
    topic_lower = topic.lower()
    if "park" in topic_lower:
        scene_text = "Today we're taking a relaxing walk in the park and listening to a natural English conversation you can use in real life."
    elif "coffee" in topic_lower or "cafe" in topic_lower:
        scene_text = "Today we're in a cozy cafe, listening to a natural English conversation you can use in real life."
    else:
        scene_text = f"Today we're practicing a real-life conversation about {topic_lower}, using natural English you can actually say out loud."

    return [
        DialogueLine(
            "female",
            f"Welcome to {CHANNEL_NAME}. {scene_text}",
            "warm",
        ),
        DialogueLine(
            "male",
            "Listen for simple everyday words, natural rhythm, and useful replies you can start using right away.",
            "friendly",
        ),
    ]


def _topic_specific_pairs(topic: str) -> list[tuple[str, str]]:
    topic_lower = topic.lower()
    if "trip" in topic_lower or "travel" in topic_lower or "spring" in topic_lower:
        return [
            ("I've been thinking about taking a short spring trip next month.", "That sounds fun. Have you already picked a place, or are you still deciding?"),
            ("I'm still deciding, so I started looking at ideas on my phone this morning.", "Did you use one of those AI trip planning tools? People talk about them a lot now."),
            ("Yeah, I tried one. It gave me a simple plan with places to stay, food spots, and things to do.", "That's useful, especially when you just want a starting point instead of a perfect plan."),
            ("Exactly. I don't want to spend hours jumping between tabs.", "Same here. If a tool can save time, I at least want to try it."),
            ("It also helped me compare travel times and rough prices.", "That part matters. I always check the budget before I get too excited."),
            ("I want the trip to feel special, but I also don't want it to be too expensive.", "Right. A good trip doesn't have to be fancy if the plan is clear and realistic."),
            ("I think I need a simple itinerary, a reasonable budget, and one or two places I really want to see.", "That's a smart way to do it. Too many plans can make a short trip feel stressful."),
            ("Maybe later I'll show you the list it made for me and you can tell me what sounds good.", "I'd like that. Sometimes a second opinion makes the plan much better."),
        ]
    if "park" in topic_lower:
        return [
            ("It's nice to get outside for a while. The weather feels perfect today.", "Yeah, it does. A walk like this helps me clear my head."),
            ("I come here when I want a quiet break after a busy day.", "Same here. It feels easier to slow down when everything is so green."),
            ("I like how calm it is, even though there are still people around.", "That's true. It feels lively, but not stressful."),
            ("Do you usually walk here on weekends or after work?", "Mostly after work. It helps me reset before I go home."),
            ("That makes sense. Even a short walk can change my mood.", "Mine too. Fresh air really helps when I've been indoors all day."),
            ("The lake looks really pretty in this light.", "Yeah, the reflection on the water makes the whole place feel softer."),
            ("I always forget how much I enjoy simple things like this.", "Same. We get busy, and then we forget small things can still feel special."),
            ("Next time maybe we should bring coffee and walk a little longer.", "I'd like that. A slow walk and an easy conversation sounds perfect."),
        ]
    return []


def _short_focus(topic: str) -> list[tuple[str, str, str]]:
    topic_lower = topic.lower()
    if "trip" in topic_lower or "travel" in topic_lower or "spring" in topic_lower:
        return [
            ("itinerary", "a plan for the places you will visit and the things you will do on a trip", "We made a simple itinerary for our spring trip."),
            ("budget", "the amount of money you plan to spend", "Let's set a budget before we book anything."),
            ("destination", "the place you are traveling to", "Japan is our dream destination this year."),
        ]
    if "park" in topic_lower:
        return [
            ("relaxing", "helping you feel calm and less stressed", "A relaxing walk helps me clear my mind."),
            ("weather", "the condition of the air outside, like sun, rain, or wind", "The weather is perfect for a walk today."),
            ("path", "a small road or track for walking", "Let's follow the path by the lake."),
        ]
    return [
        ("natural", "sounding normal and easy, like real everyday speech", "Try to keep your answer natural and clear."),
        ("useful", "helpful for a real situation", "That phrase is useful when you meet someone new."),
        ("reply", "an answer to what someone says", "She gave a quick reply and kept the conversation going."),
    ]


def _video_titles(topic: str) -> tuple[str, str]:
    topic_lower = topic.lower()
    if "trip" in topic_lower or "travel" in topic_lower or "spring" in topic_lower:
        return (
            f"Can AI Help Plan Your Spring Trip? | {CHANNEL_NAME}",
            f"3 Travel Words You Need Today | {CHANNEL_NAME} Shorts",
        )
    if "park" in topic_lower:
        return (
            f"A Relaxing Walk in the Park | {CHANNEL_NAME}",
            f"3 Easy Park English Words | {CHANNEL_NAME} Shorts",
        )
    return (
        f"{CHANNEL_NAME} | {topic.title()}",
        f"{CHANNEL_NAME} Shorts | {topic.title()} Vocabulary",
    )


def build_short_script(topic: str) -> EpisodeScript:
    try:
        local_time = datetime.now(ZoneInfo("Asia/Taipei"))
    except ZoneInfoNotFoundError:
        local_time = datetime.now(UTC)
    episode_id = f"{local_time.strftime('%Y%m%d-%H%M%S')}-short"
    words = _short_focus(topic)
    dialogue_lines = [DialogueLine("female", f"Welcome to {CHANNEL_NAME} Shorts.", "bright")]
    for word, definition, example in words:
        dialogue_lines.append(DialogueLine("male", word, "clear"))
        dialogue_lines.append(DialogueLine("female", definition, "clear"))
        dialogue_lines.append(DialogueLine("male", example, "friendly"))
    dialogue_lines.append(DialogueLine("female", "Watch the full video for more natural English practice.", "warm"))
    _, short_title = _video_titles(topic)
    return EpisodeScript(
        episode_id=episode_id,
        topic=topic,
        learning_focus="shorts recap vocabulary",
        speakers=[replace(FEMALE_SPEAKER), replace(MALE_SPEAKER)],
        dialogue_lines=dialogue_lines,
        youtube_title=short_title,
        youtube_description=f"A quick Shorts recap from today's {CHANNEL_NAME} episode about {topic}.",
        youtube_tags=["english shorts", "daily english", "english vocabulary", topic],
    )


def _estimate_duration_seconds(lines: list[DialogueLine], gap_seconds: float = 0.18) -> float:
    words = sum(len(line.text.split()) for line in lines)
    speech_seconds = (words / 165.0) * 60.0
    pauses = max(0, len(lines) - 1) * gap_seconds
    return speech_seconds + pauses


def build_script(topic: str, focus: str, duration_minutes: float) -> EpisodeScript:
    try:
        local_time = datetime.now(ZoneInfo("Asia/Taipei"))
    except ZoneInfoNotFoundError:
        local_time = datetime.now(UTC)
    episode_id = local_time.strftime("%Y%m%d-%H%M%S")
    pairs = _build_learning_arc(topic, focus)

    dialogue_lines: list[DialogueLine] = []
    dialogue_lines.extend(_scene_intro(topic))
    opener = OPENERS[hash(topic) % len(OPENERS)]
    dialogue_lines.append(DialogueLine("female", opener[0], "cheerful"))
    dialogue_lines.append(DialogueLine("male", opener[1], "friendly"))

    topic_pairs = _topic_specific_pairs(topic)
    for index, (female_text, male_text) in enumerate(topic_pairs):
        female_emotion = MOODS[index % len(MOODS)]
        male_emotion = MOODS[(index + 2) % len(MOODS)]
        dialogue_lines.append(DialogueLine("female", female_text, female_emotion))
        dialogue_lines.append(DialogueLine("male", male_text, male_emotion))

    target_seconds = max(60.0, duration_minutes * 60.0)
    index = 0
    while _estimate_duration_seconds(dialogue_lines) < target_seconds * 0.96:
        female_text, male_text = pairs[index % len(pairs)]
        if index >= len(pairs):
            variant = math.floor(index / len(pairs)) + 1
            female_text = f"{female_text} This is practice round {variant}, so I can remember it more naturally."
            male_text = f"{male_text} Repeating it with a small change makes the phrase easier to use in real life."
        female_emotion = MOODS[index % len(MOODS)]
        male_emotion = MOODS[(index + 2) % len(MOODS)]
        dialogue_lines.append(DialogueLine("female", female_text, female_emotion))
        dialogue_lines.append(DialogueLine("male", male_text, male_emotion))
        index += 1

    closer = [
        DialogueLine("female", "This was really helpful. I think I can use these lines today.", "encouraging"),
        DialogueLine("male", "You definitely can. Keep it simple, stay relaxed, and trust your voice.", "warm"),
        DialogueLine("female", "Deal. Next time, let's practice another everyday situation.", "cheerful"),
        DialogueLine("male", f"Sounds good. {topic.capitalize()} was a great place to start.", "friendly"),
    ]
    dialogue_lines.extend(closer)

    title, _ = _video_titles(topic)
    description = (
        f"Practice a natural daily English conversation about {topic}. "
        f"This episode from {CHANNEL_NAME} focuses on {focus} with Winnie and Aster, plus English subtitles."
    )
    tags = [
        "english conversation",
        "learn english",
        "daily english",
        "english listening practice",
        topic,
    ]

    return EpisodeScript(
        episode_id=episode_id,
        topic=topic,
        learning_focus=focus,
        speakers=[replace(FEMALE_SPEAKER), replace(MALE_SPEAKER)],
        dialogue_lines=dialogue_lines,
        youtube_title=title,
        youtube_description=description,
        youtube_tags=tags,
    )
