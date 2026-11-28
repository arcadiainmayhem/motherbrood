from mood.moodConstants import GESTURES


QUIET_GAP = 1.5
MAX_CONVERSATION_WINDOW_INTERVAL = 6

#count , distinct , span , gap

GESTUREPARAMS = {
    "min_count",
    "max_count",
    "min_distinct",
    "max_distinct",
    "min_gap",
    "max_gap",
    "min_span",
    "max_span",
}

#EVENTS LATER : WORSHIP - GACHA

GESTURE_RULES = {
    # order matters: the first match wins, so the most specific rules go first
    GESTURES.PROVOKE:  {"min_count": 15, "max_gap": 0.2},                     # mashing
    GESTURES.SCOLD:    {"min_count": 6,  "max_distinct": 1, "max_gap": 0.3},  # hammering one button
    GESTURES.OFFERING: {"min_distinct": 4},                                   # touching many different buttons
    GESTURES.SPEAK:    {"min_count": 6,  "max_gap": 0.4, "min_distinct": 2},  # quick chatter across a few buttons
    GESTURES.PRAISE:   {"min_count": 4,  "min_gap": 0.3, "max_gap": 0.7},     # steady, rhythmic
    GESTURES.SOOTHE:   {"min_count": 3,  "min_gap": 0.8, "max_distinct": 2},  # slow, gentle taps
    GESTURES.WITHHOLD: {"max_count": 2,  "min_span": 2.0},                    # hesitant: two presses far apart
    GESTURES.POKE:     {"max_count": 3},                                      # a quick prod, the fallback
}