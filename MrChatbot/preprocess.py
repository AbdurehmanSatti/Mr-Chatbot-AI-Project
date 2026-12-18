"""
preprocess.py
-------------
Cleans user input:
- lowercases
- strips symbols
- removes stopwords
- spell-corrects against known vocabulary
"""

import re
import difflib
import nltk

nltk.download("stopwords", quiet=True)

try:
    from nltk.corpus import stopwords
    _STOP = set(stopwords.words("english"))
except Exception:
    _STOP = {"i", "me", "my", "we", "you", "is", "are", "was",
             "a", "an", "the", "and", "but", "or", "in", "on",
             "at", "to", "of", "for"}

_KEEP = {"when", "where", "how", "what", "who", "show", "my", "me", "i"}
STOP_WORDS = _STOP - _KEEP

from seed_data import DOMAIN_WORDS
VOCAB = list(DOMAIN_WORDS) + [
    "hello", "hi", "hey", "bye", "thanks", "thank", "good", "morning",
    "afternoon", "evening", "night", "help", "show", "tell", "find",
    "calculate", "monday", "tuesday", "wednesday", "thursday", "friday",
    "saturday", "sunday", "pending", "today", "tomorrow", "yesterday",
]


def _correct(word):
    if len(word) < 3 or word in VOCAB:
        return word
    match = difflib.get_close_matches(word, VOCAB, n=1, cutoff=0.78)
    return match[0] if match else word


def clean(text, do_spell=True):
    """Lowercase -> strip symbols -> spell-correct -> remove stopwords."""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    words = text.split()
    if do_spell:
        words = [_correct(w) for w in words]
    words = [w for w in words if w not in STOP_WORDS]
    return " ".join(words)
