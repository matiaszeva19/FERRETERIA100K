#!/usr/bin/env python3
"""
Herramienta real del Agente 1 (Cazador de Virales +500K).
Busca videos probados >= 500K vistas en TikTok e Instagram vía Apify,
descarta automáticamente ASMR y ruido, y ordena por Guardados + Compartidos.
Incluye reintentos automáticos (máx. 2) y reporte claro de errores.

Uso:
  python3 scripts/cazar_virales.py \
    --hashtags "ferreteria,herramientas,bricolaje,carnicero" \
    --instagram "benfromthehardwarestore,marito.laurens" \
    --min-views 500000 \
    --out /tmp/virales_semana.json
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

BANNED_WORDS = [
    "asmr", "grow taller", "height", "tallguy", "taller then",
    "no typos", "snowleopard", "stretching", "estatura"
]


def load_token():
    token = os.environ.get("APIFY_TOKEN")
    if token:
        return token.strip()
    if os.path.exists(".env"):
        for line in open(".env", encoding="utf-8"):
            if line.strip().startswith("APIFY_TOKEN="):
                return line.strip().split("=", 1)[1].strip()
    raise RuntimeError("Falta APIFY_TOKEN en .env o variable de entorno.")


def api_request(url, payload=None, retries=2):
    last_err = None
    for attempt in range(retries + 1):
        try:
            data = json.dumps(payload).encode("utf-8") if payload is not None else None
            headers = {"Content-Type": "application/json"} if data else {}
            req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(3)
    raise RuntimeError(f"Error tras {retries + 1} intentos en {url}: {last_err}")


def start_actor(token, actor_id, payload):
    url = f"https://api.apify.com/v2/acts/{actor_id}/runs?token={token}"
    data = api_request(url, payload)["data"]
    return data["id"], data["defaultDatasetId"]


def wait_runs(token, runs, timeout_s=180):
    deadline = time.time() + timeout_s
    statuses = {}
    while time.time() < deadline:
        pending = False
        for name, (run_id, _) in runs.items():
            st = api_request(f"https://api.apify.com/v2/actor-runs/{run_id}?token={token}")["data"]["status"]
            statuses[name] = st
            if st not in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
                pending = True
        if not pending:
            return statuses
        time.sleep(5)
    raise TimeoutError(f"Apify superó el límite de {timeout_s}s. Último estado: {statuses}")


def is_clean(text):
    low = (text or "").lower()
    return not any(bad in low for bad in BANNED_WORDS)


def main():
    parser = argparse.ArgumentParser(description="Cazador de Virales +500K (Cero ASMR)")
    parser.add_argument("--hashtags", default="ferreteria,herramientas,bricolaje,carnicero")
    parser.add_argument("--instagram", default="benfromthehardwarestore,marito.laurens")
    parser.add_argument("--min-views", type=int, default=500000)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--out", default="/tmp/virales_semana.json")
    args = parser.parse_args()

    token = load_token()
    hashtags = [h.strip().lstrip("#") for h in args.hashtags.split(",") if h.strip()]
    ig_users = [u.strip().lstrip("@") for u in args.instagram.split(",") if u.strip()]

    runs = {}
    if hashtags:
        runs["tiktok"] = start_actor(token, "clockworks~tiktok-scraper", {
            "hashtags": hashtags,
            "resultsPerPage": args.limit,
            "shouldDownloadVideos": False,
            "shouldDownloadCovers": False,
        })
    if ig_users:
        runs["instagram"] = start_actor(token, "apify~instagram-reel-scraper", {
            "username": ig_users,
            "resultsLimit": min(args.limit, 15),
        })

    statuses = wait_runs(token, runs)
    result = {"statuses": statuses, "tiktok": [], "instagram": []}

    if "tiktok" in runs and statuses.get("tiktok") == "SUCCEEDED":
        items = api_request(f"https://api.apify.com/v2/datasets/{runs['tiktok'][1]}/items?token={token}")
        for x in items:
            plays = x.get("playCount") or 0
            text = (x.get("text") or "").replace("\n", " ")
            if plays >= args.min_views and is_clean(text):
                saves = x.get("collectCount") or 0
                shares = x.get("shareCount") or 0
                result["tiktok"].append({
                    "user": (x.get("authorMeta") or {}).get("name"),
                    "plays": plays,
                    "saves": saves,
                    "shares": shares,
                    "save_rate_pct": round((saves / plays) * 100, 2),
                    "share_rate_pct": round((shares / plays) * 100, 2),
                    "comments": x.get("commentCount") or 0,
                    "url": x.get("webVideoUrl"),
                    "text": text[:180],
                })
        result["tiktok"].sort(key=lambda r: (r["saves"] + r["shares"]), reverse=True)

    if "instagram" in runs and statuses.get("instagram") == "SUCCEEDED":
        items = api_request(f"https://api.apify.com/v2/datasets/{runs['instagram'][1]}/items?token={token}")
        for x in items:
            plays = x.get("videoPlayCount") or x.get("videoViewCount") or 0
            text = (x.get("caption") or "").replace("\n", " ")
            if plays >= args.min_views and is_clean(text):
                result["instagram"].append({
                    "user": x.get("ownerUsername"),
                    "plays": plays,
                    "likes": x.get("likesCount") or 0,
                    "comments": x.get("commentsCount") or 0,
                    "url": x.get("url"),
                    "text": text[:180],
                })
        result["instagram"].sort(key=lambda r: r["plays"], reverse=True)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"OK | TikTok +{args.min_views}: {len(result['tiktok'])} | IG +{args.min_views}: {len(result['instagram'])} -> {args.out}")
    if statuses.get("tiktok") not in (None, "SUCCEEDED") or statuses.get("instagram") not in (None, "SUCCEEDED"):
        sys.exit(2)


if __name__ == "__main__":
    main()
