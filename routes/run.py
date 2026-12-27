from flask import Blueprint, jsonify
from flask_login import login_required

bp = Blueprint("run", __name__)

# Running visitors' code on a public server is unsafe, so it is switched off.
@bp.route("/run", methods=["POST"])
@login_required
def run_code():
    return jsonify({"output": "Run is turned off in the online demo."})
