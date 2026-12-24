# NetSageAI - Solution File

## Project
NetSageAI is an AI-assisted Cisco-style network troubleshooting helper with:
- case dataset
- deterministic rule checker
- structured diagnosis prompt
- AI explanation layer
- Flask REST API
- dashboard
- human review workflow
- Responsible AI audit log

## Folder structure

NetSageAI/
├── app/
│   └── app.py
├── ai/
│   ├── ai_engine.py
│   └── diagnose_prompt.md
├── checker/
│   └── rule_checker.py
├── dashboard/
│   └── dashboard.html
├── data/
│   └── cases.csv
├── logs/
│   └── responsible_ai.csv
├── requirements.txt
└── README.md

## Run

1. Open a terminal in the NetSageAI folder.
2. Install dependencies:
   pip install -r requirements.txt
3. Start the server:
   python app/app.py
4. Open:
   http://127.0.0.1:5000/dashboard

## Important submission note

The included cases.csv contains 30 illustrative Cisco-style lab cases so the ZIP has the required file structure. Replace those rows with the team's final Packet Tracer/lab evidence if a separate final dataset is available.

The included Responsible AI log preserves the review records supplied during development. It includes accepted, edited and rejected decisions. The assignment asks for at least five corrected AI responses; do not invent additional corrections. Add genuine edited/corrected cases from your own review history until the final log contains five distinct corrections.

## Main endpoints

GET  /                  backend health
GET  /cases             list cases
GET  /check-case/<id>   diagnose a case
POST /review            save human review
GET  /responsible-ai    Responsible AI metrics and review history
GET  /dashboard         web dashboard
