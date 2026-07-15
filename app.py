# app.py
"""
Production-hardened web server for the JARVIS-style UI.
Each browser session gets its own isolated job queue, a 4th agent
(Dr. Coder) writes a demo script after the report, and code only
executes when the user explicitly clicks RUN in the UI - never
automatically.
"""

import io
import os
import sys
import json
import queue
import logging
import threading
import contextlib
import subprocess
import tempfile
import uuid
from datetime import datetime

from flask import Flask, Response, render_template, request

from agent_core import SearcherAgent, AnalyzerAgent, WriterAgent, CoderAgent

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(24).hex()

# ---------- Logging ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("amadou")

# ---------- Per-job state (each browser run gets its own queue) ----------
jobs = {}          # job_id -> {"queue": Queue, "running": bool}
jobs_lock = threading.Lock()


class QueueWriter(io.TextIOBase):
    """Redirects print() output into a specific job's queue, line by line."""
    def __init__(self, q):
        self.q = q
        self.buffer = ""

    def write(self, s):
        self.buffer += s
        while "\n" in self.buffer:
            line, self.buffer = self.buffer.split("\n", 1)
            if line.strip():
                self.q.put({"type": "log", "text": line})
        return len(s)

    def flush(self):
        pass


def run_pipeline(job_id: str, topic: str):
    q = jobs[job_id]["queue"]

    def emit(event_type, **payload):
        q.put({"type": event_type, **payload})

    writer_stdout = QueueWriter(q)

    try:
        logger.info(f"[{job_id}] starting research on: {topic}")
        emit("phase", phase="idle", agent=None)
        emit("log", text=f"=== INITIALIZING RESEARCH PROTOCOL: {topic.upper()} ===")

        with contextlib.redirect_stdout(writer_stdout):
            emit("phase", phase="searching", agent="searcher")
            searcher = SearcherAgent()
            research_data = searcher.research(topic)

            emit("phase", phase="analyzing", agent="analyzer")
            analyzer = AnalyzerAgent()
            analysis_data = analyzer.analyze(research_data)

            emit("phase", phase="writing", agent="writer")
            writer = WriterAgent()
            report = writer.write_report(topic, research_data, analysis_data)

            emit("phase", phase="coding", agent="coder")
            coder = CoderAgent()
            code_result = coder.write_code(topic, research_data, analysis_data)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"research_{topic.replace(' ', '_')}_{timestamp}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)

        emit("phase", phase="complete", agent=None)
        emit("report", text=report, filename=filename)
        emit("code", text=code_result["code"])
        emit("log", text=f"=== REPORT SAVED: {filename} ===")
        logger.info(f"[{job_id}] completed, saved to {filename}")

    except Exception as e:
        logger.exception(f"[{job_id}] pipeline failed")
        emit("error", text=str(e))
    finally:
        with jobs_lock:
            if job_id in jobs:
                jobs[job_id]["running"] = False
        emit("done")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run():
    topic = (request.json or {}).get("topic", "").strip() or "artificial intelligence"

    job_id = str(uuid.uuid4())
    with jobs_lock:
        jobs[job_id] = {"queue": queue.Queue(), "running": True}

    threading.Thread(target=run_pipeline, args=(job_id, topic), daemon=True).start()
    return {"ok": True, "job_id": job_id}


@app.route("/stream/<job_id>")
def stream(job_id):
    if job_id not in jobs:
        return {"error": "Unknown or expired job"}, 404

    def gen():
        q = jobs[job_id]["queue"]
        while True:
            event = q.get()
            yield f"data: {json.dumps(event)}\n\n"
            if event.get("type") == "done":
                break
        with jobs_lock:
            jobs.pop(job_id, None)

    return Response(gen(), mimetype="text/event-stream")


@app.route("/execute", methods=["POST"])
def execute():
    """
    Runs Coder-agent-generated code ONLY when explicitly called by the
    user clicking RUN in the UI. This is not a full sandbox - it runs
    real Python via subprocess with a timeout in a throwaway temp
    directory. There is no network/filesystem jail beyond that, which
    is exactly why this endpoint is never called automatically.
    """
    data = request.json or {}
    code = (data.get("code") or "").strip()
    if not code:
        return {"ok": False, "error": "No code provided"}, 400

    logger.info("Executing user-confirmed Coder agent script")

    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = os.path.join(tmpdir, "generated_script.py")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code)
        try:
            result = subprocess.run(
                [sys.executable, script_path],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=15,
            )
            return {
                "ok": True,
                "stdout": result.stdout[-4000:],
                "stderr": result.stderr[-4000:],
                "returncode": result.returncode,
            }
        except subprocess.TimeoutExpired:
            return {
                "ok": True,
                "stdout": "",
                "stderr": "Execution timed out after 15 seconds.",
                "returncode": -1,
            }
        except Exception as e:
            logger.exception("Code execution failed")
            return {"ok": False, "error": str(e)}


@app.route("/health")
def health():
    return {"status": "ok", "active_jobs": len(jobs)}


if __name__ == "__main__":
    logger.info("Starting in DEV mode on http://127.0.0.1:5000")
    app.run(debug=False, threaded=True, port=5000)