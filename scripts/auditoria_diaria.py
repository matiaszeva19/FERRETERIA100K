#!/usr/bin/env python3
"""
Auditoría diaria automática — Agencia Local 100K (Campana)
Clientes aislados:
  - Indunor Ferretería (@indunorferreteria — IG)
  - Chiche Fiambrería (@chichefiambres — IG + TikTok)
  - Buddhi Burgers (@buddhiburgers.ok — IG)

Lee APIFY_TOKEN desde entorno (GitHub Actions Secret) o .env local.
Genera:
  - reportes_diarios/REPORTE_DIARIO_YYYY-MM-DD.md
  - reportes_diarios/ULTIMO_REPORTE.md
  - reportes_diarios/ULTIMO_REPORTE.json
"""
import datetime
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "reportes_diarios"


def load_token() -> str:
    tok = os.environ.get("APIFY_TOKEN")
    if tok:
        return tok.strip()
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("APIFY_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("Falta APIFY_TOKEN en entorno o .env")


def run_actor(token: str, actor: str, payload: dict, timeout: int = 120) -> list:
    url = f"https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?token={token}&timeout={timeout}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout + 20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def audit_ig(token: str, handle: str, limit: int = 12) -> dict:
    prof_list = run_actor(
        token,
        "apify~instagram-scraper",
        {"directUrls": [f"https://www.instagram.com/{handle}/"], "resultsType": "details", "resultsLimit": 1},
    )
    prof = prof_list[0] if prof_list else {}
    posts = run_actor(
        token,
        "apify~instagram-scraper",
        {"directUrls": [f"https://www.instagram.com/{handle}/"], "resultsType": "posts", "resultsLimit": limit},
    )
    posts_sorted = sorted(posts, key=lambda x: x.get("timestamp", ""), reverse=True)
    items = []
    for p in posts_sorted:
        views = int(p.get("videoPlayCount") or p.get("videoViewCount") or 0)
        likes = int(p.get("likesCount") or 0)
        comments = int(p.get("commentsCount") or 0)
        dur = round(float(p.get("videoDuration") or 0), 1)
        items.append(
            {
                "fecha": (p.get("timestamp") or "")[:16],
                "shortCode": p.get("shortCode", ""),
                "type": p.get("type", ""),
                "views": views,
                "likes": likes,
                "comments": comments,
                "dur": dur,
                "caption": (p.get("caption") or "").replace("\n", " ")[:90],
            }
        )
    return {
        "handle": f"@{handle}",
        "followers": prof.get("followersCount"),
        "externalUrl": prof.get("externalUrl"),
        "posts": items,
    }


def audit_tiktok(token: str, handle: str, limit: int = 12) -> dict:
    tt = run_actor(
        token,
        "clockworks~tiktok-profile-scraper",
        {"profiles": [handle], "resultsPerPage": limit, "shouldDownloadVideos": False},
    )
    tt_sorted = sorted(tt, key=lambda x: x.get("createTimeISO", ""), reverse=True)
    items = []
    for v in tt_sorted:
        items.append(
            {
                "fecha": (v.get("createTimeISO") or "")[:16],
                "id": v.get("id", ""),
                "views": int(v.get("playCount") or 0),
                "likes": int(v.get("diggCount") or 0),
                "shares": int(v.get("shareCount") or 0),
                "saves": int(v.get("collectCount") or 0),
                "dur": int((v.get("videoMeta") or {}).get("duration") or 0),
                "text": (v.get("text") or "").replace("\n", " ")[:90],
            }
        )
    return {"handle": f"@{handle}", "videos": items}


def classify_ig(posts: list, win_views: int, low_views: int, win_comments: int = 15) -> dict:
    winners, remixes, flops = [], [], []
    for p in posts[:8]:
        if p["type"] != "Video":
            continue
        if p["views"] >= win_views or p["comments"] >= win_comments:
            winners.append(p)
        elif 0 < p["views"] <= low_views:
            flops.append(p)
        if p["views"] >= win_views * 2:
            remixes.append(p)
    return {"winners": winners, "remixes": remixes, "flops": flops}


def classify_tt(videos: list, win_views: int = 2500, low_views: int = 700) -> dict:
    winners, flops = [], []
    for v in videos[:10]:
        if v["views"] >= win_views or (v["saves"] >= 5 and v["views"] >= 1800):
            winners.append(v)
        elif 0 < v["views"] <= low_views:
            flops.append(v)
    return {"winners": winners, "flops": flops}


def render_md(report: dict) -> str:
    lines = [
        f"# Reporte Diario Automático — {report['fecha_ar']}",
        f"> Generado automáticamente: `{report['timestamp_utc']}`",
        "",
        "## Resumen de Acción para Mañana (Regla 70/30)",
        "",
    ]

    # Indunor
    ind = report["clientes"]["indunor"]
    lines += [
        f"### 1. Indunor Ferretería (`{ind['ig']['handle']}` — `{ind['ig'].get('followers')}` seguidores)",
        f"- **Link bio:** `{ind['ig'].get('externalUrl')}`",
    ]
    c = ind["clasificacion"]
    if c["winners"]:
        lines.append(f"- **Decision grilla:** Hay **{len(c['winners'])} video(s) caliente(s)** — priorizar respuesta de comentarios (`PILETA`/`TRABAJO`) y evaluar **REMIX 15s** si siguen subiendo.")
        for w in c["winners"][:4]:
            lines.append(f"  - 🔥 `{w['fecha']}` | `{w['views']:,}v` · `{w['likes']}L` · `{w['comments']}c` · `{w['dur']}s` — {w['caption']}")
    else:
        lines.append("- **Decision grilla:** Mantener grilla base semanal sin cambios.")
    if c["flops"]:
        lines.append("- **Flojos / no repetir:**")
        for f in c["flops"][:3]:
            lines.append(f"  - ❌ `{f['fecha']}` | `{f['views']:,}v` · `{f['likes']}L` — {f['caption']}")
    lines.append("")

    # Chiche
    chi = report["clientes"]["chiche"]
    lines += [
        f"### 2. Chiche Fiambrería (`{chi['ig']['handle']}` — `{chi['ig'].get('followers')}` seguidores IG)",
        "- **Laboratorio TikTok → Feed IG (promover SOLO ganadores ≥2.5K o ≥5 guardados):**",
    ]
    ct = chi["clasificacion_tt"]
    if ct["winners"]:
        for w in ct["winners"][:4]:
            lines.append(f"  - 🔥 TT `{w['fecha']}` | `{w['views']:,}v` · `{w['likes']}L` · `{w['shares']}sh` · `{w['saves']}sv` · `{w['dur']}s` — {w['text']}")
    else:
        lines.append("  - ✅ Sin picos nuevos en TikTok; mantener grilla base.")
    if ct["flops"]:
        lines.append("- **Cortar / no repetir en TikTok:**")
        for f in ct["flops"][:3]:
            lines.append(f"  - ❌ TT `{f['fecha']}` | `{f['views']:,}v` · `{f['likes']}L` — {f['text']}")
    lines.append("- **Últimos Reels IG:**")
    for p in chi["ig"]["posts"][:4]:
        lines.append(f"  - IG `{p['fecha']}` | `{p['views']:,}v` · `{p['likes']}L` · `{p['comments']}c` · `{p['dur']}s` — {p['caption']}")
    lines.append("")

    # Buddhi
    bud = report["clientes"]["buddhi"]
    lines += [
        f"### 3. Buddhi Burgers (`{bud['ig']['handle']}` — `{bud['ig'].get('followers')}` seguidores)",
        f"- **Link bio:** `{bud['ig'].get('externalUrl')}`",
    ]
    cb = bud["clasificacion"]
    if cb["winners"]:
        for w in cb["winners"][:3]:
            lines.append(f"  - 🔥 `{w['fecha']}` | `{w['views']:,}v` · `{w['likes']}L` · `{w['comments']}c` — {w['caption']}")
    else:
        lines.append("- **Decision grilla:** Cuenta en arranque / sin picos recientes; seguir plan Founder-Led de la semana.")
    lines.append("")
    lines.append("---")
    lines.append("*Recordatorio: Para cambiar la cola de mañana, respondé `OK` o indicá el enroque en el chat.*")
    return "\n".join(lines) + "\n"


def main() -> int:
    token = load_token()
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ar = now_utc - datetime.timedelta(hours=3)
    fecha_ar = now_ar.strftime("%Y-%m-%d")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "timestamp_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fecha_ar": fecha_ar,
        "clientes": {},
    }

    ind_ig = audit_ig(token, "indunorferreteria", limit=12)
    report["clientes"]["indunor"] = {
        "ig": ind_ig,
        "clasificacion": classify_ig(ind_ig["posts"], win_views=5000, low_views=1500, win_comments=10),
    }

    chi_ig = audit_ig(token, "chichefiambres", limit=8)
    chi_tt = audit_tiktok(token, "chichefiambres", limit=12)
    report["clientes"]["chiche"] = {
        "ig": chi_ig,
        "tt": chi_tt,
        "clasificacion_tt": classify_tt(chi_tt["videos"], win_views=2500, low_views=700),
    }

    bud_ig = audit_ig(token, "buddhiburgers.ok", limit=8)
    report["clientes"]["buddhi"] = {
        "ig": bud_ig,
        "clasificacion": classify_ig(bud_ig["posts"], win_views=2000, low_views=500, win_comments=8),
    }

    md = render_md(report)
    (OUT_DIR / f"REPORTE_DIARIO_{fecha_ar}.md").write_text(md, encoding="utf-8")
    (OUT_DIR / "ULTIMO_REPORTE.md").write_text(md, encoding="utf-8")
    (OUT_DIR / "ULTIMO_REPORTE.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: Reporte diario generado en {OUT_DIR / f'REPORTE_DIARIO_{fecha_ar}.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
