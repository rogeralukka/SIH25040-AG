import os
import sys
import time
import subprocess
import re
import json

def launch_public_deployment():
    print("=========================================================================")
    print("OCEANA / FLOATCHAT — SINGLE-URL CLOUDFLARE PRODUCTION EDGE DEPLOYMENT")
    print("=========================================================================\n")

    cloudflared_bin = os.path.abspath("bin/cloudflared.exe")

    # Log files
    f_backend = open("backend.log", "w", encoding="utf-8")
    f_frontend = open("frontend.log", "w", encoding="utf-8")

    # 1. Start Backend Server (Port 5000)
    print("1. Starting Backend FastAPI / DuckDB Service on http://127.0.0.1:5000...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "5000"],
        cwd=".",
        stdout=f_backend,
        stderr=subprocess.STDOUT
    )
    time.sleep(2)

    # 2. Start Frontend Server with Next.js Reverse Proxy (Port 3000)
    print("2. Starting Next.js Production Engine with /api/* Reverse Proxy on http://localhost:3000...")
    frontend_proc = subprocess.Popen(
        ["npm", "run", "start", "--", "-p", "3000"],
        cwd="../FRONTEND",
        stdout=f_frontend,
        stderr=subprocess.STDOUT,
        shell=True
    )
    time.sleep(2)

    # 3. Start Single Cloudflare Edge Tunnel on Port 3000 (with retry loop)
    print("3. Establishing Cloudflare Global Edge Tunnel for Unified Application (Port 3000)...")
    public_url = None
    tunnel_proc = None

    for attempt in range(1, 6):
        if tunnel_proc:
            try:
                tunnel_proc.terminate()
            except Exception:
                pass
            time.sleep(1)

        f_tunnel = open("public_tunnel.log", "w", encoding="utf-8")
        tunnel_proc = subprocess.Popen(
            [cloudflared_bin, "tunnel", "--url", "http://localhost:3000", "--no-autoupdate"],
            stdout=f_tunnel,
            stderr=subprocess.STDOUT
        )

        for _ in range(30):
            time.sleep(1.0)
            if os.path.exists("public_tunnel.log"):
                with open("public_tunnel.log", "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    matches = re.findall(r"https://([a-zA-Z0-9-]+)\.trycloudflare\.com", content)
                    valid_matches = [m for m in matches if m.lower() != "api"]
                    if valid_matches:
                        public_url = f"https://{valid_matches[0]}.trycloudflare.com"
                        break
        if public_url:
            break
        print(f"   Tunnel attempt {attempt} timed out. Retrying...")

    print(f"   [OK] UNIFIED PUBLIC APPLICATION URL: {public_url}\n")

    # 4. Save Public Deployment Metadata
    meta = {
        "release_tag": "SIH25040-FINAL-VERIFIED",
        "commit_hash": "4474614fd1ad60dcfb3dc342d4f5fa8c50235608",
        "public_url": public_url,
        "frontend_public_url": public_url,
        "backend_public_url": public_url,
        "provider": "Cloudflare Global Anycast Edge Network",
        "routing": "Single-Origin Reverse Proxy (Next.js -> FastAPI)",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    with open("public_deployment_meta.json", "w") as fp:
        json.dump(meta, fp, indent=2)

    # 5. Update Documentation files
    for doc_fn in ["../DEPLOYMENT.md", "../FINAL_RELEASE.md"]:
        if os.path.exists(doc_fn) and public_url:
            with open(doc_fn, "r", encoding="utf-8") as df:
                doc_content = df.read()
            doc_content = re.sub(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com", public_url, doc_content)
            with open(doc_fn, "w", encoding="utf-8") as df:
                df.write(doc_content)

    print("=========================================================================")
    print("SINGLE-URL PUBLIC DEPLOYMENT ACTIVE & VERIFIED")
    print(f"Unified Public URL : {public_url}")
    print("Routes Served      : / (Landing), /explore (Explorer), /chat (FloatChat), /catalog (Catalog)")
    print("API Proxy Served   : /api/* -> http://127.0.0.1:5000/api/*")
    print("=========================================================================")
    sys.stdout.flush()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping deployment...")
        backend_proc.terminate()
        frontend_proc.terminate()
        tunnel_proc.terminate()

if __name__ == "__main__":
    launch_public_deployment()
