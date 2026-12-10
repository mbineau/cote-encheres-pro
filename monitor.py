#!/usr/bin/env python3
"""Free daily & weekly monitoring for Enchères Auto Pro (Site SEO, Stores, GitHub, GoatCounter, Polar.sh)."""

from __future__ import annotations

import argparse
import csv
import html as html_lib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    from zoneinfo import ZoneInfo

    PARIS_TZ = ZoneInfo("Europe/Paris")
except Exception:
    PARIS_TZ = timezone(timedelta(hours=1))

ROOT_DIR = Path(__file__).resolve().parent
MONITOR_DIR = ROOT_DIR / "monitoring"
ENV_FILE = MONITOR_DIR / ".env"
CONFIG_FILE = MONITOR_DIR / "config.json"
MANUAL_FILE = MONITOR_DIR / "manual_metrics.json"
LATEST_FILE = MONITOR_DIR / "latest.json"
HISTORY_CSV = MONITOR_DIR / "history.csv"
REPORT_MD = MONITOR_DIR / "REPORT.md"

SITE_BASE_URL = "https://mbineau.github.io/cote-encheres-pro/"
SITE_PATHS = [
    "",
    "calculateur-frais-alcopa.html",
    "calculateur-frais-interencheres.html",
    "simulateur-enchere-max.html",
    "guide-acheter-voiture-alcopa.html",
    "frais-encheres-judiciaire-volontaire.html",
    "comparatif-encheres-auto-france.html",
    "carte-grise-voiture-encheres.html",
    "guide-controle-technique-encheres.html",
    "moteurs-a-eviter-encheres.html",
    "privacy.html",
    "cgv.html",
    "robots.txt",
    "sitemap.xml",
]

GITHUB_REPO = "mbineau/cote-encheres-pro"
POLAR_ORG_ID = "2f6d1950-99ff-4007-81e7-6a4e82e48ac5"
POLAR_MRR_TARGET_EUR = 100.0

STORE_TARGETS = [
    {
        "key": "alcopa_amo",
        "extension": "alcopa",
        "store": "firefox_amo",
        "label": "Alcopa Cote (Firefox AMO)",
        "id": "alcopa-cote@cote-encheres-pro.app",
        "api_url": "https://addons.mozilla.org/api/v5/addons/addon/alcopa-cote@cote-encheres-pro.app/",
        "public_url": "https://addons.mozilla.org/fr/firefox/addon/alcopa-cote-estimation-march%C3%A9-/",
    },
    {
        "key": "interencheres_amo",
        "extension": "interencheres",
        "store": "firefox_amo",
        "label": "Interenchères Cote (Firefox AMO)",
        "id": "interencheres-cote@cote-encheres-pro.app",
        "api_url": "https://addons.mozilla.org/api/v5/addons/addon/interencheres-cote@cote-encheres-pro.app/",
        "public_url": "https://addons.mozilla.org/fr/firefox/addon/interench%C3%A8res-cote-cote-frais-/",
    },
    {
        "key": "alcopa_cws",
        "extension": "alcopa",
        "store": "chrome_web_store",
        "label": "Alcopa Cote (Chrome Web Store)",
        "id": "mlamofagacifmgneconlpbaffkcfhhjm",
        "public_url": "https://chromewebstore.google.com/detail/mlamofagacifmgneconlpbaffkcfhhjm",
    },
    {
        "key": "interencheres_cws",
        "extension": "interencheres",
        "store": "chrome_web_store",
        "label": "Interenchères Cote (Chrome Web Store)",
        "id": "apgkmepocdjngagpkhhhkedlfpaegceg",
        "public_url": "https://chromewebstore.google.com/detail/apgkmepocdjngagpkhhhkedlfpaegceg",
    },
]

HISTORY_FIELDS = [
    "captured_at",
    "site_ok_count",
    "site_total_count",
    "sitemap_urls",
    "stores_published",
    "total_store_users",
    "alcopa_users",
    "interencheres_users",
    "weekly_downloads",
    "gh_views_14d",
    "gh_uniques_14d",
    "web_views_7d",
    "cta_clicks_7d",
    "gsc_clicks_7d",
    "gsc_impressions_7d",
    "mrr_eur",
    "orders_count",
]


def _now_paris() -> datetime:
    return datetime.now(PARIS_TZ).replace(microsecond=0)


def _load_dotenv(path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not path.exists():
        return vals
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def _load_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return dict(default)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else dict(default)
    except Exception:
        return dict(default)


def _save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _http_get(
    url: str,
    headers: dict[str, str] | None = None,
    timeout: int = 12,
) -> dict[str, Any]:
    req_headers = {
        "User-Agent": "EncheresAutoPro-Monitor/1.0 (+https://mbineau.github.io/cote-encheres-pro/)",
        "Accept": "application/json, text/html, application/xml;q=0.9, */*;q=0.8",
    }
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            ms = round((time.perf_counter() - t0) * 1000)
            return {"ok": True, "status": resp.status, "ms": ms, "body": body, "url": resp.geturl()}
    except urllib.error.HTTPError as exc:
        ms = round((time.perf_counter() - t0) * 1000)
        try:
            body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            body = ""
        return {"ok": False, "status": exc.code, "ms": ms, "body": body, "error": f"HTTP {exc.code}"}
    except Exception as exc:
        ms = round((time.perf_counter() - t0) * 1000)
        return {"ok": False, "status": 0, "ms": ms, "body": "", "error": str(exc)}


def check_site_health() -> dict[str, Any]:
    pages: list[dict[str, Any]] = []
    sitemap_urls = 0
    has_amo_links = False
    has_cws_links = False
    has_edge_links = False

    for path in SITE_PATHS:
        url = urllib.parse.urljoin(SITE_BASE_URL, path)
        res = _http_get(url)
        is_ok = bool(res["ok"] and 200 <= int(res["status"]) < 400)
        pages.append(
            {
                "path": path or "index.html",
                "url": url,
                "ok": is_ok,
                "status": res["status"],
                "latency_ms": res["ms"],
                "error": res.get("error"),
            }
        )
        if is_ok and path == "":
            body_l = res["body"].lower()
            has_amo_links = "addons.mozilla.org" in body_l
            has_cws_links = "chromewebstore.google.com" in body_l
            has_edge_links = "microsoftedge.microsoft.com" in body_l
        if is_ok and path == "sitemap.xml":
            sitemap_urls = len(re.findall(r"<loc>", res["body"], flags=re.IGNORECASE))

    ok_count = sum(1 for p in pages if p["ok"])
    total_count = len(pages)
    avg_ms = round(sum(p["latency_ms"] for p in pages) / max(1, total_count))
    return {
        "base_url": SITE_BASE_URL,
        "all_ok": ok_count == total_count,
        "ok_count": ok_count,
        "total_count": total_count,
        "avg_latency_ms": avg_ms,
        "sitemap_urls": sitemap_urls,
        "site_has_amo_links": has_amo_links,
        "site_has_cws_links": has_cws_links,
        "site_has_edge_links": has_edge_links,
        "site_has_store_links": has_amo_links or has_cws_links,
        "pages": pages,
    }


def _check_amo_store(target: dict[str, Any]) -> dict[str, Any]:
    res = _http_get(target["api_url"])
    status_code = int(res.get("status") or 0)
    if res["ok"] and status_code == 200:
        try:
            data = json.loads(res["body"])
        except Exception:
            data = {}
        ratings = data.get("ratings") or {}
        cur_ver = data.get("current_version") or {}
        return {
            "key": target["key"],
            "extension": target["extension"],
            "store": target["store"],
            "label": target["label"],
            "status": "published",
            "http_status": status_code,
            "users": int(data.get("average_daily_users") or 0),
            "weekly_downloads": int(data.get("weekly_downloads") or 0),
            "rating": float(ratings.get("average") or 0.0),
            "ratings_count": int(ratings.get("count") or 0),
            "version": str(cur_ver.get("version") or ""),
            "url": str(data.get("url") or target["public_url"]),
        }
    if status_code in (401, 403, 404):
        return {
            "key": target["key"],
            "extension": target["extension"],
            "store": target["store"],
            "label": target["label"],
            "status": "pending_review",
            "http_status": status_code,
            "users": 0,
            "weekly_downloads": 0,
            "rating": 0.0,
            "ratings_count": 0,
            "version": "",
            "url": target["public_url"],
        }
    return {
        "key": target["key"],
        "extension": target["extension"],
        "store": target["store"],
        "label": target["label"],
        "status": "error",
        "http_status": status_code,
        "users": 0,
        "weekly_downloads": 0,
        "rating": 0.0,
        "ratings_count": 0,
        "version": "",
        "url": target["public_url"],
        "error": res.get("error", "Unknown AMO error"),
    }


def _parse_int_match(pattern: str, text: str) -> int:
    m = re.search(pattern, text, flags=re.IGNORECASE)
    if not m:
        return 0
    digits = re.sub(r"[^\d]", "", m.group(1))
    return int(digits) if digits else 0


def _check_cws_store(target: dict[str, Any]) -> dict[str, Any]:
    res = _http_get(target["public_url"])
    status_code = int(res.get("status") or 0)
    if not res["ok"]:
        return {
            "key": target["key"],
            "extension": target["extension"],
            "store": target["store"],
            "label": target["label"],
            "status": "pending_review" if status_code == 404 else "error",
            "http_status": status_code,
            "users": 0,
            "weekly_downloads": 0,
            "rating": 0.0,
            "ratings_count": 0,
            "version": "",
            "url": target["public_url"],
            "error": res.get("error"),
        }

    body = res["body"]
    title_match = re.search(r"<title>(.*?)</title>", body, flags=re.IGNORECASE | re.DOTALL)
    raw_title = html_lib.unescape(title_match.group(1)).strip() if title_match else ""
    og_match = re.search(
        r'<meta\s+property=["\']og:title["\']\s+content=["\'](.*?)["\']',
        body,
        flags=re.IGNORECASE | re.DOTALL,
    )
    og_title = html_lib.unescape(og_match.group(1)).strip() if og_match else ""
    effective_title = og_title or raw_title

    is_generic = effective_title in ("", "Chrome Web Store")
    if is_generic:
        return {
            "key": target["key"],
            "extension": target["extension"],
            "store": target["store"],
            "label": target["label"],
            "status": "pending_review",
            "http_status": status_code,
            "title": effective_title,
            "users": 0,
            "weekly_downloads": 0,
            "rating": 0.0,
            "ratings_count": 0,
            "version": "",
            "url": target["public_url"],
        }

    users = _parse_int_match(r"([\d\s\u00a0,]+)\s*(?:users|utilisateurs)\b", body)
    ratings_count = _parse_int_match(r"([\d\s\u00a0,]+)\s*(?:ratings|avis|notes)\b", body)
    rating_m = re.search(r"(\d(?:[.,]\d)?)\s*(?:out of 5|sur 5|/5)", body, flags=re.IGNORECASE)
    rating = float(rating_m.group(1).replace(",", ".")) if rating_m else 0.0

    return {
        "key": target["key"],
        "extension": target["extension"],
        "store": target["store"],
        "label": target["label"],
        "status": "published",
        "http_status": status_code,
        "title": effective_title,
        "users": users,
        "weekly_downloads": 0,
        "rating": rating,
        "ratings_count": ratings_count,
        "version": "",
        "url": target["public_url"],
    }


def check_stores() -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    for target in STORE_TARGETS:
        if target["store"] == "firefox_amo":
            items.append(_check_amo_store(target))
        else:
            items.append(_check_cws_store(target))

    published = [it for it in items if it["status"] == "published"]
    pending = [it for it in items if it["status"] == "pending_review"]
    alcopa_users = sum(it["users"] for it in items if it["extension"] == "alcopa")
    inter_users = sum(it["users"] for it in items if it["extension"] == "interencheres")
    return {
        "items": items,
        "published_count": len(published),
        "pending_count": len(pending),
        "total_count": len(items),
        "total_users": alcopa_users + inter_users,
        "alcopa_users": alcopa_users,
        "interencheres_users": inter_users,
        "weekly_downloads": sum(it["weekly_downloads"] for it in items),
        "ratings_count": sum(it["ratings_count"] for it in items),
    }


def check_github_traffic(enabled: bool = True) -> dict[str, Any]:
    if not enabled:
        return {"ok": False, "skipped": True, "views_14d": 0, "uniques_14d": 0, "clones_14d": 0}
    out = {"ok": False, "views_14d": 0, "uniques_14d": 0, "clones_14d": 0, "daily": []}
    try:
        v_proc = subprocess.run(
            ["gh", "api", f"repos/{GITHUB_REPO}/traffic/views"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if v_proc.returncode == 0 and v_proc.stdout.strip():
            v_data = json.loads(v_proc.stdout)
            out["ok"] = True
            out["views_14d"] = int(v_data.get("count") or 0)
            out["uniques_14d"] = int(v_data.get("uniques") or 0)
            out["daily"] = v_data.get("views") or []
        c_proc = subprocess.run(
            ["gh", "api", f"repos/{GITHUB_REPO}/traffic/clones"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if c_proc.returncode == 0 and c_proc.stdout.strip():
            c_data = json.loads(c_proc.stdout)
            out["clones_14d"] = int(c_data.get("count") or 0)
    except Exception as exc:
        out["error"] = str(exc)
    return out


def check_goatcounter(
    config: dict[str, Any],
    env_vars: dict[str, str],
    manual: dict[str, Any],
    now_dt: datetime,
) -> dict[str, Any]:
    site = str(
        env_vars.get("GOATCOUNTER_SITE")
        or os.environ.get("GOATCOUNTER_SITE")
        or config.get("goatcounter_site")
        or ""
    ).strip()
    token = str(
        env_vars.get("GOATCOUNTER_TOKEN")
        or os.environ.get("GOATCOUNTER_TOKEN")
        or ""
    ).strip()

    manual_views_7d = int(manual.get("web_views_7d") or 0)
    manual_cta_7d = int(manual.get("cta_clicks_7d") or 0)

    if not site:
        return {
            "configured": False,
            "site": "",
            "views_24h": 0,
            "views_7d": manual_views_7d,
            "cta_clicks_7d": manual_cta_7d,
            "top_paths": [],
            "source": "manual" if (manual_views_7d or manual_cta_7d) else "unconfigured",
        }

    base = f"https://{site}.goatcounter.com"
    if token:
        end_str = now_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        start_7d = (now_dt - timedelta(days=7)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        start_24h = (now_dt - timedelta(hours=24)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        headers = {"Authorization": f"Bearer {token}"}

        r7 = _http_get(
            f"{base}/api/v0/stats/total?start={urllib.parse.quote(start_7d)}&end={urllib.parse.quote(end_str)}",
            headers=headers,
        )
        r24 = _http_get(
            f"{base}/api/v0/stats/total?start={urllib.parse.quote(start_24h)}&end={urllib.parse.quote(end_str)}",
            headers=headers,
        )
        rhits = _http_get(
            f"{base}/api/v0/stats/hits?start={urllib.parse.quote(start_7d)}&end={urllib.parse.quote(end_str)}&limit=20",
            headers=headers,
        )
        if r7["ok"]:
            d7 = json.loads(r7["body"])
            d24 = json.loads(r24["body"]) if r24["ok"] else {}
            hits = json.loads(rhits["body"]).get("hits", []) if rhits["ok"] else []
            cta_clicks = sum(
                int(h.get("count") or 0)
                for h in hits
                if str(h.get("path") or "").startswith(("/cta-", "/store-"))
            )
            return {
                "configured": True,
                "site": site,
                "views_24h": int(d24.get("total") or 0),
                "views_7d": int(d7.get("total") or 0),
                "cta_clicks_7d": cta_clicks,
                "top_paths": [
                    {"path": h.get("path"), "count": int(h.get("count") or 0)} for h in hits[:8]
                ],
                "source": "goatcounter_api",
            }

    # Fallback: public counter endpoint if enabled in GoatCounter settings
    rc = _http_get(f"{base}/counter/TOTAL.json")
    if rc["ok"]:
        try:
            dc = json.loads(rc["body"])
            total_c = int(str(dc.get("count") or "0").replace(",", "").replace(" ", ""))
            return {
                "configured": True,
                "site": site,
                "views_24h": 0,
                "views_7d": max(manual_views_7d, total_c),
                "cta_clicks_7d": manual_cta_7d,
                "top_paths": [],
                "source": "goatcounter_public_counter",
            }
        except Exception:
            pass

    return {
        "configured": True,
        "site": site,
        "views_24h": 0,
        "views_7d": manual_views_7d,
        "cta_clicks_7d": manual_cta_7d,
        "top_paths": [],
        "source": "goatcounter_configured_no_token",
    }


def _polar_interval_to_monthly_eur(amount_cents: int, interval: str | None) -> float:
    eur = amount_cents / 100.0
    if interval == "year":
        return eur / 12.0
    if interval == "month":
        return eur
    return 0.0


def check_polar(env_vars: dict[str, str], manual: dict[str, Any]) -> dict[str, Any]:
    token = str(
        env_vars.get("POLAR_ACCESS_TOKEN") or os.environ.get("POLAR_ACCESS_TOKEN") or ""
    ).strip()
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        subs_res = _http_get(
            f"https://api.polar.sh/v1/subscriptions/?organization_id={POLAR_ORG_ID}&active=true&limit=100",
            headers=headers,
        )
        orders_res = _http_get(
            f"https://api.polar.sh/v1/orders/?organization_id={POLAR_ORG_ID}&limit=100",
            headers=headers,
        )
        if subs_res["ok"] and orders_res["ok"]:
            subs = (json.loads(subs_res["body"]) or {}).get("items") or []
            orders = (json.loads(orders_res["body"]) or {}).get("items") or []
            mrr = 0.0
            for s in subs:
                amount = int(s.get("amount") or (s.get("price") or {}).get("price_amount") or 0)
                interval = s.get("recurring_interval") or (s.get("price") or {}).get("recurring_interval")
                mrr += _polar_interval_to_monthly_eur(amount, interval)
            revenue_total = sum(int(o.get("amount") or o.get("total_amount") or 0) for o in orders) / 100.0
            return {
                "configured": True,
                "source": "polar_api",
                "mrr_eur": round(mrr, 2),
                "active_subscriptions": len(subs),
                "orders_count": len(orders),
                "revenue_total_eur": round(revenue_total, 2),
                "target_eur": POLAR_MRR_TARGET_EUR,
            }

    mrr_manual = float(manual.get("mrr_eur") or 0.0)
    orders_manual = int(manual.get("orders_count") or 0)
    return {
        "configured": False,
        "source": "manual" if (mrr_manual > 0 or orders_manual > 0) else "unconfigured",
        "mrr_eur": round(mrr_manual, 2),
        "active_subscriptions": int(manual.get("active_subscriptions") or 0),
        "orders_count": orders_manual,
        "revenue_total_eur": float(manual.get("revenue_total_eur") or 0.0),
        "target_eur": POLAR_MRR_TARGET_EUR,
    }


def _read_history() -> list[dict[str, str]]:
    if not HISTORY_CSV.exists():
        return []
    with HISTORY_CSV.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _compute_deltas(rows: list[dict[str, str]], current: dict[str, Any], now_dt: datetime) -> tuple[dict[str, Any], dict[str, Any]]:
    def _find_baseline(hours_back: int) -> dict[str, str] | None:
        cutoff = now_dt - timedelta(hours=hours_back)
        candidates: list[tuple[datetime, dict[str, str]]] = []
        for r in rows:
            ts_str = r.get("captured_at") or ""
            try:
                dt = datetime.fromisoformat(ts_str)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=PARIS_TZ)
                if dt <= cutoff:
                    candidates.append((dt, r))
            except Exception:
                continue
        if candidates:
            candidates.sort(key=lambda x: x[0])
            return candidates[-1][1]
        return rows[0] if rows else None

    def _diff(base: dict[str, str] | None) -> dict[str, Any]:
        if not base:
            return {"has_baseline": False}
        return {
            "has_baseline": True,
            "baseline_at": base.get("captured_at"),
            "stores_published": int(current["stores_published"]) - int(float(base.get("stores_published") or 0)),
            "total_store_users": int(current["total_store_users"]) - int(float(base.get("total_store_users") or 0)),
            "web_views_7d": int(current["web_views_7d"]) - int(float(base.get("web_views_7d") or 0)),
            "gsc_clicks_7d": int(current["gsc_clicks_7d"]) - int(float(base.get("gsc_clicks_7d") or 0)),
            "mrr_eur": round(float(current["mrr_eur"]) - float(base.get("mrr_eur") or 0.0), 2),
        }

    return _diff(_find_baseline(24)), _diff(_find_baseline(168))


def _append_history(row_data: dict[str, Any]) -> None:
    MONITOR_DIR.mkdir(parents=True, exist_ok=True)
    exists = HISTORY_CSV.exists() and HISTORY_CSV.stat().st_size > 0
    with HISTORY_CSV.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HISTORY_FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow({k: row_data.get(k, 0) for k in HISTORY_FIELDS})


def _render_markdown_report(snap: dict[str, Any]) -> str:
    s = snap["summary"]
    site = snap["site"]
    stores = snap["stores"]["items"]
    gsc = snap["gsc"]
    polar = snap["polar"]
    gh = snap["github"]
    alerts = snap["alerts"]

    lines = [
        "# Monitoring Enchères Auto Pro",
        "",
        f"- **Dernier relevé** : `{snap['captured_at']}`",
        f"- **Objectif** : `>= {POLAR_MRR_TARGET_EUR:.0f} €/mois` (MRR actuel : **{s['mrr_eur']:.2f} €**, commandes : **{s['orders_count']}**)",
        f"- **Santé site** : `{site['ok_count']}/{site['total_count']}` pages OK (latence moy. `{site['avg_latency_ms']} ms`, `{site['sitemap_urls']}` URLs dans `sitemap.xml`)",
        f"- **Stores en ligne** : `{s['stores_published']}/4` · Utilisateurs cumulés : **{s['total_store_users']}**",
        f"- **Trafic 7j** : Web `{s['web_views_7d']}` vues (`{s['cta_clicks_7d']}` clics CTA) · Search Console `{gsc['clicks_7d']}` clics / `{gsc['impressions_7d']}` impressions · GitHub `{gh['views_14d']}` vues (14j)",
        "",
        "## Statut des 4 Extensions (Stores)",
        "",
        "| Extension / Store | Statut | Utilisateurs | Téléchargements/sem | Note |",
        "| :--- | :--- | ---: | ---: | ---: |",
    ]
    for st in stores:
        rating_txt = f"{st['rating']:.1f} ({st['ratings_count']})" if st["ratings_count"] else "—"
        lines.append(
            f"| [{st['label']}]({st['url']}) | `{st['status']}` (HTTP {st['http_status']}) | {st['users']} | {st['weekly_downloads']} | {rating_txt} |"
        )

    lines.extend(["", "## Alertes & Prochaines Actions", ""])
    if alerts:
        for a in alerts:
            lines.append(f"- **[{a['severity'].upper()}]** {a['message']}")
    else:
        lines.append("- Aucune alerte bloquante détectée.")

    lines.extend(
        [
            "",
            "## Mise à jour rapide des métriques manuelles (optionnel)",
            "",
            "```powershell",
            "python monitor.py --set-gsc-clicks 12 --set-gsc-impressions 340 --set-gsc-position 14.2",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def _apply_cli_updates(args: argparse.Namespace) -> None:
    if args.set_goatcounter_site is not None:
        cfg = _load_json(CONFIG_FILE, {})
        cfg["goatcounter_site"] = args.set_goatcounter_site.strip()
        _save_json(CONFIG_FILE, cfg)

    manual_updates: dict[str, Any] = {}
    mapping = {
        "gsc_clicks_7d": args.set_gsc_clicks,
        "gsc_impressions_7d": args.set_gsc_impressions,
        "gsc_avg_position": args.set_gsc_position,
        "mrr_eur": args.set_mrr,
        "orders_count": args.set_orders,
        "web_views_7d": args.set_web_views_7d,
        "cta_clicks_7d": args.set_cta_clicks_7d,
    }
    for k, v in mapping.items():
        if v is not None:
            manual_updates[k] = v

    if manual_updates:
        manual = _load_json(MANUAL_FILE, {})
        manual.update(manual_updates)
        manual["updated_at"] = _now_paris().isoformat()
        _save_json(MANUAL_FILE, manual)


def run_monitor(no_github: bool = False) -> dict[str, Any]:
    now_dt = _now_paris()
    env_vars = _load_dotenv(ENV_FILE)
    config = _load_json(CONFIG_FILE, {})
    manual = _load_json(MANUAL_FILE, {})

    site = check_site_health()
    stores = check_stores()
    github = check_github_traffic(enabled=not no_github)
    web = check_goatcounter(config, env_vars, manual, now_dt)
    polar = check_polar(env_vars, manual)

    gsc = {
        "clicks_7d": int(manual.get("gsc_clicks_7d") or 0),
        "impressions_7d": int(manual.get("gsc_impressions_7d") or 0),
        "avg_position": float(manual.get("gsc_avg_position") or 0.0),
        "updated_at": manual.get("updated_at"),
    }

    days_live = 0
    history_rows = _read_history()
    if history_rows:
        try:
            first_dt = datetime.fromisoformat(history_rows[0]["captured_at"])
            if first_dt.tzinfo is None:
                first_dt = first_dt.replace(tzinfo=PARIS_TZ)
            days_live = max(0, (now_dt - first_dt).days)
        except Exception:
            days_live = 0

    summary = {
        "captured_at": now_dt.isoformat(),
        "site_ok": site["all_ok"],
        "site_ok_count": site["ok_count"],
        "site_total_count": site["total_count"],
        "sitemap_urls": site["sitemap_urls"],
        "site_has_amo_links": site["site_has_amo_links"],
        "site_has_cws_links": site["site_has_cws_links"],
        "site_has_edge_links": site["site_has_edge_links"],
        "site_has_store_links": site["site_has_store_links"],
        "stores_published": stores["published_count"],
        "stores_pending": stores["pending_count"],
        "stores_total": stores["total_count"],
        "total_store_users": stores["total_users"],
        "alcopa_users": stores["alcopa_users"],
        "interencheres_users": stores["interencheres_users"],
        "weekly_downloads": stores["weekly_downloads"],
        "store_ratings_count": stores["ratings_count"],
        "gh_views_14d": github["views_14d"],
        "gh_uniques_14d": github["uniques_14d"],
        "web_views_24h": web["views_24h"],
        "web_views_7d": web["views_7d"],
        "cta_clicks_7d": web["cta_clicks_7d"],
        "goatcounter_configured": web["configured"],
        "gsc_clicks_7d": gsc["clicks_7d"],
        "gsc_impressions_7d": gsc["impressions_7d"],
        "gsc_avg_position": gsc["avg_position"],
        "mrr_eur": polar["mrr_eur"],
        "orders_count": polar["orders_count"],
        "active_subscriptions": polar["active_subscriptions"],
        "polar_configured": polar["configured"],
        "days_live": days_live,
    }

    alerts: list[dict[str, str]] = []
    if not site["all_ok"]:
        broken = [p["path"] for p in site["pages"] if not p["ok"]]
        alerts.append({"severity": "critical", "message": f"Pages GitHub Pages en erreur : {', '.join(broken)}"})
    if stores["published_count"] > 0 and not site["site_has_store_links"]:
        alerts.append({
            "severity": "high",
            "message": f"{stores['published_count']} store(s) publié(s) mais liens directs absents de docs/index.html — intégrer les liens AMO/CWS et publier sur Edge Add-ons.",
        })
    if stores["published_count"] == 0:
        alerts.append({
            "severity": "info",
            "message": "0/4 stores validés pour l'instant (Firefox AMO & Chrome Web Store en cours de revue).",
        })
    if not web["configured"]:
        alerts.append({
            "severity": "info",
            "message": "Analytics web GoatCounter non configuré (hook prêt dans docs/analytics.js).",
        })

    deltas_24h, deltas_7d = _compute_deltas(history_rows, summary, now_dt)

    snapshot = {
        "captured_at": now_dt.isoformat(),
        "summary": summary,
        "deltas_24h": deltas_24h,
        "deltas_7d": deltas_7d,
        "alerts": alerts,
        "site": site,
        "stores": stores,
        "github": github,
        "web": web,
        "gsc": gsc,
        "polar": polar,
    }

    _save_json(LATEST_FILE, snapshot)
    _append_history(summary)
    MONITOR_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_MD.write_text(_render_markdown_report(snapshot), encoding="utf-8")
    return snapshot


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Monitoring gratuit Enchères Auto Pro")
    parser.add_argument("--json", action="store_true", help="Affiche le snapshot JSON sur stdout")
    parser.add_argument("--quiet", action="store_true", help="N'affiche rien sur stdout")
    parser.add_argument("--no-github", action="store_true", help="Ignore l'appel gh api traffic")
    parser.add_argument("--set-gsc-clicks", type=int, default=None)
    parser.add_argument("--set-gsc-impressions", type=int, default=None)
    parser.add_argument("--set-gsc-position", type=float, default=None)
    parser.add_argument("--set-mrr", type=float, default=None)
    parser.add_argument("--set-orders", type=int, default=None)
    parser.add_argument("--set-web-views-7d", type=int, default=None)
    parser.add_argument("--set-cta-clicks-7d", type=int, default=None)
    parser.add_argument("--set-goatcounter-site", type=str, default=None)

    args = parser.parse_args(argv)
    _apply_cli_updates(args)
    snap = run_monitor(no_github=args.no_github)

    if args.json:
        print(json.dumps(snap, ensure_ascii=False, indent=2))
    elif not args.quiet:
        s = snap["summary"]
        print(
            f"[Enchères Auto Pro] Site {s['site_ok_count']}/{s['site_total_count']} OK | "
            f"Stores {s['stores_published']}/4 | Users {s['total_store_users']} | "
            f"Web7j={s['web_views_7d']} GSC7j={s['gsc_clicks_7d']} GH14j={s['gh_views_14d']} | "
            f"MRR={s['mrr_eur']:.2f}€/100€"
        )
        print(f"Rapport généré : {REPORT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
