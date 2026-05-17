from flask import Blueprint, request, jsonify

try:
    from utils.validators import validate_text_input
except Exception:
    def validate_text_input(data):
        if not isinstance(data, dict):
            return "Invalid request. Please send JSON data."

        text = str(data.get("text", "")).strip()

        if not text:
            return "Please enter some text first."

        if len(text) > 12000:
            return "Text is too long. Please keep it under 12000 characters."

        return None


from services.humanizer_service import humanize_text


humanizer_bp = Blueprint("humanizer", __name__)


@humanizer_bp.route("/api/humanize", methods=["POST"])
def humanize():
    """
    POST /api/humanize

    Request JSON:
    {
        "text": "Text to rewrite",
        "tone": "natural",
        "level": "human",
        "purpose": "general writing",
        "audience": "general readers"
    }
    """

    try:
        data = request.get_json(silent=True)

        error = validate_text_input(data)

        if error:
            return jsonify({
                "success": False,
                "error": error,
            }), 400

        text = data.get("text", "").strip()
        tone = data.get("tone", "natural")
        level = data.get("level", "standard")
        purpose = data.get("purpose", "general writing")
        audience = data.get("audience", "general readers")

        result = humanize_text(
            text=text,
            tone=tone,
            level=level,
            purpose=purpose,
            audience=audience,
        )

        if result.get("status") == "error":
            return jsonify({
                "success": False,
                "error": result.get("error", "Invalid text input."),
            }), 400

        return jsonify({
            "success": True,

            # Keep both names so your frontend can use either one.
            "result": result,
            "data": result,

            # Useful direct fields for React UI.
            "humanizedText": result.get("humanizedText", ""),
            "summary": result.get("summary", ""),
            "stats": result.get("stats", {}),
            "changes": result.get("changes", []),
            "qualityChecks": result.get("qualityChecks", []),
            "humanWritingChecks": result.get("humanWritingChecks", []),
        }), 200

    except Exception as error:
        print("Humanizer route error:", error)

        return jsonify({
            "success": False,
            "error": "Something went wrong while rewriting the text.",
        }), 500