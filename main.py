from flask import Flask, request, jsonify
from job import run_job

app = Flask(__name__)

RAW_DIR_BASE = './data/raw'

@app.route('/', methods=['POST'])
def trigger_job():
    data = request.get_json()
    if not data or 'date' not in data or 'feature' not in data:
        return jsonify({"error": "Invalid request body"}), 400

    try:
        run_job(
            date=data['date'],
            feature=data['feature'],
            raw_dir=RAW_DIR_BASE
        )
        return jsonify({"status": "success"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(port=8081)