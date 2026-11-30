"""
Lightweight HTTP API Server for RoleMatch (Resume Screening & Job Recommendation).
Serves the trained JobRecommender (from models/job_recommender_model.pkl),
ResumeParser, and JobMarketAnalytics over JSON endpoints, and optionally serves
the built React frontend from frontend/dist.
"""

import base64
import io
import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

# Ensure project root is on sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.analytics import JobMarketAnalytics
from src.data_processing import CANONICAL_SKILLS
from src.parser import ResumeParser
from src.recommender import DEFAULT_METADATA_PATH, JobRecommender

FRONTEND_DIST = os.path.join(ROOT_DIR, "frontend", "dist")

recommender = JobRecommender()
parser = ResumeParser()
analytics = JobMarketAnalytics()


class _UploadedFileAdapter(io.BytesIO):
    """Adapts raw bytes to the file-like interface expected by ResumeParser."""

    def __init__(self, data: bytes, name: str):
        super().__init__(data)
        self.name = name


def _load_sample_candidates():
    path = os.path.join(ROOT_DIR, "data", "raw", "candidate_profiles.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _load_model_metadata():
    path = os.path.join(ROOT_DIR, DEFAULT_METADATA_PATH)
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class RoleMatchHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Quiet clean logging
        pass

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/api/health":
                self._send_json({
                    "status": "ok",
                    "model": _load_model_metadata(),
                })
                return

            if path == "/api/bootstrap":
                df = recommender.df
                self._send_json({
                    "summary": analytics.get_summary_metrics(),
                    "model_metadata": _load_model_metadata(),
                    "canonical_skills": CANONICAL_SKILLS,
                    "sample_candidates": _load_sample_candidates(),
                    "filters": {
                        "job_types": ["All"] + sorted(df["job_type"].dropna().unique().tolist()),
                        "categories": ["All"] + sorted(df["category"].dropna().unique().tolist()),
                        "locations": ["All"] + sorted(df["location"].dropna().unique().tolist()),
                        "experience_levels": sorted(df["experience_level"].dropna().unique().tolist()),
                    },
                })
                return

            if path == "/api/analytics":
                category = qs.get("category", ["All"])[0]
                self._send_json({
                    "summary": analytics.get_summary_metrics(),
                    "top_skills": analytics.get_top_skills(category=category, top_n=10).to_dict(orient="records"),
                    "salary_by_category": analytics.get_salary_by_category().to_dict(orient="records"),
                    "job_type_distribution": analytics.get_job_type_distribution().to_dict(orient="records"),
                    "salary_by_experience": analytics.get_salary_by_experience().to_dict(orient="records"),
                })
                return

            if path == "/api/jobs":
                cols = [
                    "job_id", "job_title", "company", "category", "location",
                    "job_type", "experience_level", "min_experience_years",
                    "salary_min", "salary_max", "required_skills_clean", "job_description"
                ]
                jobs = recommender.df[cols].to_dict(orient="records")
                self._send_json({"jobs": jobs})
                return

            # Serve built React frontend if available
            self._serve_static(path)

        except Exception as e:
            self._send_json({"error": str(e)}, status=500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()

            if path == "/api/parse-resume":
                filename = body.get("filename", "")
                content_b64 = body.get("content_base64", "")
                text = body.get("text", "")

                if content_b64 and filename:
                    raw_bytes = base64.b64decode(content_b64)
                    file_obj = _UploadedFileAdapter(raw_bytes, filename)
                    text = parser.extract_text_from_file(file_obj, filename)

                parsed_profile = parser.parse_profile(resume_text=text)
                self._send_json({
                    "skills": parsed_profile["skills"],
                    "experience_years": parsed_profile["experience_years"],
                    "raw_text": text,
                })
                return

            if path == "/api/recommend":
                weights = body.get("weights") or {}
                w_skill = float(weights.get("skill", 0.45))
                w_nlp = float(weights.get("nlp", 0.40))
                w_exp = float(weights.get("experience", 0.15))
                total = w_skill + w_nlp + w_exp
                if total > 0:
                    recommender.skill_weight = w_skill / total
                    recommender.nlp_weight = w_nlp / total
                    recommender.exp_weight = w_exp / total

                min_sal = body.get("min_salary")
                recs = recommender.recommend(
                    skills=body.get("skills", []),
                    experience_years=int(body.get("experience_years", 0)),
                    target_role=body.get("target_role", ""),
                    resume_text=body.get("resume_text", ""),
                    filter_job_type=body.get("filter_job_type", "All"),
                    filter_location=body.get("filter_location", "All"),
                    filter_category=body.get("filter_category", "All"),
                    min_salary=int(min_sal) if min_sal else None,
                    top_k=int(body.get("top_k", 8)),
                )
                self._send_json({"recommendations": recs})
                return

            if path == "/api/skill-gap":
                skills = body.get("skills", [])
                target_role = body.get("target_role", "Machine Learning Engineer")
                gap = recommender.analyze_skill_gap(skills, target_role)
                radar = analytics.get_competency_radar(skills).to_dict(orient="records")
                missing_names = [s["skill"] for s in gap["top_missing_skills"]]
                learning_path = analytics.get_curated_learning_path(missing_names) if missing_names else []
                self._send_json({
                    "gap": gap,
                    "radar": radar,
                    "learning_path": learning_path,
                })
                return

            self._send_json({"error": "Not found"}, status=404)

        except Exception as e:
            self._send_json({"error": str(e)}, status=500)

    def _serve_static(self, req_path: str):
        if not os.path.isdir(FRONTEND_DIST):
            self._send_json({"message": "RoleMatch API running. Build frontend/ to serve UI."}, status=200)
            return

        rel_path = req_path.lstrip("/") or "index.html"
        file_path = os.path.normpath(os.path.join(FRONTEND_DIST, rel_path))
        if not file_path.startswith(FRONTEND_DIST) or not os.path.isfile(file_path):
            file_path = os.path.join(FRONTEND_DIST, "index.html")

        mime_type, _ = mimetypes.guess_type(file_path)
        with open(file_path, "rb") as f:
            data = f.read()

        self.send_response(200)
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run_server(port: int = 8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), RoleMatchHandler)
    print(f"RoleMatch API & App Server running at http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
