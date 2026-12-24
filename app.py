from flask import Flask, jsonify, send_from_directory, request
import sys
import os
import csv
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

checker_path = os.path.abspath(os.path.join(BASE_DIR, "..", "checker"))
ai_path = os.path.abspath(os.path.join(BASE_DIR, "..", "ai"))

if checker_path not in sys.path:
    sys.path.append(checker_path)
if ai_path not in sys.path:
    sys.path.append(ai_path)

from rule_checker import diagnose_case
from ai_engine import generate_explanation

app = Flask(__name__)

DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data"))
DASHBOARD_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "dashboard"))
LOG_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "logs"))

CASES_CSV = os.path.join(DATA_DIR, "cases.csv")
RESPONSIBLE_AI_CSV = os.path.join(LOG_DIR, "responsible_ai.csv")

HEADER = [
    "timestamp",
    "case_id",
    "ai_root_cause",
    "ai_confidence",
    "human_decision",
    "human_correction",
    "reviewer_notes",
]


def normalize_case_id(value):
    value = str(value or "").strip()
    return value.zfill(3) if value else ""


def load_case(case_id):
    case_id = normalize_case_id(case_id)
    if not os.path.exists(CASES_CSV):
        return None

    with open(CASES_CSV, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for case in reader:
            if normalize_case_id(case.get("case_id")) == case_id:
                return case
    return None


def read_reviews():
    if not os.path.exists(RESPONSIBLE_AI_CSV):
        return []

    with open(RESPONSIBLE_AI_CSV, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return [dict(row) for row in reader]


def save_review(case_id, ai_root_cause, ai_confidence, human_decision,
                human_correction, reviewer_notes):
    os.makedirs(LOG_DIR, exist_ok=True)

    file_exists = os.path.exists(RESPONSIBLE_AI_CSV)
    file_has_content = file_exists and os.path.getsize(RESPONSIBLE_AI_CSV) > 0

    # Repair an old six-column log if it is encountered.
    if file_has_content:
        with open(RESPONSIBLE_AI_CSV, "r", encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))

        if rows and rows[0] == [
            "case_id", "ai_root_cause", "ai_confidence",
            "human_decision", "human_correction", "reviewer_notes"
        ]:
            converted = [HEADER]
            for row in rows[1:]:
                if len(row) >= 6:
                    converted.append([
                        "",
                        row[0], row[1], row[2], row[3], row[4], row[5]
                    ])
            with open(RESPONSIBLE_AI_CSV, "w", encoding="utf-8", newline="") as f:
                csv.writer(f).writerows(converted)
            file_has_content = True

    timestamp = datetime.now().isoformat(timespec="seconds")

    with open(RESPONSIBLE_AI_CSV, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if not file_has_content:
            writer.writerow(HEADER)

        writer.writerow([
            timestamp,
            normalize_case_id(case_id),
            ai_root_cause,
            ai_confidence,
            human_decision,
            human_correction,
            reviewer_notes,
        ])


@app.route("/")
def home():
    return jsonify({
        "service": "NetSage AI Backend",
        "status": "running",
        "dashboard": "/dashboard",
        "responsible_ai": "/responsible-ai",
    })


@app.route("/dashboard")
def dashboard():
    return send_from_directory(DASHBOARD_DIR, "dashboard.html")


@app.route("/cases")
def get_cases():
    if not os.path.exists(CASES_CSV):
        return jsonify({
            "status": "ERROR",
            "message": "cases.csv was not found."
        }), 500

    cases = []
    with open(CASES_CSV, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        seen = set()

        for case in reader:
            case_id = normalize_case_id(case.get("case_id"))
            if not case_id or case_id in seen:
                continue
            seen.add(case_id)
            cases.append({
                "case_id": case_id,
                "symptom": case.get("symptom", ""),
            })

    return jsonify(cases)


@app.route("/check-case/<case_id>")
def check_case(case_id):
    case_id = normalize_case_id(case_id)

    if not case_id:
        return jsonify({
            "status": "ERROR",
            "fault": "INVALID_CASE_ID",
            "message": "A case ID is required."
        }), 400

    case = load_case(case_id)

    if case is None:
        return jsonify({
            "status": "ERROR",
            "fault": "CASE_NOT_FOUND",
            "message": f"Case {case_id} was not found."
        }), 404

    try:
        result = diagnose_case(case)
    except Exception as error:
        return jsonify({
            "status": "ERROR",
            "fault": "DIAGNOSIS_ERROR",
            "message": str(error),
        }), 500

    result["case_id"] = case.get("case_id", case_id)
    result["symptom"] = case.get("symptom", "")
    result["topology"] = case.get("topology", "")
    result["show_output"] = case.get("show_output", "")

    if "expected_fault" not in result:
        result["expected_fault"] = case.get(
            "expected_fault",
            result.get("fault", "Network fault detected.")
        )

    try:
        result["ai_explanation"] = generate_explanation(result)
    except Exception as error:
        return jsonify({
            "status": "ERROR",
            "fault": "AI_EXPLANATION_ERROR",
            "message": str(error),
        }), 500

    return jsonify(result)


@app.route("/review", methods=["POST"])
def review_case():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "ERROR",
            "message": "Invalid or missing JSON data."
        }), 400

    case_id = normalize_case_id(data.get("case_id"))

    if not case_id:
        return jsonify({
            "status": "ERROR",
            "message": "case_id is required."
        }), 400

    if load_case(case_id) is None:
        return jsonify({
            "status": "ERROR",
            "message": f"Case {case_id} was not found."
        }), 404

    decision = str(data.get("human_decision", "")).strip()
    if decision not in {"Accepted", "Edited", "Rejected"}:
        return jsonify({
            "status": "ERROR",
            "message": "human_decision must be Accepted, Edited, or Rejected."
        }), 400

    ai_root_cause = str(data.get("ai_root_cause", "")).strip()
    ai_confidence = str(data.get("ai_confidence", "")).strip()
    human_correction = str(data.get("human_correction", "")).strip()
    reviewer_notes = str(data.get("reviewer_notes", "")).strip()

    if decision == "Edited" and not human_correction:
        return jsonify({
            "status": "ERROR",
            "message": "A correction is required when the decision is Edited."
        }), 400

    try:
        save_review(
            case_id,
            ai_root_cause,
            ai_confidence,
            decision,
            human_correction,
            reviewer_notes,
        )
    except Exception as error:
        return jsonify({
            "status": "ERROR",
            "message": f"Could not save review: {error}"
        }), 500

    return jsonify({
        "status": "saved",
        "message": "Human review saved successfully.",
        "case_id": case_id,
        "human_decision": decision,
    })


@app.route("/responsible-ai")
def responsible_ai():
    records = read_reviews()

    total = len(records)
    accepted = sum(r.get("human_decision") == "Accepted" for r in records)
    edited = sum(r.get("human_decision") == "Edited" for r in records)
    rejected = sum(r.get("human_decision") == "Rejected" for r in records)

    # Agreement is treated as Accepted / all reviewed cases.
    agreement_rate = round((accepted / total) * 100, 2) if total else 0.0

    return jsonify({
        "total_reviews": total,
        "accepted": accepted,
        "edited": edited,
        "rejected": rejected,
        "corrected": edited + rejected,
        "agreement_rate": agreement_rate,
        "records": records,
    })


if __name__ == "__main__":
    app.run(debug=True)
