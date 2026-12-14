#!/usr/bin/env python3
"""
Memoria Cuantitativa Viva — Agencia Local 100K (v2.0)
Calcula scores reales por formato, duración, canibalización por ráfagas y lista negra
a partir de datos live (Apify) + métricas privadas opcionales (Meta Insights / TikTok Studio).

Uso:
  python3 scripts/memoria_cuantitativa.py --cliente indunor --ig /tmp/indunor_12dic/ig_reels.json
  python3 scripts/memoria_cuantitativa.py --cliente chiche --ig /tmp/chiche_11dic/ig.json --tt /tmp/chiche_11dic/tt.json
"""
import argparse
import datetime as dt
import json
import os
import statistics
from collections import defaultdict


def parse_iso(s):
    if not s:
        return None
    s = s.replace("Z", "+00:00")
    try:
        return dt.datetime.fromisoformat(s)
    except Exception:
        return None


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
    if any(k in c for k in ["sánguche", "sanguche", "sándwich", "sandwich"]):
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


def load_ig(path, cliente):
    items = json.load(open(path, encoding="utf-8"))
    rows = []
    for x in items:
        cap = (x.get("caption") or "").replace("\r", " ").replace("\n", " ").strip()
        ts = parse_iso(x.get("timestamp"))
        views = int(x.get("videoPlayCount") or x.get("videoViewCount") or 0)
        likes = int(x.get("likesCount") or 0)
        comms = int(x.get("commentsCount") or 0)
        dur = int(round(float(x.get("videoDuration") or 0)))
        tagger = tag_indunor if cliente == "indunor" else tag_chiche
        rows.append({
            "platform": "instagram",
            "id": x.get("shortCode") or x.get("id") or "",
            "timestamp": ts.isoformat() if ts else "",
            "_dt": ts,
            "views": views,
            "likes": likes,
            "comments": comms,
            "saves": None,
            "shares": None,
            "avg_watch_sec": None,
            "wa_clicks": None,
            "duration": dur,
            "dur_bucket": dur_bucket(dur),
            "tema": tagger(cap),
            "caption_preview": cap[:100],
        })
    return rows


def load_tt(path, cliente):
    items = json.load(open(path, encoding="utf-8"))
    rows = []
    for x in items:
        cap = (x.get("text") or "").replace("\r", " ").replace("\n", " ").strip()
        ts = parse_iso(x.get("createTimeISO"))
        views = int(x.get("playCount") or 0)
        likes = int(x.get("diggCount") or 0)
        comms = int(x.get("commentCount") or 0)
        saves = int(x.get("collectCount") or 0)
        shares = int(x.get("shareCount") or 0)
        dur = int(round(float(x.get("videoMeta", {}).get("duration") or 0)))
        tagger = tag_indunor if cliente == "indunor" else tag_chiche
        rows.append({
            "platform": "tiktok",
            "id": str(x.get("id") or ""),
            "timestamp": ts.isoformat() if ts else "",
            "_dt": ts,
            "views": views,
            "likes": likes,
            "comments": comms,
            "saves": saves,
            "shares": shares,
            "avg_watch_sec": None,
            "wa_clicks": None,
            "duration": dur,
            "dur_bucket": dur_bucket(dur),
            "tema": tagger(cap),
            "caption_preview": cap[:100],
        })
    return rows


def detect_bursts(rows, gap_minutes=15):
    by_plat = defaultdict(list)
    for r in rows:
        if r["_dt"]:
            by_plat[r["platform"]].append(r)
    for plat, arr in by_plat.items():
        arr.sort(key=lambda a: a["_dt"])
        for i, r in enumerate(arr):
            near_prev = i > 0 and (r["_dt"] - arr[i - 1]["_dt"]).total_seconds() <= gap_minutes * 60
            near_next = i + 1 < len(arr) and (arr[i + 1]["_dt"] - r["_dt"]).total_seconds() <= gap_minutes * 60
            r["en_rafaga"] = bool(near_prev or near_next)
    for r in rows:
        r.setdefault("en_rafaga", False)


def summarize(cliente, rows):
    detect_bursts(rows)
    all_views = [r["views"] for r in rows if r["views"] > 0]
    mediana = int(statistics.median(all_views)) if all_views else 0
    promedio = int(sum(all_views) / len(all_views)) if all_views else 0

    by_tema = defaultdict(list)
    by_dur = defaultdict(list)
    by_burst = {"turno_limpio": [], "en_rafaga": []}
    for r in rows:
        by_tema[r["tema"]].append(r["views"])
        by_dur[r["dur_bucket"]].append(r["views"])
        by_burst["en_rafaga" if r["en_rafaga"] else "turno_limpio"].append(r["views"])

    tema_stats = {}
    blacklist = []
    winners = []
    for t, vs in sorted(by_tema.items(), key=lambda kv: sum(kv[1]) / max(1, len(kv[1])), reverse=True):
        avg = int(sum(vs) / len(vs))
        mx = max(vs)
        tema_stats[t] = {"videos": len(vs), "avg_views": avg, "max_views": mx}
        if len(vs) >= 2 and avg < max(300, int(mediana * 0.65)):
            blacklist.append({"tema": t, "videos": len(vs), "avg_views": avg, "motivo": "Falló >=2 veces muy por debajo de la mediana"})
        if mx >= max(1200, int(mediana * 2)):
            winners.append({"tema": t, "videos": len(vs), "avg_views": avg, "max_views": mx})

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
        "impacto_canibalizacion": burst_stats,
        "rendimiento_por_duracion": dur_stats,
        "rendimiento_por_tema": tema_stats,
        "temas_ganadores": winners,
        "lista_negra_automatica": blacklist,
        "top_5_videos": sorted(clean_rows, key=lambda x: x["views"], reverse=True)[:5],
        "historial": clean_rows,
    }


def write_md(data, path):
    lines = [
        f"# Memoria Cuantitativa Viva — `{data['cliente'].upper()}`",
        f"> Última actualización: `{data['updated_at']}` · Videos auditados: **`{data['total_videos_auditados']}`** · Mediana: **`{data['mediana_global_vistas']:,}v`** · Promedio: **`{data['promedio_global_vistas']:,}v`**",
        "",
        "## 1. Impacto Real de Canibalización (Turno Limpio vs. Ráfaga <=15 min)",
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
        lines.append(f"- **`{w['tema']}`**: {w['videos']} vids · promedio **{w['avg_views']:,}v** · pico **{w['max_views']:,}v**")

    lines += [
        "",
        "## 4. Lista Negra Automática (NO repetir sin rediseño)",
    ]
    if data["lista_negra_automatica"]:
        for b in data["lista_negra_automatica"]:
            lines.append(f"- **`{b['tema']}`**: {b['videos']} vids · promedio **{b['avg_views']:,}v** ({b['motivo']})")
    else:
        lines.append("- *(Sin temas bloqueados todavía con >=2 fallos bajo mediana).*")

    lines += [
        "",
        "## 5. Top 5 Videos Históricos en Memoria",
    ]
    for t in data["top_5_videos"]:
        lines.append(f"- `[{t['platform']}]` **{t['views']:,}v** ({t['likes']}L, `{t['duration']}s`, `{t['tema']}`) — {t['caption_preview']}")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cliente", required=True, choices=["indunor", "chiche"])
    p.add_argument("--ig", help="Ruta JSON Apify Instagram")
    p.add_argument("--tt", help="Ruta JSON Apify TikTok")
    args = p.parse_args()

    rows = []
    if args.ig and os.path.exists(args.ig):
        rows.extend(load_ig(args.ig, args.cliente))
    if args.tt and os.path.exists(args.tt):
        rows.extend(load_tt(args.tt, args.cliente))

    data = summarize(args.cliente, rows)
    base_dir = f"clientes/{args.cliente}/cerebro"
    os.makedirs(base_dir, exist_ok=True)
    jpath = f"{base_dir}/MEMORY_METRICAS.json"
    mpath = f"{base_dir}/MEMORY_METRICAS.md"
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    write_md(data, mpath)
    print(f"[OK] {args.cliente}: {len(rows)} videos -> {jpath} y {mpath}")
    print("  Canibalización:", data["impacto_canibalizacion"])
    print("  Blacklist:", [b["tema"] for b in data["lista_negra_automatica"]])


if __name__ == "__main__":
    main()
