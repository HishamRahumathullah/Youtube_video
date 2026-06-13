def safety_check(script_text):
    """Returns (is_safe: bool, reason: str)"""
    flagged_words = ["kill", "die", "death", "violence", "explicit", "nsfw"]
    lower = script_text.lower()

    for word in flagged_words:
        if word in lower:
            return False, f"Flagged word detected: {word}"

    # Optional: run through Ollama for semantic policy check
    return True, "Passed"
