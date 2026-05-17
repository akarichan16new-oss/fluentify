from flask import current_app


def validate_text_input(data):
    if not data:
        return "Missing request body."

    text = data.get("text", "")

    if not isinstance(text, str):
        return "Text must be a valid string."

    if not text.strip():
        return "Please enter some text before submitting."

    max_length = current_app.config.get("MAX_TEXT_LENGTH", 10000)

    if len(text) > max_length:
        return f"Text is too long. Please keep it under {max_length} characters."

    return None