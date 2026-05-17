"""
Fluentify AI - Grammar Checker Routes
=====================================

Drop-in replacement for your existing routes/chat_routes.py file.

Endpoints:
- POST /api/grammar-check   Preferred grammar checker endpoint
- POST /api/chat            Legacy endpoint kept for old frontend code

Expected JSON:
{
    "text": "i has a apple",
    "tone": "natural",
    "level": "standard"
}
"""

import logging
from typing import Any, Dict, Tuple

from flask import Blueprint, jsonify, request

from services.chat_service import check_grammar, generate_chat_response
from utils.validators import validate_text_input


chat_bp = Blueprint("chat", __name__)
logger = logging.getLogger(__name__)


def _get_payload() -> Tuple[Dict[str, Any], str | None]:
    """Safely read and validate the incoming JSON payload."""
    data = request.get_json(silent=True)

    if data is None:
        return {}, "Request body must be valid JSON."

    if not isinstance(data, dict):
        return {}, "Request body must be a JSON object."

    validation_error = validate_text_input(data)
    if validation_error:
        return data, validation_error

    return data, None


def _success_response(result: Dict[str, Any], endpoint: str):
    """
    Return both a full result object and direct frontend fields.
    This keeps the React UI simple and keeps old code working.
    """
    return jsonify({
        "success": True,
        "endpoint": endpoint,
        "result": result,

        # Direct fields for frontend cards
        "originalText": result.get("originalText", ""),
        "correctedText": result.get("correctedText", ""),
        "bestVersion": result.get("bestVersion", ""),
        "overallFeedback": result.get("overallFeedback", ""),
        "summary": result.get("summary", ""),

        # Highlighting / recommendations
        "issues": result.get("issues", []),
        "recommendations": result.get("recommendations", []),
        "resultBlocks": result.get("resultBlocks", []),

        # Analytics cards
        "stats": result.get("stats", {}),
        "usedFallback": result.get("usedFallback", False),
        "safeUseNote": result.get("safeUseNote", ""),
    }), 200


def _error_response(message: str, status_code: int = 400):
    return jsonify({
        "success": False,
        "error": message,
    }), status_code


@chat_bp.route("/api/grammar-check", methods=["POST"])
def grammar_check():
    """
    Main grammar checker endpoint.

    Recommended frontend call:
    POST /api/grammar-check
    """
    try:
        data, error = _get_payload()
        if error:
            return _error_response(error, 400)

        result = check_grammar(
            text=data.get("text", ""),
            tone=data.get("tone", "natural"),
            level=data.get("level", "standard"),
        )

        if result.get("status") == "error":
            return _error_response(result.get("error", "Invalid text input."), 400)

        return _success_response(result, endpoint="grammar-check")

    except Exception:
        logger.exception("Grammar checker route failed")
        return _error_response(
            "Something went wrong while checking grammar. Please try again.",
            500,
        )


@chat_bp.route("/api/chat", methods=["POST"])
def chat():
    """
    Legacy endpoint.

    Kept so your old frontend code does not break.
    Internally, this now behaves as a grammar checker.
    """
    try:
        data, error = _get_payload()
        if error:
            return _error_response(error, 400)

        result = generate_chat_response(
            text=data.get("text", ""),
            action="grammar",
            tone=data.get("tone", "natural"),
            level=data.get("level", "standard"),
        )

        if result.get("status") == "error":
            return _error_response(result.get("error", "Invalid text input."), 400)

        return _success_response(result, endpoint="chat-legacy-grammar")

    except Exception:
        logger.exception("Legacy chat grammar route failed")
        return _error_response(
            "Something went wrong while checking grammar. Please try again.",
            500,
        )
