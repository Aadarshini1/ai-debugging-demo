import re
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models.chat import Chat
from ml_model.detect import predict_language_and_error
from llm.llm_chain import run_prompt_chain
from models.feedback import Feedback

bp = Blueprint("debug", __name__)


@bp.route("/feedback", methods=["POST"])
@login_required
def feedback():
    data = request.get_json(silent=True) or {}
    chat_id, rating = data.get("chat_id"), data.get("rating")
    if not chat_id or not rating:
        return jsonify({"error": "chat_id and rating required"}), 400
    item = Feedback(user_id=current_user.id, chat_id=chat_id, rating=rating, comment=data.get("comment", ""))
    db.session.add(item)
    db.session.commit()
    return jsonify({"success": True})


@bp.route("/debug", methods=["POST"])
@login_required
def debug():
    data = request.get_json(silent=True) or {}
    code = (data.get("code") or "").strip()
    if not code:
        return jsonify({"error": "No code provided"}), 400
    prediction = predict_language_and_error(code)
    chained = run_prompt_chain(code, prediction, user_id=current_user.id)
    if not chained:
        return jsonify({"error": "LLM chaining failed"}), 502
    diagnosis_items = chained.get("diagnosis_json", [])
    error_lines = [
        {"line": item.get("line"), "type": item.get("type", "Unknown"), "message": item.get("message", "")}
        for item in diagnosis_items if isinstance(item, dict)
    ]
    fix_text = chained.get("fix", "")
    match = re.search(r"```(?:[\w+-]+)?\s*\n([\s\S]*?)```", fix_text)
    fixed_code = match.group(1).strip() if match else (code if not error_lines else "")
    explanation = (chained.get("explanation") or "").strip()
    combined = "Diagnosis:\n" + str(chained.get("diagnosis", "")) + "\nFix:\n" + fix_text + "\nExplanation:\n" + explanation
    chat = Chat(user_id=current_user.id, message=code, response=combined)
    db.session.add(chat)
    db.session.commit()
    return jsonify({"language": prediction.get("language", "Unknown"), "error_type": "LLM analysis", "explanation": explanation, "fixed_code": fixed_code, "error_lines": error_lines})
