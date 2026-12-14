#!/usr/bin/env python3
"""
Memoria Cuantitativa Viva — Agencia Local 100K (v2.1)
Soporta datos live (Apify JSON) Y exports oficiales privados:
  - Meta Business Suite CSV (--meta-csv): Visualizaciones, Alcance, Likes, Compartidos, Guardados, Seguidores nuevos.
  - TikTok Studio CSV (--tt-csv): Total views, likes, comments, shares.

Uso:
  python3 scripts/memoria_cuantitativa.py --cliente chiche \
    --meta-csv /ruta/meta.csv --tt-csv /ruta/Content.csv
  python3 scripts/memoria_cuantitativa.py --cliente indunor \
    --ig /tmp/indunor_12dic/ig_reels.json
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import statistics
from collections import defaultdict

MESES_ES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}


def parse_iso(s):
    if not s:
        return None
    s = s.replace("Z", "+00:00")
    try:
        return dt.datetime.fromisoformat(s)
    except Exception:
        return None


def parse_meta_dt(s):
    if not s:
        return None
    for fmt in ("%m/%d/%Y %H:%M", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M"):
        try:
            return dt.datetime.strptime(s.strip(), fmt)
        except Exception:
            pass
    return None


def parse_tt_es_date(s):
    # Ej: "11 de diciembre" -> asume 2026
    m = re.search(r"(\d{1,2})\s+de\s+([a-záéíóú]+)", (s or "").lower())
    if not m:
        return None
    day = int(m.group(1))
    mes = MESES_ES.get(m.group(2), 12)
    return dt.datetime(2026, mes, day, 12, 0)


def to_int(val):
    if val is None or val == "":
        return 0
    try:
        return int(float(str(val).replace(",", "").strip()))
    except Exception:
        return 0


def dur_bucket(d):
    if d <= 0:
        return "desconocida"
    if d <= 15:
        return "01_micro (<=15s)"
    if d <= 24:
        return "02_ganadora (16-24s)"
    if d <= 35:
        return "03_media (25-35s)"
    return "04_larga (>35s)"


def tag_indunor(cap):
    c = (cap or "").lower()
    if any(k in c for k in ["6.000", "gel", "skimmer"]):
        return "pileta_gel_skimmer"
    if any(k in c for k in ["hongo negro", "killer"]):
        return "pileta_hongo_negro"
    if any(k in c for k in ["oxi", "marrón", "marron", "río", "rio"]):
        return "pileta_agua_marron_oxi"
    if any(k in c for k in ["vacaciones", "boya", "bio"]):
        return "pileta_vacaciones_boya"
    if any(k in c for k in ["sarro", "azulada", "power ion"]):
        return "pileta_sarro_azulada"
    if any(k in c for k in ["ph", "todos juntos", "cloro todos los días"]):
        return "pileta_ph_error"
    if any(k in c for k in ["paredes verdes", "pileta", "equipar la pileta"]):
        return "pileta_general"
    if any(k in c for k in ["ropa", "bermuda", "taller", "entraron", "equiparlos"]):
        return "oficio_ropa_trabajo"
    if any(k in c for k in ["botines", "pampero", "dieléctricos"]):
        return "oficio_botines_pampero"
    if any(k in c for k in ["cardales", "zárate", "zarate", "envío", "envios"]):
        return "servicio_envios_dia"
    if any(k in c for k in ["silicona", "hongos", "pu 44", "pu44"]):
        return "ferreteria_siliconas"
    if any(k in c for k in ["albañil", "cuchara", "fratacho"]):
        return "obra_combo_albanil"
    if any(k in c for k in ["alambre", "media sombra"]):
        return "obra_alambre"
    if any(k in c for k in ["vtv", "cebrada", "reflectiva"]):
        return "seguridad_vtv"
    return "otros"


def tag_chiche(cap):
    c = (cap or "").lower()
    if any(k in c for k in ["freezer", "frizar"]):
        return "microtip_freezer"
    if any(k in c for k in ["cuántos días", "bandeja", "cortado en el momento"]):
        return "diferencial_fresco_vs_bandeja"
    if any(k in c for k in ["queso", "picero", "muzzarella"]):
        return "producto_queso_picero"
    if any(k in c for k in ["prepizza", "amasar", "pizza"]):
        return "cena_pizzas_prepizzas"
    if any(k in c for k in ["sánguche", "sanguche", "sándwich", "sandwich", "jamón querés"]):
        return "almuerzo_sandwiches"
    if any(k in c for k in ["pan dulce", "sidra", "24", "diciembre", "fiestas"]):
        return "estacional_fiestas"
    if any(k in c for k in ["picada", "venite a casa", "juntada"]):
        return "picadas_juntadas"
    if any(k in c for k in ["finito", "grueso"]):
        return "debate_corte_finito_grueso"
    if any(k in c for k in ["saliste tarde", "21 hs", "horno"]):
        return "dolor_saliste_tarde_21hs"
    if "pasate por avenida" in c:
        return "sin_gancho_generico"
    return "otros"


def get_tagger(cliente):
    return tag_indunor if cliente == "indunor" else tag_chiche


def pick(d, *keys):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return ""


def load_meta_csv(path, cliente):
    rows = []
    tagger = get_tagger(cliente)
    with open(path, encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            cap = str(pick(x, "Descripción", "Description")).replace("\r", " ").replace("\n", " ").strip()
            ts = parse_meta_dt(pick(x, "Hora de publicación", "Publish time"))
            views = to_int(pick(x, "Visualizaciones", "Views"))
            reach = to_int(pick(x, "Alcance", "Reach"))
            likes = to_int(pick(x, "Me gusta", "Likes"))
            shares = to_int(pick(x, "Veces que se ha compartido", "Shares"))
            saves = to_int(pick(x, "Veces guardado", "Saves"))
            follows = to_int(pick(x, "Seguidores", "Follows"))
            comms = to_int(pick(x, "Comentarios", "Comments"))
            dur = to_int(pick(x, "Duración (segundos)", "Duration (sec)"))
            replay = round(views / reach, 2) if reach > 0 else None
            rows.append({
                "platform": "instagram_privado",
                "id": pick(x, "identificador de la publicación", "Post ID"),
                "timestamp": ts.isoformat() if ts else "",
                "_dt": ts,
                "views": views,
                "reach": reach,
                "replay_ratio": replay,
                "likes": likes,
                "comments": comms,
                "saves": saves,
                "shares": shares,
                "new_followers": follows,
                "duration": dur,
                "dur_bucket": dur_bucket(dur),
                "tema": tagger(cap),
                "caption_preview": cap[:100],
            })
    return rows


def load_tt_csv(path, cliente):
    rows = []
    tagger = get_tagger(cliente)
    with open(path, encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            cap = (x.get("Video title") or "").replace("\r", " ").replace("\n", " ").strip()
            ts = parse_tt_es_date(x.get("Post time"))
            views = to_int(x.get("Total views"))
            likes = to_int(x.get("Total likes"))
            comms = to_int(x.get("Total comments"))
            shares = to_int(x.get("Total shares"))
            rows.append({
                "platform": "tiktok_studio",
                "id": (x.get("Video link") or "").split("/")[-1],
                "timestamp": ts.isoformat() if ts else "",
                "_dt": ts,
                "views": views,
                "reach": None,
                "replay_ratio": None,
                "likes": likes,
                "comments": comms,
                "saves": None,
                "shares": shares,
                "new_followers": None,
                "duration": 0,
                "dur_bucket": "desconocida",
                "tema": tagger(cap),
                "caption_preview": cap[:100],
            })
    return rows


def load_ig_json(path, cliente):
    items = json.load(open(path, encoding="utf-8"))
    rows = []
    tagger = get_tagger(cliente)
    for x in items:
        cap = (x.get("caption") or "").replace("\r", " ").replace("\n", " ").strip()
        ts = parse_iso(x.get("timestamp"))
        views = int(x.get("videoPlayCount") or x.get("videoViewCount") or 0)
        likes = int(x.get("likesCount") or 0)
        comms = int(x.get("commentsCount") or 0)
        dur = int(round(float(x.get("videoDuration") or 0)))
        rows.append({
            "platform": "instagram",
            "id": x.get("shortCode") or x.get("id") or "",
            "timestamp": ts.isoformat() if ts else "",
            "_dt": ts,
            "views": views,
            "reach": None,
            "replay_ratio": None,
            "likes": likes,
            "comments": comms,
            "saves": None,
            "shares": None,
            "new_followers": None,
            "duration": dur,
            "dur_bucket": dur_bucket(dur),
            "tema": tagger(cap),
            "caption_preview": cap[:100],
        })
    return rows


def load_tt_json(path, cliente):
    items = json.load(open(path, encoding="utf-8"))
    rows = []
    tagger = get_tagger(cliente)
    for x in items:
        cap = (x.get("text") or "").replace("\r", " ").replace("\n", " ").strip()
        ts = parse_iso(x.get("createTimeISO"))
        views = int(x.get("playCount") or 0)
        likes = int(x.get("diggCount") or 0)
        comms = int(x.get("commentCount") or 0)
        saves = int(x.get("collectCount") or 0)
        shares = int(x.get("shareCount") or 0)
        dur = int(round(float(x.get("videoMeta", {}).get("duration") or 0)))
        rows.append({
            "platform": "tiktok",
            "id": str(x.get("id") or ""),
            "timestamp": ts.isoformat() if ts else "",
            "_dt": ts,
            "views": views,
            "reach": None,
            "replay_ratio": None,
            "likes": likes,
            "comments": comms,
            "saves": saves,
            "shares": shares,
            "new_followers": None,
            "duration": dur,
            "dur_bucket": dur_bucket(dur),
            "tema": tagger(cap),
            "caption_preview": cap[:100],
        })
    return rows


def detect_bursts(rows, gap_minutes=15):
    by_plat = defaultdict(list)
    for r in rows:
        if r["_dt"] and r["platform"] != "tiktok_studio":
            by_plat[r["platform"]].append(r)
    for plat, arr in by_plat.items():
        arr.sort(key=lambda a: a["_dt"])
        for i, r in enumerate(arr):
            near_prev = i > 0 and (r["_dt"] - arr[i - 1]["_dt"]).total_seconds() <= gap_minutes * 60
            near_next = i + 1 < len(arr) and (arr[i + 1]["_dt"] - r["_dt"]).total_seconds() <= gap_minutes * 60
            r["en_rafaga"] = bool(near_prev or near_next)
    for r in rows:
        r.setdefault("en_rafaga", None if r["platform"] == "tiktok_studio" else False)


def summarize(cliente, rows):
    detect_bursts(rows)
    all_views = [r["views"] for r in rows if r["views"] > 0]
    mediana = int(statistics.median(all_views)) if all_views else 0
    promedio = int(sum(all_views) / len(all_views)) if all_views else 0

    total_new_followers = sum(r["new_followers"] or 0 for r in rows)
    total_saves = sum(r["saves"] or 0 for r in rows)
    total_shares = sum(r["shares"] or 0 for r in rows)

    by_tema = defaultdict(list)
    by_dur = defaultdict(list)
    by_burst = {"turno_limpio": [], "en_rafaga": []}
    for r in rows:
        by_tema[r["tema"]].append(r)
        if r["duration"] > 0:
            by_dur[r["dur_bucket"]].append(r["views"])
        if r["en_rafaga"] is not None:
            by_burst["en_rafaga" if r["en_rafaga"] else "turno_limpio"].append(r["views"])

    tema_stats = {}
    blacklist = []
    winners = []
    for t, arr in sorted(by_tema.items(), key=lambda kv: sum(x["views"] for x in kv[1]) / max(1, len(kv[1])), reverse=True):
        vs = [x["views"] for x in arr]
        avg = int(sum(vs) / len(vs))
        mx = max(vs)
        fols = sum(x["new_followers"] or 0 for x in arr)
        svs = sum(x["saves"] or 0 for x in arr)
        shs = sum(x["shares"] or 0 for x in arr)
        tema_stats[t] = {
            "videos": len(arr), "avg_views": avg, "max_views": mx,
            "new_followers": fols, "saves": svs, "shares": shs
        }
        if len(arr) >= 2 and avg < max(300, int(mediana * 0.65)):
            blacklist.append({"tema": t, "videos": len(arr), "avg_views": avg, "motivo": "Falló >=2 veces bajo la mediana"})
        if mx >= max(1200, int(mediana * 2)):
            winners.append({"tema": t, "videos": len(arr), "avg_views": avg, "max_views": mx, "new_followers": fols, "saves": svs, "shares": shs})

    dur_stats = {
        k: {"videos": len(v), "avg_views": int(sum(v) / len(v)), "max_views": max(v)}
        for k, v in sorted(by_dur.items())
    }
    burst_stats = {
        k: {"videos": len(v), "avg_views": int(sum(v) / len(v)) if v else 0}
        for k, v in by_burst.items()
    }

    clean_rows = []
    for r in sorted(rows, key=lambda a: a["timestamp"], reverse=True):
        c = dict(r)
        c.pop("_dt", None)
        clean_rows.append(c)

    return {
        "cliente": cliente,
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "total_videos_auditados": len(rows),
        "promedio_global_vistas": promedio,
        "mediana_global_vistas": mediana,
        "metricas_privadas_acumuladas": {
            "seguidores_nuevos_ig": total_new_followers,
            "guardados_totales": total_saves,
            "compartidos_totales": total_shares,
        },
        "impacto_canibalizacion": burst_stats,
        "rendimiento_por_duracion": dur_stats,
        "rendimiento_por_tema": tema_stats,
        "temas_ganadores": winners,
        "lista_negra_automatica": blacklist,
        "top_5_videos": sorted(clean_rows, key=lambda x: x["views"], reverse=True)[:5],
        "top_conversores_seguidores_ig": sorted(
            [c for c in clean_rows if (c.get("new_followers") or 0) > 0],
            key=lambda x: (x.get("new_followers") or 0, x.get("saves") or 0),
            reverse=True
        )[:5],
        "historial": clean_rows,
    }


def write_md(data, path):
    mp = data["metricas_privadas_acumuladas"]
    lines = [
        f"# Memoria Cuantitativa Viva — `{data['cliente'].upper()}`",
        f"> Actualizado: `{data['updated_at']}` · Videos: **`{data['total_videos_auditados']}`** · Mediana: **`{data['mediana_global_vistas']:,}v`** · Seguidores nuevos IG: **`+{mp['seguidores_nuevos_ig']}`** · Guardados: **`{mp['guardados_totales']}`** · Compartidos: **`{mp['compartidos_totales']}`**",
        "",
        "## 1. Impacto de Canibalización (Turno Limpio vs. Ráfaga <=15 min)",
        "| Modo de subida | Videos | Promedio vistas |",
        "| :--- | ---: | ---: |",
    ]
    for k, v in data["impacto_canibalizacion"].items():
        lines.append(f"| `{k}` | {v['videos']} | **{v['avg_views']:,}v** |")

    lines += [
        "",
        "## 2. Rendimiento por Duración",
        "| Rango | Videos | Promedio | Máximo |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for k, v in data["rendimiento_por_duracion"].items():
        lines.append(f"| `{k}` | {v['videos']} | **{v['avg_views']:,}v** | {v['max_views']:,}v |")

    lines += [
        "",
        "## 3. Temas Ganadores (Repetir / Escalar)",
    ]
    for w in data["temas_ganadores"]:
        extra = f" · +{w['new_followers']} seg · {w['saves']}G · {w['shares']}C"
        lines.append(f"- **`{w['tema']}`**: {w['videos']} vids · prom **{w['avg_views']:,}v** · pico **{w['max_views']:,}v**{extra}")

    lines += [
        "",
        "## 4. Top Videos que Traen Seguidores y Guardados (Insights Privados IG)",
    ]
    for c in data["top_conversores_seguidores_ig"]:
        lines.append(f"- **+{c['new_followers']} seg · {c['saves']}G** ({c['views']:,}v, alc {c['reach']:,}, replay {c['replay_ratio']}x, `{c['duration']}s`) — {c['caption_preview']}")

    lines += [
        "",
        "## 5. Lista Negra Automática (NO repetir sin rediseño)",
    ]
    if data["lista_negra_automatica"]:
        for b in data["lista_negra_automatica"]:
            lines.append(f"- **`{b['tema']}`**: {b['videos']} vids · promedio **{b['avg_views']:,}v** ({b['motivo']})")
    else:
        lines.append("- *(Sin temas bloqueados todavía con >=2 fallos bajo mediana).*")

    lines += [
        "",
        "## 6. Top 5 Videos Históricos",
    ]
    for t in data["top_5_videos"]:
        lines.append(f"- `[{t['platform']}]` **{t['views']:,}v** ({t['likes']}L, {t['shares'] or 0}C, `{t['tema']}`) — {t['caption_preview']}")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cliente", required=True, choices=["indunor", "chiche"])
    p.add_argument("--ig", help="Ruta JSON Apify Instagram")
    p.add_argument("--tt", help="Ruta JSON Apify TikTok")
    p.add_argument("--meta-csv", help="Ruta CSV oficial Meta Business Suite")
    p.add_argument("--tt-csv", help="Ruta CSV oficial TikTok Studio")
    args = p.parse_args()

    rows = []
    if args.meta_csv and os.path.exists(args.meta_csv):
        rows.extend(load_meta_csv(args.meta_csv, args.cliente))
    elif args.ig and os.path.exists(args.ig):
        rows.extend(load_ig_json(args.ig, args.cliente))

    if args.tt_csv and os.path.exists(args.tt_csv):
        rows.extend(load_tt_csv(args.tt_csv, args.cliente))
    elif args.tt and os.path.exists(args.tt):
        rows.extend(load_tt_json(args.tt, args.cliente))

    data = summarize(args.cliente, rows)
    base_dir = f"clientes/{args.cliente}/cerebro"
    os.makedirs(base_dir, exist_ok=True)
    jpath = f"{base_dir}/MEMORY_METRICAS.json"
    mpath = f"{base_dir}/MEMORY_METRICAS.md"
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    write_md(data, mpath)
    print(f"[OK] {args.cliente}: {len(rows)} videos -> {jpath} y {mpath}")
    print("  Privadas:", data["metricas_privadas_acumuladas"])
    print("  Canibalización:", data["impacto_canibalizacion"])
    print("  Top Seguidores IG:", [(x["new_followers"], x["saves"], x["views"], x["tema"]) for x in data["top_conversores_seguidores_ig"]])


if __name__ == "__main__":
    main()
