from flask import Blueprint, request, jsonify
from utils.validators import validate_text_input
from services.detector_service import detect_ai_text


detector_bp = Blueprint("detector", __name__)


@detector_bp.route("/api/detect", methods=["POST"])
def detect():
    """
    POST /api/detect

    Request JSON:
    {
        "text": "Text to analyse"
    }

    Response JSON:
    {
        "success": true,
        "result": {...}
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

        result = detect_ai_text(text)

        if result.get("status") == "error":
            return jsonify({
                "success": False,
                "error": result.get("error", "Invalid text input."),
            }), 400

        return jsonify({
            "success": True,
            "result": result,
        }), 200

    except Exception as error:
        print("Detector route error:", error)

        return jsonify({
            "success": False,
            "error": "Something went wrong while analysing the text.",
        }), 500