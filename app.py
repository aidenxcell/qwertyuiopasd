"""
CORS proxy for Rule34.xxx and e621.net — Render-ready Flask app.
Deploy on Render as a Web Service (free tier).
"""
from flask import Flask, request, Response
import requests

app = Flask(__name__)

ALLOWED_HOSTS = ["rule34.xxx", "e621.net"]

@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    return resp

@app.route("/", methods=["GET", "OPTIONS"])
def proxy():
    if request.method == "OPTIONS":
        return Response(status=200)

    target = request.args.get("url")
    if not target:
        return Response("Missing ?url= parameter", status=400)

    from urllib.parse import urlparse
    host = urlparse(target).netloc
    if not any(h in host for h in ALLOWED_HOSTS):
        return Response("Host not allowed", status=403)

    try:
        r = requests.get(
            target,
            headers={
                "User-Agent": "ArtAggregator/1.0 (contact: render-deploy)",
                "Accept": "application/json",
            },
            timeout=20,
        )
        return Response(r.content, status=r.status_code, content_type="application/json; charset=utf-8")
    except requests.RequestException as e:
        return Response(f"Upstream error: {e}", status=502)

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8081))
    app.run(host="0.0.0.0", port=port)
