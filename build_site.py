import html
import json
import os
import re
import struct
import time
import urllib.parse
import zlib
from datetime import datetime
import requests

# ==========================================
# CONFIGURAZIONE PORTALE (ricambirobotcheck.it v4.6 CleanTech Lab)
# ==========================================
NOME_PORTALE = "RicambiRobot Check"
DOMINIO_SITO = "https" + "://ricambirobotcheck.it"
INDEXNOW_ENDPOINT = "https" + "://api.indexnow.org/indexnow"
INDEXNOW_FALLBACK_ENDPOINT = "https" + "://yandex.com/indexnow"

# ==========================================
# CONFIGURAZIONE AFFILIATI CENTRALIZZATA (affiliates_config.json)
# ==========================================
def load_affiliates_config():
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "affiliates_config.json")
    with open(cfg_path, "r", encoding="utf-8") as fh:
        return json.load(fh)

AFF_CFG = load_affiliates_config()
AMAZON_ENABLED = bool(AFF_CFG.get("amazon", {}).get("attivo", True))
AMAZON_TAG = AFF_CFG.get("amazon", {}).get("tag", "")
EBAY_ENABLED = bool(AFF_CFG.get("ebay", {}).get("attivo", True))
EBAY_CAMPID = AFF_CFG.get("ebay", {}).get("campid", "")
AWIN_ENABLED = bool(AFF_CFG.get("awin", {}).get("attivo", True))
AWIN_PUBLISHER_ID = AFF_CFG.get("awin", {}).get("publisher_id", "") if AWIN_ENABLED else ""
AWIN_MERCHANTS = AFF_CFG.get("awin", {}).get("merchants", [])


def merchant_ready(m):
    """Un merchant e' utilizzabile solo con flag attivo e MID compilato."""
    return bool(AWIN_PUBLISHER_ID and m.get("attivo") and str(m.get("mid", "")).strip() and (m.get("search_url") or m.get("url")))


def awin_active_merchants(categorie=None):
    return [m for m in AWIN_MERCHANTS if merchant_ready(m) and (categorie is None or m.get("categoria") in categorie)]


def awin_legacy_pick(categoria):
    """(mid, nome, url_template) del primo merchant attivo della categoria; nome di default se nessuno attivo."""
    pool = [m for m in AWIN_MERCHANTS if m.get("categoria") == categoria]
    ready = [m for m in pool if merchant_ready(m)]
    if ready:
        m = ready[0]
        return str(m["mid"]).strip(), m.get("nome", ""), m.get("search_url") or m.get("url", "")
    if pool:
        return "", pool[0].get("nome", ""), pool[0].get("search_url") or pool[0].get("url", "")
    return "", "", ""


AWIN_KIT_MID, AWIN_KIT_NAME, AWIN_KIT_SEARCH = awin_legacy_pick("ricambi")
AWIN_REFURB_MID, AWIN_REFURB_NAME, AWIN_REFURB_SEARCH = awin_legacy_pick("ricondizionato")

INDEXNOW_KEY = os.environ.get("INDEXNOW_KEY") or "7c3b9e1a4f8d2056b1e9c4a7d2f8b310"
CONTACT_EMAIL = "redazione@ricambirobotcheck.it"
MAX_AI_CALLS_PER_RUN = 18
MAX_AI_SECONDS = 85
OUTPUT_DIR = "public"
DB_FILE = "database.json"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

BESTSELLER_KEYWORDS = [
    "s8 pro ultra", "s7 maxv", "q revo", "qrevo", "l10s ultra", "l20 ultra",
    "x40 ultra", "roomba j7", "roomba i7", "roomba s9", "combo j9", "x1 omni",
    "t20 omni", "t30 pro", "roborock s8", "dreame d9", "xiaomi x10", "xiaomi s10",
    "dyson v15", "dyson v11", "dyson v8", "tineco floor one", "narwal freo"
]

CORE_CSS = r"""
:root {
  --bg: #fafaf9;
  --surface: #ffffff;
  --surface-alt: #f5f5f4;
  --slate: #0f172a;
  --slate-soft: #1e293b;
  --border: #e7e5e4;
  --border-strong: #d6d3d1;
  --text: #1c1917;
  --muted: #57534e;
  --teal: #0d9488;
  --teal-dark: #0f766e;
  --emerald: #16a34a;
  --emerald-dark: #15803d;
  --sky: #0284c7;
  --sky-dark: #0369a1;
  --amber: #d97706;
  --crimson: #dc2626;
}
*, *::before, *::after { box-sizing: border-box; }
html { line-height: 1.55; -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body { margin: 0; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: var(--bg); color: var(--text); -webkit-font-smoothing: antialiased; }
a { color: inherit; text-decoration: none; }
svg { display: inline-block; vertical-align: middle; flex-shrink: 0; }
table { border-collapse: collapse; width: 100%; }
button, input, select { font-family: inherit; }
button { cursor: pointer; border: none; }
h1, h2, h3, p, ul { margin: 0; }
ul { padding: 0; list-style: none; }
input:focus, select:focus { outline: none; border-color: var(--teal); box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.22); }

.font-display { font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -0.025em; }
.font-mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace; }
.shell { max-width: 74rem; margin: 0 auto; padding: 0 1rem; }
.shell-narrow { max-width: 64rem; margin: 0 auto; padding: 0 1rem; }

/* TOPBAR & INFO STRIP */
.top-strip { background: #134e4a; color: #ccfbf1; font-size: 11px; font-weight: 600; text-align: center; padding: 0.35rem 0.75rem; border-bottom: 1px solid #115e59; }
.top-strip strong { color: #ffffff; }
.nav-bar { position: sticky; top: 0; z-index: 50; background: var(--slate); color: #f8fafc; border-bottom: 1px solid #1e293b; }
.nav-in { max-width: 74rem; margin: 0 auto; padding: 0 1rem; height: 4.15rem; display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; }
.logo-link { display: flex; align-items: center; gap: 0.65rem; }
.logo-icon { width: 2.35rem; height: 2.35rem; border-radius: 0.65rem; background: linear-gradient(135deg, var(--teal), var(--sky)); color: #fff; display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 10px rgba(13, 148, 136, 0.35); }
.nav-menu { display: flex; align-items: center; gap: 0.35rem; }
.nav-item { display: none; font-size: 0.8rem; font-weight: 600; color: #cbd5e1; padding: 0.4rem 0.65rem; border-radius: 0.45rem; transition: all 0.15s; }
.nav-item:hover { background: var(--slate-soft); color: #fff; }
.nav-date { display: none; font-size: 11px; font-family: 'JetBrains Mono', monospace; background: var(--slate-soft); border: 1px solid #334155; padding: 0.25rem 0.6rem; border-radius: 999px; color: #99f6e4; }
.nav-cta { font-size: 0.75rem; font-weight: 700; background: var(--teal); color: #fff; padding: 0.48rem 0.85rem; border-radius: 0.45rem; }
.nav-cta:hover { background: var(--teal-dark); }

/* HERO LAB & CONFIGURATORE */
.lab-hero { background: radial-gradient(circle at 82% 18%, #134e4a 0%, var(--slate) 64%); color: #fff; padding: 2.35rem 0 2.25rem; border-bottom: 3px solid var(--teal); }
.sub-hero { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1.75rem 0; }
.config-box { background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.16); border-radius: 0.9rem; padding: 1.15rem; margin-top: 1.35rem; }
.config-grid { display: grid; grid-template-columns: 1fr; gap: 0.65rem; }
.cfg-select { width: 100%; padding: 0.85rem 0.95rem; border-radius: 0.55rem; background: #fff; border: 2px solid transparent; color: var(--text); font-size: 0.9rem; font-weight: 700; }
.search-field { width: 100%; padding: 0.82rem 1rem; border-radius: 0.55rem; background: rgba(15, 23, 42, 0.75); border: 1px solid #334155; color: #f8fafc; font-size: 0.88rem; font-weight: 500; }
.search-field::placeholder { color: #94a3b8; }

/* SUB-NAVIGATION TABS */
.v-tabs { display: flex; gap: 0.45rem; overflow-x: auto; white-space: nowrap; margin-top: 1.15rem; padding-top: 0.95rem; border-top: 1px solid var(--border); }
.v-tab { font-size: 0.76rem; font-weight: 700; padding: 0.42rem 0.85rem; border-radius: 0.5rem; border: 1px solid var(--border-strong); background: var(--surface-alt); color: var(--muted); transition: all 0.15s; }
.v-tab:hover { border-color: var(--teal); color: var(--teal-dark); background: #fff; }
.v-tab-active { background: var(--teal-dark) !important; color: #fff !important; border-color: var(--teal-dark) !important; }

/* SURFACES & PANELS */
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 0.9rem; box-shadow: 0 1px 3px rgba(28, 25, 23, 0.04); }
.panel-accent { border-top: 4px solid var(--teal); overflow: hidden; }
.panel-danger { border-top: 4px solid var(--crimson); overflow: hidden; }
.panel-hdr { padding: 1.5rem; background: var(--surface); border-bottom: 1px solid var(--border); }
.panel-cnt { padding: 1.5rem; }
.tile-soft { background: var(--surface-alt); border: 1px solid var(--border); border-radius: 0.65rem; padding: 1rem; }
.tile-teal { background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 0.65rem; padding: 1rem; }
.tile-alert { background: #fef2f2; border: 1px solid #fecaca; border-left: 5px solid var(--crimson); border-radius: 0.65rem; padding: 1rem 1.15rem; }
.tile-warn { background: #fffbeb; border: 1px solid #fde68a; border-radius: 0.65rem; padding: 1rem; }
.cad-box { background: var(--slate); border: 1px solid #1e293b; border-radius: 0.8rem; padding: 1.1rem; color: #fff; margin-bottom: 1.5rem; }
.verify-banner { background: linear-gradient(135deg, #f0fdfa 0%, #ecfdf5 100%); border: 1px solid #5eead4; border-left: 5px solid var(--teal); border-radius: 0.75rem; padding: 1.1rem 1.25rem; margin-bottom: 1.25rem; }
.refurb-card { background: linear-gradient(135deg, #0f172a 0%, #134e4a 100%); color: #f8fafc; border: 1px solid #115e59; border-left: 4px solid #5eead4; border-radius: 0.75rem; padding: 1.1rem; }

/* TAGS & CHIPS */
.tag { display: inline-flex; align-items: center; gap: 0.35rem; font-size: 11px; font-weight: 700; padding: 0.25rem 0.65rem; border-radius: 999px; border: 1px solid var(--border); background: var(--surface-alt); color: var(--text); }
.tag-teal { background: #ccfbf1; border-color: #5eead4; color: #115e59; font-family: 'JetBrains Mono', monospace; }
.tag-sky { background: #e0f2fe; border-color: #7dd3fc; color: #075985; font-family: 'JetBrains Mono', monospace; }
.tag-red { background: var(--crimson); border-color: var(--crimson); color: #fff; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; }
.tag-red-light { background: #fee2e2; border-color: #fca5a5; color: #991b1b; }
.tag-mint { background: rgba(13, 148, 136, 0.2); border-color: rgba(94, 234, 212, 0.45); color: #5eead4; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; }

/* GRIDS */
.cols-2 { display: grid; grid-template-columns: 1fr; gap: 0.85rem; }
.cols-3 { display: grid; grid-template-columns: 1fr; gap: 1rem; }
.cols-4 { display: grid; grid-template-columns: 1fr; gap: 0.85rem; }
.dash-grid { display: grid; grid-template-columns: 1fr; gap: 1.5rem; }

/* BUTTONS */
.cta-amz { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: #f59e0b; color: #0f172a; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.55rem; transition: all 0.15s; box-shadow: 0 2px 6px rgba(245, 158, 11, 0.25); }
.cta-amz:hover { background: #d97706; transform: translateY(-1px); }
.cta-eby { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: var(--sky); color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.55rem; transition: all 0.15s; }
.cta-eby:hover { background: var(--sky-dark); transform: translateY(-1px); }
.cta-awin { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: var(--emerald); color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.55rem; transition: all 0.15s; box-shadow: 0 2px 6px rgba(22, 163, 74, 0.22); }
.cta-awin:hover { background: var(--emerald-dark); transform: translateY(-1px); }
.cta-teal { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: var(--teal); color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.55rem; transition: all 0.15s; }
.cta-teal:hover { background: var(--teal-dark); }
.cta-slate { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: var(--slate); color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.55rem; transition: all 0.15s; }
.cta-slate:hover { background: #1e293b; }
.pill-btn { font-size: 11px; font-weight: 700; background: #fff; color: var(--text); border: 1px solid var(--border-strong); padding: 0.35rem 0.7rem; border-radius: 0.45rem; transition: all 0.15s; }
.pill-btn:hover { background: var(--surface-alt); border-color: var(--text); }
.pill-active { background: var(--teal-dark) !important; color: #fff !important; border-color: var(--teal-dark) !important; }
.pill-dark { font-size: 11px; font-weight: 600; background: rgba(255,255,255,0.08); color: #e2e8f0; border: 1px solid rgba(255,255,255,0.16); padding: 0.3rem 0.65rem; border-radius: 0.45rem; transition: all 0.15s; }
.pill-dark:hover { background: var(--teal); border-color: var(--teal); color: #fff; }

/* TABLES */
.data-box { border: 1px solid var(--border); border-radius: 0.8rem; overflow: hidden; background: #fff; margin-bottom: 1.5rem; }
.data-hdr { background: var(--surface-alt); padding: 0.8rem 1.1rem; border-bottom: 1px solid var(--border); display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; }
.data-tbl th { background: var(--surface-alt); padding: 0.7rem 1rem; font-size: 0.75rem; font-weight: 700; color: var(--muted); text-align: left; border-bottom: 1px solid var(--border); }
.data-tbl td { padding: 0.75rem 1rem; font-size: 0.825rem; border-top: 1px solid var(--border); vertical-align: middle; }
.data-tbl tr:hover td { background: #fafaf9; }

/* CARDS & QUICK TILES */
.cat-tile { display: flex; align-items: center; gap: 0.85rem; background: #fff; border: 1px solid var(--border); border-radius: 0.8rem; padding: 1rem; transition: all 0.15s; }
.cat-tile:hover { border-color: var(--teal); transform: translateY(-2px); box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06); }
.cat-ico { width: 2.65rem; height: 2.65rem; border-radius: 0.65rem; background: #f0fdfa; color: var(--teal-dark); display: flex; align-items: center; justify-content: center; flex-shrink: 0; border: 1px solid #99f6e4; }

.v-card { display: flex; flex-direction: column; justify-content: space-between; background: #fff; padding: 1.2rem; border-radius: 0.8rem; border: 1px solid var(--border); border-top: 3px solid var(--teal); transition: all 0.15s; }
.v-card:hover { border-color: var(--teal); box-shadow: 0 10px 22px rgba(13, 148, 136, 0.09); transform: translateY(-2px); }
.v-card[data-cat="scope-elettriche"] { border-top-color: var(--sky); }
.v-card[data-cat="lavapavimenti"] { border-top-color: var(--amber); }

.mob-dock { position: fixed; bottom: 0; left: 0; right: 0; z-index: 40; background: var(--slate); border-top: 2px solid var(--teal); padding: 0.6rem 0.75rem; box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.25); }
.cookie-bar { position: fixed; bottom: 4.1rem; left: 0.75rem; right: 0.75rem; z-index: 45; max-width: 54rem; margin: 0 auto; background: #0f172a; color: #e2e8f0; border: 1px solid #334155; border-left: 4px solid var(--teal); border-radius: 0.65rem; padding: 0.75rem 1rem; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem; font-size: 0.76rem; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35); }
.site-footer { background: var(--slate); color: #94a3b8; border-top: 3px solid var(--teal); margin-top: 4rem; padding: 2.75rem 0 4.75rem; }
.site-footer a:hover { color: #fff; }
.hidden { display: none !important; }
.bg-verify-active { background: #0d9488 !important; color: #fff !important; border-color: #0d9488 !important; }
.box-checked { background: #ccfbf1 !important; border-color: #0d9488 !important; }

/* MOBILE STACKING FOR TABLES */
@media (max-width: 639px) {
  .mob-stack thead { display: none; }
  .mob-stack, .mob-stack tbody, .mob-stack tr, .mob-stack td { display: block; width: 100%; }
  .mob-stack tr { padding: 0.85rem 1rem; border-top: 1px solid var(--border); }
  .mob-stack td { border: none; padding: 0.25rem 0; text-align: left !important; }
  .mob-stack td[data-lbl]::before { content: attr(data-lbl) ": "; font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
}

@media (min-width: 640px) {
  .shell, .shell-narrow { padding: 0 1.5rem; }
  .nav-item { display: inline-block; }
  .panel-hdr, .panel-cnt { padding: 1.75rem; }
  .config-grid { grid-template-columns: 1fr 1.35fr auto; }
  .cols-2 { grid-template-columns: repeat(2, 1fr); }
  .cols-3 { grid-template-columns: repeat(3, 1fr); }
  .cols-4 { grid-template-columns: repeat(2, 1fr); }
  .mob-dock { display: none; }
  .cookie-bar { bottom: 1rem; }
  .site-footer { padding-bottom: 2.75rem; }
}
@media (min-width: 960px) {
  .nav-date { display: inline-flex; }
  .cols-4 { grid-template-columns: repeat(4, 1fr); }
  .dash-grid { grid-template-columns: 1.65fr 1fr; align-items: start; }
  .sticky-side { position: sticky; top: 5.15rem; }
}
@media print {
  .top-strip, .nav-bar, .v-tabs, .mob-dock, .cookie-bar, .site-footer, .no-print { display: none !important; }
  body { background: #fff; }
  .dash-grid { display: block; }
  .panel, .data-box, .verify-banner { box-shadow: none; break-inside: avoid; }
}
"""

STORE_CSS = r"""
/* TABELLA MULTI-STORE + KIT MANUTENZIONE */
.store-box { background: var(--surface); border: 2px solid var(--border-strong); border-radius: 0.75rem; margin-bottom: 1.35rem; overflow: hidden; }
.store-hdr { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.5rem; padding: 0.85rem 1.1rem; background: var(--surface-alt); border-bottom: 1px solid var(--border); }
.store-tbl { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.store-tbl th { text-align: left; font-size: 11px; text-transform: uppercase; color: var(--muted); padding: 0.6rem 1.1rem; }
.store-tbl td { padding: 0.75rem 1.1rem; border-top: 1px solid var(--border); vertical-align: middle; }
.store-badge { display: inline-block; font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; background: #dcfce7; color: #166534; border: 1px solid #86efac; }
.store-btn { white-space: nowrap; min-width: 11rem; padding: 0.7rem 1rem; font-size: 0.85rem; }
.kit-box { border: 2px solid #f59e0b; background: linear-gradient(135deg, #fffbeb 0%, #ffffff 70%); border-radius: 0.75rem; padding: 1.35rem; margin-bottom: 1.35rem; box-shadow: 0 4px 14px rgba(245, 158, 11, 0.14); }
.kit-list { display: grid; grid-template-columns: 1fr; gap: 0.5rem; margin: 0.85rem 0 1.1rem; padding: 0; list-style: none; }
.kit-list li { background: #fff; border: 1px solid var(--border); border-radius: 0.5rem; padding: 0.55rem 0.8rem; font-size: 0.82rem; font-weight: 600; }
.kit-list li a { color: inherit; }
@media (min-width: 640px) { .kit-list { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 639px) {
  .store-tbl thead { display: none; }
  .store-tbl, .store-tbl tbody, .store-tbl tr, .store-tbl td { display: block; width: 100%; }
  .store-tbl tr { padding: 0.85rem 1rem; border-top: 1px solid var(--border); }
  .store-tbl td { border: none; padding: 0.25rem 0; }
  .store-btn { width: 100%; }
}
"""
CORE_CSS += STORE_CSS

EXTRA_CSS = r"""
/* UX MODERNA: ricerca istantanea, griglia marche, tabelle mobile senza scroll orizzontale */
body { font-size: 16px; line-height: 1.6; }
input, select, textarea { font-size: 16px; }
img, svg { max-width: 100%; height: auto; }
.panel, .v-card, .data-box, .store-box, .cat-tile { box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04); }
.panel, .v-card, .data-box, .store-box, .kit-box { border-radius: 1rem; }
.data-tbl th, .data-tbl td, .store-tbl td, .store-tbl th { overflow-wrap: anywhere; }
.kit-box { border-width: 2px; position: relative; }
.kit-box::before { content: "KIT MANUTENZIONE"; position: absolute; top: -0.65rem; left: 1rem; background: #f59e0b; color: #0f172a; font-size: 10px; font-weight: 800; letter-spacing: 0.06em; padding: 2px 9px; border-radius: 999px; }
.store-badge { white-space: nowrap; }
.sg-box { margin-top: 0.5rem; background: #fff; border: 1px solid var(--border); border-radius: 0.75rem; box-shadow: 0 10px 28px rgba(15, 23, 42, 0.22); overflow: hidden; color: var(--text); }
.sg-item { display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; padding: 0.7rem 0.95rem; border-top: 1px solid var(--border); font-size: 0.86rem; }
.sg-item:first-child { border-top: none; }
.sg-item:hover, .sg-item:focus { background: var(--surface-alt); }
.sg-oem { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 0.72rem; color: var(--muted); text-align: right; }
.sg-empty { padding: 0.8rem 0.95rem; font-size: 0.84rem; color: var(--muted); }
.brand-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.6rem; }
.brand-chip { display: flex; justify-content: space-between; align-items: center; gap: 0.4rem; background: #fff; border: 1px solid var(--border); border-radius: 0.75rem; padding: 0.75rem 0.9rem; font-weight: 700; font-size: 0.86rem; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05); transition: all 0.15s; }
.brand-chip:hover { border-color: var(--text); transform: translateY(-1px); box-shadow: 0 6px 16px rgba(15, 23, 42, 0.09); }
.brand-chip span { font-size: 11px; color: var(--muted); font-weight: 600; }
@media (min-width: 640px) { .brand-grid { grid-template-columns: repeat(3, 1fr); } }
@media (min-width: 960px) { .brand-grid { grid-template-columns: repeat(4, 1fr); } }
@media (max-width: 639px) {
  h1.font-display { font-size: 1.6rem !important; }
  .data-tbl:not(.mob-stack) tr:has(> th + td) { display: block; padding: 0.7rem 1rem; border-top: 1px solid var(--border); }
  .data-tbl:not(.mob-stack) tr:has(> th + td) > th, .data-tbl:not(.mob-stack) tr:has(> th + td) > td { display: block; width: 100% !important; border: none; padding: 0.15rem 0; background: transparent; }
  .data-hdr { flex-wrap: wrap; }
  main.shell, .shell { overflow-x: clip; }
}
"""
CORE_CSS += EXTRA_CSS

AFFILIATE_DISCLAIMER = "In qualità di Affiliato Amazon, ricevo un guadagno dagli acquisti idonei. Partecipo inoltre ai programmi eBay Partner Network e Awin (commissioni senza costi aggiuntivi per l'utente)."
MESI_IT = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]

CRO_CSS = """
html { scroll-behavior: smooth; }
.aff-note { font-size: 0.72rem; color: var(--muted); line-height: 1.5; margin-top: 0.7rem; }
.cmp-bar { display: none; }
@media (max-width: 767px) {
  .cmp-bar { display: flex; align-items: center; gap: 0.5rem; position: fixed; left: 0; right: 0; bottom: 0; z-index: 45; padding: 0.6rem 0.75rem calc(0.6rem + env(safe-area-inset-bottom)); background: #0f172a; border-top: 3px solid #facc15; box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.3); }
  .cmp-bar.closed { display: none; }
  .cmp-go { flex: 1; text-align: center; background: #facc15; color: #0f172a !important; font-weight: 800; font-size: 0.98rem; padding: 0.8rem 0.75rem; border-radius: 10px; text-decoration: none; }
  .cmp-x { flex: none; width: 2.75rem; height: 2.75rem; border: 1px solid #475569; border-radius: 10px; background: transparent; color: #f8fafc; font-size: 1.5rem; line-height: 1; cursor: pointer; }
  body.has-cmp { padding-bottom: 4.6rem; }
}
@media print { .cmp-bar { display: none !important; } }
"""
CORE_CSS += CRO_CSS
# === CHARACTER_UI_UPGRADE_START ===
CHARACTER_UI_CSS = '\n/* Restyling Casa Smart — RicambiRobot Check (Zero Stress) */\n:root {\n  --bg-calm: #F7FAF9;\n  --surface: #FFFFFF;\n  --ink: #18181B;\n  --muted: #52525B;\n  --accent: #0D9488;\n  --accent-deep: #0F766E;\n  --border-soft: rgba(15, 23, 42, 0.08);\n}\nhtml { scroll-behavior: smooth; }\nbody {\n  background-color: var(--bg-calm) !important;\n  color: var(--ink) !important;\n  -webkit-font-smoothing: antialiased;\n  text-rendering: optimizeLegibility;\n}\nh1, h2, h3 { letter-spacing: -0.025em; color: var(--ink); }\n.model-card, .data-box, .card, article {\n  background: var(--surface);\n  border: 1px solid var(--border-soft) !important;\n  border-radius: 20px !important;\n  box-shadow: 0 2px 12px rgba(15, 23, 42, 0.03), 0 1px 2px rgba(15, 23, 42, 0.04) !important;\n  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, border-color 0.2s ease !important;\n}\n.model-card:hover {\n  transform: translateY(-3px);\n  box-shadow: 0 14px 30px rgba(13, 148, 136, 0.10) !important;\n  border-color: rgba(13, 148, 136, 0.35) !important;\n}\n.data-hdr {\n  background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%) !important;\n  border-bottom: 1px solid var(--border-soft) !important;\n  border-top-left-radius: 19px;\n  border-top-right-radius: 19px;\n}\n.pill-btn, .cta-slate, .cat-btn {\n  border-radius: 9999px !important;\n  font-weight: 600 !important;\n  transition: transform 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease !important;\n}\n.cta-slate {\n  background: linear-gradient(135deg, #0F766E 0%, #0D9488 100%) !important;\n  color: #FFFFFF !important;\n  box-shadow: 0 4px 14px rgba(13, 148, 136, 0.25) !important;\n}\n.cta-slate:hover {\n  transform: translateY(-1px);\n  box-shadow: 0 8px 20px rgba(13, 148, 136, 0.34) !important;\n}\ninput[type="search"], input[type="text"], select {\n  border-radius: 14px !important;\n  border: 1px solid rgba(15, 23, 42, 0.14) !important;\n  background: #FFFFFF !important;\n  transition: border-color 0.15s ease, box-shadow 0.15s ease !important;\n}\ninput[type="search"]:focus, input[type="text"]:focus, select:focus {\n  outline: none !important;\n  border-color: #0D9488 !important;\n  box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.14) !important;\n}\n'
CORE_CSS += CHARACTER_UI_CSS
# === CHARACTER_UI_UPGRADE_END ===


def verified_label():
    d = datetime.now()
    return f"{MESI_IT[d.month - 1]} {d.year}"


def clean_query(text):
    """Query store pulita: niente parentesi (e relativo contenuto) né caratteri speciali; '/' solo nelle misure gomme (205/55)."""
    s = re.sub(r"\([^)]*\)", " ", str(text))
    s = re.sub(r"(?<!\d)/|/(?!\d)", " ", s)
    s = re.sub(r"[^\w\s/.+-]", " ", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def qp(query):
    return urllib.parse.quote_plus(clean_query(query))



def clean_aff_url(u):
    """Restituisce solo URL https:// puliti (niente parentesi Markdown, spazi o schemi diversi)."""
    if not u or not u.startswith("https://"):
        return ""
    if any(ch in u for ch in "[]() \n\t\"'<>"):
        return ""
    return u


def amazon_search_url(query):
    return "https" + f"://www.amazon.it/s?k={qp(query)}&tag={AMAZON_TAG}"


def ebay_search_url(query, customid):
    return ("https" + f"://www.ebay.it/sch/i.html?_nkw={qp(query)}"
            f"&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={customid}&toolid=10001&mkevt=1")


def awin_merchant_link(m, query, clickref):
    if m.get("search_url"):
        return clean_aff_url(build_awin_search(str(m["mid"]).strip(), m["search_url"], query, clickref))
    return clean_aff_url(build_awin_deeplink(str(m["mid"]).strip(), m["url"], clickref))


def _aff_btn(url, css, label):
    return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="nofollow sponsored noopener" class="{css} store-btn">{label} &rarr;</a>'


def get_store_table(item_id, title, amz_url, eby_url, queries_by_cat, suffix=""):
    """Tabella 'Dove acquistare al miglior prezzo': Amazon, eBay + merchant Awin con attivo=true e MID compilato."""
    rows = []
    amz_url, eby_url = clean_aff_url(amz_url), clean_aff_url(eby_url)
    if AMAZON_ENABLED and amz_url:
        rows.append(("Amazon.it", '<span class="store-badge">Consegna rapida Prime</span>', _aff_btn(amz_url, "cta-amz", "Vedi su Amazon")))
    if EBAY_ENABLED and eby_url:
        rows.append(("eBay.it", '<span class="store-badge" style="background:#dbeafe;color:#1e40af;border-color:#93c5fd">Miglior prezzo e compatibili</span>', _aff_btn(eby_url, "cta-eby", "Vedi su eBay")))
    tag_s = f"-{suffix}" if suffix else ""
    for m in awin_active_merchants(list(queries_by_cat.keys())):
        q = queries_by_cat[m["categoria"]]
        link = awin_merchant_link(m, q, f"{item_id}-tbl-{m['id']}{tag_s}")
        if link:
            badge = html.escape(m.get("badge") or "Negozio partner")
            rows.append((html.escape(m.get("nome", m["id"])), f'<span class="store-badge" style="background:#ecfdf5">{badge}</span>', _aff_btn(link, "cta-awin", f"Vedi su {html.escape(m.get('nome', m['id']))}")))
    if not rows:
        return ""
    body = "".join(f'<tr><td data-lbl="Negozio" style="font-weight:800">{n}</td><td data-lbl="Vantaggio">{b}</td><td style="text-align:right">{btn}</td></tr>' for n, b, btn in rows)
    return f'''<div id="tabella-store" class="store-box"><div class="store-hdr"><strong class="font-display" style="font-size:1rem">Dove acquistare al miglior prezzo</strong><span style="font-size:0.78rem;color:var(--muted)">{html.escape(title)}</span></div>
    <table class="store-tbl"><thead><tr><th>Negozio</th><th>Vantaggio</th><th></th></tr></thead><tbody>{body}</tbody></table><p class="aff-note">{AFFILIATE_DISCLAIMER}</p></div>'''


def get_kit_box(item_id, v_name, kit_query, components, suffix=""):
    """Box 'Kit Manutenzione Completa Consigliato' con pulsanti Amazon / eBay per il kit completo."""
    tag_s = f"-{suffix}" if suffix else ""
    amz = clean_aff_url(amazon_search_url(kit_query)) if AMAZON_ENABLED else ""
    eby = clean_aff_url(ebay_search_url(kit_query, f"{item_id}-kitfull{tag_s}")) if EBAY_ENABLED else ""
    if not (amz or eby):
        return ""
    chips = "".join(
        f'<li><a href="{html.escape(clean_aff_url(amazon_search_url(q)), quote=True)}" target="_blank" rel="nofollow sponsored noopener">&#10003; {html.escape(lbl)}</a></li>'
        for lbl, q in components if clean_aff_url(amazon_search_url(q))
    )
    btns = (_aff_btn(amz, "cta-amz", "Acquista il kit completo su Amazon") if amz else "") + (_aff_btn(eby, "cta-eby", "Acquista il kit completo su eBay") if eby else "")
    return f'''<div class="kit-box no-print"><span class="tag tag-green">RISPARMIA ACQUISTANDO TUTTO INSIEME</span>
    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-top:0.5rem">Kit Manutenzione Completa Consigliato per {html.escape(v_name)}</h2>
    <p style="font-size:0.84rem;color:var(--muted);margin-top:0.3rem">I ricambi che si sostituiscono più spesso su questo modello, da acquistare in un unico ordine:</p>
    <ul class="kit-list">{chips}</ul>
    <div class="cols-2">{btns}</div></div>'''


def get_model_kit_box(item, suffix=""):
    d_name = format_device_name(item)
    if is_stick_vacuum(item):
        comps = [("Rullo spazzola motorizzato", f"rullo spazzola ricambio {d_name}"), ("Filtro HEPA post-motore", f"filtro hepa {d_name}"), ("Filtro pre-motore lavabile", f"filtro pre motore {d_name}"), ("Panni / rulli in microfibra", f"rulli microfibra panni {d_name}")]
        kit_q = f"kit ricambi rullo filtri hepa microfibra {d_name}"
    else:
        comps = [("Spazzola centrale", f"spazzola centrale {d_name}"), ("Spazzole laterali (set)", f"spazzole laterali {d_name}"), ("Filtri HEPA", f"filtri hepa {d_name}"), ("Panni in microfibra", f"panni mocio microfibra {d_name}")]
        kit_q = f"kit manutenzione spazzola centrale laterali filtri hepa panni {d_name}"
    return get_kit_box(item["id"], d_name, kit_q, comps, suffix)


def get_model_store_table(item, amz_url, eby_url, title=None, query=None, suffix=""):
    d_name = format_device_name(item)
    q = query or f"kit ricambi {d_name} spazzole filtri"
    return get_store_table(item["id"], title or f"Kit ricambi per {d_name}", amz_url, eby_url, {"ricambi": q}, suffix)

COMMON_JS = """
<script>
function copyCodeText(code, btnId) {
    var btn = document.getElementById(btnId);
    function done() {
        if (!btn) return;
        var orig = btn.getAttribute('data-orig') || btn.innerHTML;
        btn.setAttribute('data-orig', orig);
        btn.innerHTML = 'Copiato OK';
        btn.classList.add('bg-verify-active');
        setTimeout(function() { btn.innerHTML = orig; btn.classList.remove('bg-verify-active'); }, 1800);
    }
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(code).then(done).catch(function() { fallbackCopy(code, done); });
    } else { fallbackCopy(code, done); }
}
function fallbackCopy(text, cb) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.left = '-9999px';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); cb(); } catch (e) {}
    document.body.removeChild(ta);
}
function togglePreCheck(el) {
    if (!el) return;
    var badge = el.querySelector('.chk-state');
    var on = el.getAttribute('data-checked') === '1';
    el.setAttribute('data-checked', on ? '0' : '1');
    el.classList.toggle('box-checked', !on);
    if (badge) badge.textContent = on ? 'Tocca per confermare' : 'Verificato OK';
}
function goCompare(e) {
    var t = document.getElementById('tabella-store');
    if (!t) return true;
    if (e && e.preventDefault) e.preventDefault();
    t.scrollIntoView({behavior: 'smooth', block: 'start'});
    return false;
}
function closeCmpBar() {
    var b = document.getElementById('cmpBar');
    if (b) b.classList.add('closed');
    document.body.classList.remove('has-cmp');
}
function dismissCookieBar() {
    var bar = document.getElementById('gdprBanner');
    if (bar) bar.classList.add('hidden');
    try { localStorage.setItem('rrc_gdpr_ok', '1'); } catch (e) {}
}
(function() {
    try {
        if (localStorage.getItem('rrc_gdpr_ok') === '1') {
            var bar = document.getElementById('gdprBanner');
            if (bar) bar.classList.add('hidden');
        }
    } catch (e) {}
})();
</script>
"""


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def clean_search_term(text):
    return str(text).split("/")[0].split("(")[0].strip()


def pick_first(raw, keys, default=""):
    for k in keys:
        val = raw.get(k)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return default


def normalize_robot_item(raw):
    """Adatta qualsiasi schema storico di database.json ai campi v4.6 senza mai andare in errore."""
    item = dict(raw)
    item["marca"] = pick_first(item, ["marca", "brand", "produttore"], "Robot")
    item["modello"] = pick_first(item, ["modello", "model", "nome"], "Modello Standard")
    if not item.get("id"):
        item["id"] = slugify(f"{item['marca']}-{item['modello']}")
    item["categoria"] = pick_first(item, ["categoria", "category", "tipo"], "Robot Aspirapolvere e Lavapavimenti")
    item["codice_oem"] = pick_first(item, ["codice_oem", "codice_modello", "oem", "sigla"], "Verificare targhetta base")
    item["spazzola_principale"] = pick_first(
        item,
        ["spazzola_principale", "spazzole", "rullo_centrale", "spazzola_centrale"],
        "Rullo centrale in gomma anti-groviglio + 2 spazzole laterali"
    )
    item["filtro_hepa"] = pick_first(
        item,
        ["filtro_hepa", "filtri", "filtro", "classe_filtro"],
        "Filtro HEPA lavabile classe E11/H13 ad alta ritenzione"
    )
    item["sacchetti_panni"] = pick_first(
        item,
        ["sacchetti_panni", "sacchetti", "panni", "accessori_base"],
        "Panni in microfibra lavabili + sacchetti polvere base autosvuotante"
    )
    item["batteria_specifiche"] = pick_first(
        item,
        ["batteria_specifiche", "batteria", "codice_batteria", "pacco_batteria"],
        "14.4V 5200mAh Li-Ion (Connettore 4 pin)"
    )
    item["avviso_compatibilita"] = pick_first(
        item,
        ["avviso_compatibilita", "avviso", "nota_compatibilita", "attenzione"],
        "Controlla la sigla esatta sull'etichetta sotto il robot o nella scocca: versioni Pro, Max e Ultra usano sacchetti e panni differenti."
    )
    item["fascia_prezzo_kit"] = pick_first(item, ["fascia_prezzo_kit", "prezzo_kit", "fascia_prezzo"], "€18 - €34")
    item["fascia_prezzo_batteria"] = pick_first(item, ["fascia_prezzo_batteria", "prezzo_batteria"], "€32 - €58")
    return item


def format_device_name(item):
    brand = item["marca"].split("/")[0].strip()
    mod = re.sub(r"\([^)]*\)", "", item["modello"]).strip()
    if mod.lower().startswith(brand.lower()):
        return mod
    return f"{brand} {mod}".strip()


def sanitize_prose(text):
    if not text:
        return ""
    s = str(text)
    s = re.sub(r"\(\(([^()]+)\)\)", r"(\1)", s)
    s = s.replace(" / ", ", ")
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def is_stick_vacuum(item):
    c = (item.get("categoria", "") + " " + item.get("modello", "")).lower()
    return any(k in c for k in ["scopa", "senza fili", "cordless", "dyson", "tineco", "bissell", "lavapavimenti"])


def extract_batt_short(batt_str):
    raw = re.sub(r"\([^)]*\)", "", str(batt_str)).strip()
    return raw.split("/")[0].strip() if raw else "14.4V 5200mAh Li-Ion"


def extract_mah_value(batt_str):
    m = re.search(r"(\d{4,5})\s*mAh", str(batt_str), re.IGNORECASE)
    return int(m.group(1)) if m else 5200


def extract_volt_value(batt_str):
    m = re.search(r"(\d{2}(?:[.,]\d)?)\s*V", str(batt_str), re.IGNORECASE)
    return m.group(1).replace(",", ".") if m else "14.4"


def extract_batt_group_slug(batt_str):
    v = extract_volt_value(batt_str)
    mah = extract_mah_value(batt_str)
    label = f"{v}V {mah}mAh"
    return slugify(label), label


def parse_price_range(price_str):
    nums = re.findall(r"\d+(?:[.,]\d+)?", str(price_str))
    if len(nums) >= 2:
        low, high = float(nums[0].replace(",", ".")), float(nums[1].replace(",", "."))
        return f"{min(low, high):.2f}", f"{max(low, high):.2f}"
    if len(nums) == 1:
        val = float(nums[0].replace(",", "."))
        return f"{val:.2f}", f"{val:.2f}"
    return "18.00", "45.00"


def get_cat_group(categoria):
    c = categoria.lower()
    if "scopa" in c or "senza fili" in c or "cordless" in c:
        return "scope-elettriche"
    if "lavapavimenti" in c and "robot" not in c:
        return "lavapavimenti"
    if "autosvuotante" in c or "ultra" in c or "omni" in c:
        return "robot-autosvuotanti"
    return "robot-aspirapolvere"


def build_awin_deeplink(mid, dest_url, clickref):
    if not (AWIN_PUBLISHER_ID and mid and dest_url):
        return ""
    encoded_dest = urllib.parse.quote(dest_url, safe="")
    clean_ref = urllib.parse.quote(str(clickref)[:45], safe="")
    awin_host = "https" + "://www.awin1.com/cread.php"
    return (
        f"{awin_host}?awinmid={mid}"
        f"&awinaffid={AWIN_PUBLISHER_ID}&clickref={clean_ref}&ued={encoded_dest}"
    )


def build_awin_search(mid, search_template, query_str, clickref):
    if not (mid and search_template):
        return ""
    dest = search_template.format(query=qp(query_str))
    return build_awin_deeplink(mid, dest, clickref)


CATEGORIES_META = {
    "robot-autosvuotanti": {"name": "Ricambi per Robot Aspirapolvere con Base Autosvuotante (Ultra / Omni)", "short": "Base Autosvuotante", "desc": "Sacchetti polvere multistrato, panni rotanti o vibranti, spazzole in gomma e filtri HEPA per Roborock Ultra, Dreame L10s/L20/X40, Ecovacs Omni e Roomba Plus."},
    "robot-aspirapolvere": {"name": "Ricambi e Batterie per Robot Aspirapolvere e Lavapavimenti", "short": "Robot Aspirapolvere", "desc": "Kit manutenzione completi, filtri HEPA E11/H13, spazzole laterali e batterie Li-Ion 14.4V ad alta capacità per Xiaomi, Roborock, Roomba e Ecovacs."},
    "scope-elettriche": {"name": "Filtri HEPA, Rulli e Batterie per Scope Elettriche Senza Fili", "short": "Scope Senza Fili", "desc": "Filtri lavabili post-motore, rulli morbide per parquet e pacchi batteria ad alta autonomia per Dyson V8/V10/V11/V15, Dreame e Rowenta."},
    "lavapavimenti": {"name": "Rulli in Microfibra, Filtri e Soluzioni per Lavapavimenti", "short": "Lavapavimenti", "desc": "Rulli spazzola assorbenti, filtri HEPA asciutti e detergenti non schiumogeni compatibili con Tineco Floor One, Bissell CrossWave e Dreame H12/H14."}
}

PROBLEM_HUBS = {
    "errore-spazzola-principale-bloccata": {"title": "Errore Spazzola Principale Bloccata o Capelli Aggrovigliati: Ricambi e Soluzioni", "short": "Spazzola Bloccata", "desc": "Quando sostituire il rullo centrale in gomma o setole, pulizia dei cuscinetti terminali e scelta dei ricambi anti-groviglio."},
    "robot-non-torna-base-batteria-scarica": {"title": "Robot Non Torna alla Base o Batteria Dura Poco: Tabella Pacchi Li-Ion mAh", "short": "Batteria & Ricarica", "desc": "Come riconoscere il degrado delle celle Li-Ion 14.4V, verificare il connettore a 4 pin e scegliere una batteria da 5200 mAh o 6400 mAh."},
    "calo-aspirazione-filtro-hepa-intasato": {"title": "Calo di Aspirazione e Errore Filtro Intasato: Frequenza Cambio HEPA E11/H13", "short": "Filtri HEPA", "desc": "Perché lavare troppo spesso il filtro HEPA riduce la portata d'aria e ogni quante ore di lavoro va sostituito per proteggere il motore."},
    "sacchetti-base-autosvuotante-panni-lavaggio": {"title": "Sacchetti Base Autosvuotante e Panni in Microfibra: Compatibilità per Serie", "short": "Sacchetti & Panni", "desc": "Differenze tra collari dei sacchetti polvere, panni sonici VibraRise e moci rotanti magnetici per evitare perdite d'acqua o polvere."}
}


def get_problem_hub_for_item(item):
    if is_stick_vacuum(item):
        return "calo-aspirazione-filtro-hepa-intasato"
    c = (item.get("categoria", "") + " " + item.get("sacchetti_panni", "")).lower()
    if "sacchett" in c or "omni" in c or "ultra" in c:
        return "sacchetti-base-autosvuotante-panni-lavaggio"
    return "errore-spazzola-principale-bloccata"


def get_device_nav_tabs(item, active_tab="scheda"):
    vid = item["id"]
    tabs = [
        ("scheda", f"/modello/{vid}/", "Scheda Completa & Kit"),
        ("kit", f"/kit-ricambi/{vid}/", "Spazzole, Filtri & Sacchetti"),
        ("batteria", f"/batteria-robot/{vid}/", "Batteria Li-Ion & Autonomia"),
        ("guida", f"/guida/manutenzione-{vid}/", "Guida Manutenzione"),
        ("diagnosi", f"/diagnosi/errori-{vid}/", "Errori & Diagnosi"),
    ]
    links = "".join([
        f'<a href="{url}" class="v-tab {"v-tab-active" if key == active_tab else ""}">{label}</a>'
        for key, url, label in tabs
    ])
    return f'<div class="v-tabs">{links}</div>'


def get_ten_second_verify_box(item):
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    hepa_s = item["filtro_hepa"].split("(")[0].strip()
    sac_s = item["sacchetti_panni"].split("(")[0].strip()
    batt_s = extract_batt_short(item["batteria_specifiche"])

    checks = [
        ("1. Sigla Scocca / OEM", oem_s),
        ("2. Filtro Aria HEPA", hepa_s),
        ("3. Sacchetti & Panni", sac_s),
        ("4. Batteria (Volt & mAh)", batt_s)
    ]

    cells = "".join([
        f'<div style="background:#fff;border:1px solid #99f6e4;border-radius:0.5rem;padding:0.55rem 0.75rem"><span style="font-size:10px;font-weight:800;text-transform:uppercase;color:#115e59;display:block">{html.escape(k)}</span><strong class="font-mono" style="font-size:0.77rem;color:var(--text)">{html.escape(v)}</strong></div>'
        for k, v in checks
    ])
    return f"""<div class="verify-banner">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.4rem;margin-bottom:0.65rem">
            <strong style="font-size:0.82rem;color:#115e59;text-transform:uppercase;letter-spacing:0.03em">Verifica Compatibilità in 10 Secondi &mdash; {html.escape(d_name)}</strong>
            <span class="tag tag-teal" style="font-size:10px">4 CONTROLLI ANTI-ERRORE</span>
        </div>
        <div class="cols-2" style="gap:0.55rem">{cells}</div>
    </div>"""


def get_robot_anatomy_svg(item):
    oem_esc = html.escape(clean_search_term(item["codice_oem"]))
    batt_esc = html.escape(extract_batt_short(item["batteria_specifiche"]))
    hepa_esc = html.escape(item["filtro_hepa"].split("(")[0].strip()[:32])
    stick = is_stick_vacuum(item)

    if stick:
        body = f'<rect x="52" y="42" width="165" height="72" rx="10" fill="#1e293b" stroke="#0d9488" stroke-width="2"/><circle cx="105" cy="78" r="22" fill="#0f172a" stroke="#38bdf8" stroke-width="1.8"/><text x="105" y="81" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8" font-weight="bold">HEPA</text><rect x="142" y="56" width="60" height="44" rx="4" fill="#0f172a" stroke="#f59e0b" stroke-width="1.5"/><text x="172" y="81" text-anchor="middle" fill="#fde68a" font-family="monospace" font-size="8" font-weight="bold">LI-ION</text><rect x="235" y="36" width="165" height="38" rx="6" fill="#1e293b" stroke="#5eead4" stroke-width="1.4"/><text x="317" y="59" text-anchor="middle" fill="#ccfbf1" font-family="monospace" font-size="8.5">{hepa_esc}</text><rect x="235" y="82" width="165" height="38" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.4"/><text x="317" y="105" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8.5">{batt_esc}</text><text x="210" y="146" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9.5">ARCHITETTURA FILTRAZIONE CICLONICA &amp; PACCO BATTERIA</text>'
        sub = "SCHEMA 01 — MODULO FILTRO HEPA & BATTERIA SCOPA ELETTRICA"
    else:
        body = f'<circle cx="132" cy="78" r="46" fill="#1e293b" stroke="#0d9488" stroke-width="2.2"/><rect x="104" y="68" width="56" height="14" rx="3" fill="#0d9488"/><text x="132" y="78" text-anchor="middle" fill="#fff" font-family="monospace" font-size="7.5" font-weight="bold">RULLO</text><circle cx="164" cy="48" r="10" fill="none" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="3 2"/><rect x="110" y="92" width="44" height="14" rx="3" fill="#0f172a" stroke="#5eead4" stroke-width="1.2"/><text x="132" y="102" text-anchor="middle" fill="#99f6e4" font-family="monospace" font-size="7">PANNI/HEPA</text><rect x="225" y="34" width="175" height="36" rx="6" fill="#1e293b" stroke="#5eead4" stroke-width="1.5"/><text x="312" y="56" text-anchor="middle" fill="#ccfbf1" font-family="monospace" font-size="8.5">Filtro: {hepa_esc}</text><rect x="225" y="78" width="175" height="36" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/><text x="312" y="100" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8.5">Batt: {batt_esc}</text><text x="210" y="146" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9.5">MAPPA COMPONENTI SOGGETTI A USURA PERIODICA</text>'
        sub = "SCHEMA 01 — ANATOMIA RICAMBI ROBOT ASPIRAPOLVERE"

    return f'<div class="cad-box"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.65rem"><span class="font-mono" style="font-size:11px;font-weight:700;color:#5eead4">{sub}</span><span class="font-mono" style="font-size:11px;color:#94a3b8">SIGLA: {oem_esc}</span></div><svg viewBox="0 0 420 158" style="width:100%;max-height:180px" role="img" aria-label="Schema tecnico ricambi robot"><defs><pattern id="labGrid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.9"/></pattern></defs><rect width="420" height="158" rx="6" fill="#0f172a"/><rect width="420" height="158" rx="6" fill="url(#labGrid)"/>{body}</svg></div>'


def get_filter_brush_svg(item):
    stick = is_stick_vacuum(item)
    if stick:
        title = "SCHEMA INNESTO FILTRO POST-MOTORE & RULLO"
        shape = '<rect x="95" y="38" width="90" height="34" rx="17" fill="#1e293b" stroke="#5eead4" stroke-width="2"/><text x="140" y="59" text-anchor="middle" fill="#ccfbf1" font-family="monospace" font-size="8.5">BAIONETTA</text><rect x="235" y="38" width="90" height="34" rx="5" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/><text x="280" y="59" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8.5">CLIP RULLO</text><text x="210" y="95" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="9">Lascia asciugare il filtro HEPA lavato per almeno 24 ore prima del rimontaggio</text>'
    else:
        title = "SCHEMA SPAZZOLA LATERALE (VITE / INCASTRO) & GUARNIZIONE HEPA"
        shape = '<circle cx="135" cy="52" r="20" fill="#1e293b" stroke="#5eead4" stroke-width="2"/><circle cx="135" cy="52" r="5" fill="#f59e0b"/><text x="135" y="84" text-anchor="middle" fill="#99f6e4" font-family="monospace" font-size="8">MOZZO LATERALE</text><rect x="225" y="36" width="120" height="32" rx="4" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/><line x1="235" y1="44" x2="335" y2="44" stroke="#38bdf8" stroke-width="1"/><line x1="235" y1="52" x2="335" y2="52" stroke="#38bdf8" stroke-width="1"/><line x1="235" y1="60" x2="335" y2="60" stroke="#38bdf8" stroke-width="1"/><text x="285" y="84" text-anchor="middle" fill="#bae6fd" font-family="monospace" font-size="8">TELAIO GUARNIZIONE HEPA</text>'
    return f'<div class="cad-box"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.55rem"><span class="font-mono" style="font-size:11px;font-weight:700;color:#5eead4">{title}</span><span class="font-mono" style="font-size:11px;color:#94a3b8">VERIFICA ATTACCHI</span></div><svg viewBox="0 0 420 105" style="width:100%;max-height:130px" role="img" aria-label="Schema attacco filtro HEPA e spazzola"><rect width="420" height="105" rx="6" fill="#0f172a"/>{shape}</svg></div>'


def discover_gemini_models():
    preferred = ["models/gemini-flash-latest", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    if not GEMINI_API_KEY:
        return []
    url = "https" + "://generativelanguage.googleapis.com/v1beta/models"
    try:
        res = requests.get(url, headers={"x-goog-api-key": GEMINI_API_KEY}, timeout=10)
        res.raise_for_status()
        available = {m.get("name", "") for m in res.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])}
        chosen = [m for m in preferred if m in available]
        return chosen if chosen else preferred
    except Exception:
        return preferred


def call_gemini_ai(item, candidate_models):
    if not GEMINI_API_KEY or not candidate_models:
        return None, "disabled"
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])

    prompt = f"""
    Sei un tecnico specializzato nella riparazione e manutenzione di robot aspirapolvere e scope elettriche in Italia.
    Scrivi in italiano naturale, chiaro e autorevole per il modello: {d_name}.
    Dati tecnici: sigla {oem_s}, spazzole {item['spazzola_principale']}, filtro {item['filtro_hepa']}, sacchetti e panni {item['sacchetti_panni']}, batteria {item['batteria_specifiche']}.
    REGOLE TASSATIVE:
- NON usare MAI barre oblique (/) né doppie parentesi nei testi.
- Usa sempre gli articoli italiani corretti.
    Restituisci SOLO JSON valido:
    {{
      "nota_tecnica": "Paragrafo pratico di 60 parole sulla scelta e manutenzione di spazzole, filtri HEPA, panni e batteria su {d_name}.",
      "sintomo_guasto": "Frase naturale di 18-22 parole sui segnali di usura filtri, spazzola bloccata o batteria scarica su {d_name}.",
      "faq": [
        {{"q": "Ogni quanto vanno sostituiti filtri HEPA e spazzole su {d_name}?", "a": "Risposta chiara di 30 parole con intervalli in mesi o ore di utilizzo."}},
        {{"q": "I kit di ricambi compatibili funzionano bene su {d_name}?", "a": "Risposta equilibrata di 30 parole su spazzole, filtri e sacchetti."}},
        {{"q": "Come capire quando sostituire la batteria di {d_name}?", "a": "Risposta pratica di 30 parole citando {item['batteria_specifiche']}."}}
      ],
      "guida_passi": [
        {{"name": "Sostituzione spazzola centrale e laterali", "text": "Istruzione pratica di 30 parole su sgancio griglia inferiore e pulizia cuscinetti su {d_name}."}},
        {{"name": "Cambio filtro HEPA nel cassetto polvere", "text": "Istruzione pratica di 30 parole citando {item['filtro_hepa']} e controllo guarnizione."}},
        {{"name": "Montaggio panni e sacchetto base", "text": "Istruzione pratica di 30 parole citando {item['sacchetti_panni']}."}},
        {{"name": "Reset contatori manutenzione nell'app", "text": "Istruzione pratica di 30 parole sull'azzeramento ore componenti nell'applicazione ufficiale."}}
      ]
    }}
    """
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
    saw_rate_limit = False
    for model_name in list(candidate_models):
        url = "https" + f"://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent"
        try:
            res = requests.post(url, headers={"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"}, json=payload, timeout=12)
            if res.status_code == 404:
                candidate_models.remove(model_name)
                continue
            if res.status_code == 429:
                saw_rate_limit = True
                continue
            if res.status_code >= 500:
                continue
            res.raise_for_status()
            raw_text = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()
            parsed = json.loads(raw_text)
            time.sleep(3.8)
            return parsed, "ok"
        except Exception:
            continue
    return (None, "rate_limit") if saw_rate_limit else (None, "server_error")


def get_editorial_content(item):
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    batt_s = extract_batt_short(item["batteria_specifiche"])

    sintomo = f"Calo di aspirazione, errore spazzola principale bloccata o rientro anticipato alla base di ricarica su {d_name}."
    nota = f"Per mantenere al massimo l'efficienza di {d_name} (sigla {oem_s}) conviene sostituire regolarmente {item['filtro_hepa']} e {item['spazzola_principale']}. Verifica sempre la forma del collare dei sacchetti ({item['sacchetti_panni']}) e i parametri elettrici del pacco batteria ({batt_s}) prima dell'ordine."
    steps = [
        {"name": "Rimozione e sostituzione spazzola centrale e laterali", "text": f"Capovolgi {d_name} su un panno morbido, sgancia i fermi della griglia centrale, estrai il rullo e pulisci i perni laterali da capelli e polvere."},
        {"name": "Sostituzione filtro HEPA ad alta ritenzione", "text": f"Estrai il contenitore polvere di {d_name}, rimuovi il vecchio filtro e inserisci il nuovo ({item['filtro_hepa']}) premendo bene sulla guarnizione perimetrale."},
        {"name": "Aggiornamento panni lavaggio e sacchetto base", "text": f"Sostituisci i panni usurati e inserisci il sacchetto ({item['sacchetti_panni']}) verificando che la linguetta di chiusura scorra senza attrito."},
        {"name": "Reset dei contatori usura nell'app", "text": f"Apri l'applicazione di gestione di {d_name}, entra nella sezione Manutenzione e azzera i contatori ore di filtro, spazzola centrale e spazzola laterale."}
    ]
    faq = [
        {"q": f"Ogni quanto cambiare filtri e spazzole su {d_name}?", "a": f"Il filtro ({item['filtro_hepa']}) va sostituito ogni 2–3 mesi, mentre le spazzole principali durano circa 6–12 mesi in base ai metri quadri puliti."},
        {"q": f"Quale batteria monta {d_name}?", "a": f"Il riferimento tecnico è {item['batteria_specifiche']} (modello {oem_s})."},
        {"q": f"Posso usare detergenti comuni nel serbatoio di {d_name}?", "a": "No, i detergenti schiumogeni possono danneggiare pompe e sensori; usa solo soluzioni specifiche non schiumogene per robot lavapavimenti."}
    ]
    return {
        "nota_tecnica": sanitize_prose(nota),
        "sintomo_guasto": sanitize_prose(sintomo),
        "faq": [{"q": sanitize_prose(x["q"]), "a": sanitize_prose(x["a"])} for x in faq],
        "guida_passi": [{"name": sanitize_prose(s["name"]), "text": sanitize_prose(s["text"])} for s in steps]
    }


def get_diagnostic_rows(item):
    batt_s = extract_batt_short(item["batteria_specifiche"])
    return [
        ("Errore Spazzola Principale Bloccata", "Capelli avvolti sui perni terminali o rullo in gomma consumato", f"Pulire perni o sostituire ({item['spazzola_principale'].split('+')[0].strip()})"),
        ("Calo di aspirazione / Polvere non raccolta", "Filtro HEPA saturato da polveri sottili o sacchetto base pieno", f"Sostituire filtro ({item['filtro_hepa'].split('(')[0].strip()})"),
        ("Autonomia ridotta o spegnimento improvviso", "Degrado chimico delle celle Li-Ion dopo 400–500 cicli", f"Installare nuova batteria {batt_s}")
    ]


def build_affiliate_links(item, suffix=""):
    d_name = format_device_name(item)
    batt_s = extract_batt_short(item["batteria_specifiche"])

    raw_kit = f"kit ricambi {d_name} spazzole filtri"
    raw_kit_oem = f"ricambi originali {d_name}"
    raw_hepa = f"filtri hepa sacchetti {d_name}"
    raw_batt = f"batteria ricambio {d_name} {batt_s}"
    raw_det = "detergente pavimento robot aspirapolvere non schiumogeno"

    tag_s = f"-{suffix}" if suffix else ""
    amz_base = "https" + "://www.amazon.it/s"
    eby_base = "https" + "://www.ebay.it/sch/i.html"
    awin_kit = build_awin_search(AWIN_KIT_MID, AWIN_KIT_SEARCH, raw_kit, f"{item['id']}-kit{tag_s}")
    awin_refurb = build_awin_search(AWIN_REFURB_MID, AWIN_REFURB_SEARCH, d_name, f"{item['id']}-refurb{tag_s}")

    return (
        f"{amz_base}?k={qp(raw_kit)}&tag={AMAZON_TAG}",
        f"{amz_base}?k={qp(raw_kit_oem)}&tag={AMAZON_TAG}",
        f"{eby_base}?_nkw={qp(raw_kit)}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-kit{tag_s}&toolid=10001&mkevt=1",
        f"{amz_base}?k={qp(raw_hepa)}&tag={AMAZON_TAG}",
        f"{eby_base}?_nkw={qp(raw_hepa)}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-hepa{tag_s}&toolid=10001&mkevt=1",
        f"{amz_base}?k={qp(raw_batt)}&tag={AMAZON_TAG}",
        f"{eby_base}?_nkw={qp(raw_batt)}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-bat{tag_s}&toolid=10001&mkevt=1",
        f"{amz_base}?k={qp(raw_det)}&tag={AMAZON_TAG}",
        awin_kit,
        awin_refurb
    )


def get_head_assets(title, desc, canonical_url, extra_head=""):
    fonts_api = "https" + "://fonts.googleapis.com"
    fonts_cdn = "https" + "://fonts.gstatic.com"
    return f"""<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canonical_url}"><meta property="og:type" content="website"><meta property="og:locale" content="it_IT"><meta property="og:site_name" content="{NOME_PORTALE}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canonical_url}"><link rel="preconnect" href="{fonts_api}"><link rel="preconnect" href="{fonts_cdn}" crossorigin><link href="{fonts_api}/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet"><style>{CORE_CSS}</style>{extra_head}"""


def get_navbar(today_str):
    return f"""<div class="top-strip"><strong>ARCHIVIO COMPATIBILITÀ SMART HOME:</strong> Spazzole anti-groviglio, filtri HEPA E11/H13, sacchetti autosvuotanti e batterie Li-Ion.</div><header class="nav-bar"><div class="nav-in"><a href="/" class="logo-link"><div class="logo-icon"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2.5"/><path stroke-linecap="round" d="M12 4v2M12 18v2M4 12h2M18 12h2"/></svg></div><div><div style="display:flex;align-items:center;gap:0.4rem"><span class="font-display" style="font-weight:800;font-size:1.15rem;line-height:1;letter-spacing:-0.03em">RicambiRobot</span><span class="tag-mint" style="font-size:10px;padding:1px 6px;border-radius:4px;font-weight:800">CHECK</span></div><span style="font-size:10px;font-weight:600;letter-spacing:0.06em;color:#94a3b8;display:block;margin-top:2px">DATABASE RICAMBI ROBOT &amp; SCOPE</span></div></a><div class="nav-menu"><span class="nav-date">Agg. {today_str}</span><a href="/categoria/robot-autosvuotanti/" class="nav-item">Autosvuotanti</a><a href="/categoria/robot-aspirapolvere/" class="nav-item">Robot</a><a href="/categoria/scope-elettriche/" class="nav-item">Scope Senza Fili</a><a href="/categoria/lavapavimenti/" class="nav-item">Lavapavimenti</a><a href="/mappa-completa/" class="nav-cta">Catalogo A-Z</a></div></div></header>"""


def get_footer(brands_list, batt_list):
    brand_links = " &middot; ".join([f'<a href="/marca/{b["slug"]}/">{html.escape(b["name"])}</a>' for b in brands_list[:18]])
    batt_links = " &middot; ".join([f'<a href="/batteria/{b["slug"]}/" class="font-mono">{html.escape(b["label"])}</a>' for b in batt_list[:14]])
    cat_links = " &middot; ".join([f'<a href="/categoria/{s}/">{m["short"]}</a>' for s, m in CATEGORIES_META.items()])
    prob_links = " &middot; ".join([f'<a href="/problema/{s}/">{m["short"]}</a>' for s, m in PROBLEM_HUBS.items()])
    hub_links = " &middot; ".join([f'<a href="/ricambi/{s}/">{m["short"]}</a>' for s, m in RICAMBI_HUBS.items()])
    return f"""<footer class="site-footer"><div class="shell"><div style="border-bottom:1px solid #1e293b;padding-bottom:1.35rem;margin-bottom:1.35rem;font-size:0.75rem;line-height:1.8"><p style="margin-bottom:0.45rem"><strong style="color:#f8fafc">Categorie:</strong> {cat_links} &middot; <a href="/mappa-completa/" style="color:#5eead4;font-weight:700">Indice Completo Sito</a></p><p style="margin-bottom:0.45rem"><strong style="color:#f8fafc">Ricambi:</strong> {hub_links}</p><p style="margin-bottom:0.45rem"><strong style="color:#f8fafc">Guide Manutenzione:</strong> {prob_links}</p><p style="margin-bottom:0.45rem"><strong style="color:#f8fafc">Marchi Supportati:</strong> {brand_links}</p><p><strong style="color:#f8fafc">Pacchi Batteria Li-Ion:</strong> {batt_links}</p></div><div class="cols-3" style="font-size:0.75rem;line-height:1.65;padding-bottom:1.35rem;border-bottom:1px solid #1e293b"><div><strong style="color:#f8fafc;display:block;margin-bottom:0.3rem">{NOME_PORTALE} Italia</strong>Archivio tecnico indipendente. I marchi citati (Roborock, Dreame, iRobot, Roomba, Dyson, Xiaomi, Ecovacs, Tineco) appartengono ai rispettivi proprietari e sono usati al solo scopo descrittivo di compatibilità (Art. 21 CPI).</div><div><strong style="color:#f8fafc;display:block;margin-bottom:0.3rem">Verifica Specifiche</strong>Dati incrociati con sigle scocca, classe filtri HEPA e specifiche elettriche Li-Ion. <a href="/metodo-di-verifica/" style="color:#5eead4;font-weight:700">Protocollo &rarr;</a></div><div><strong style="color:#f8fafc;display:block;margin-bottom:0.3rem">Trasparenza Affiliazione</strong>{AFFILIATE_DISCLAIMER}</div></div><div style="padding-top:1.1rem;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.75rem;font-size:0.75rem"><span>&copy; {datetime.now().year} {NOME_PORTALE} &mdash; ricambirobotcheck.it</span><div style="display:flex;gap:1rem"><a href="/metodo-di-verifica/">Metodo</a><a href="/privacy-e-note-legali/">Privacy &amp; Note Legali</a><a href="/mappa-completa/">Mappa Sito</a><a href="/" style="color:#5eead4;font-weight:700">Torna su &uarr;</a></div></div></div></footer><div id="gdprBanner" class="cookie-bar"><span>Questo sito non utilizza cookie di profilazione proprietari; i link verso gli store partner utilizzano parametri tecnici di attribuzione affiliata. <a href="/privacy-e-note-legali/" style="color:#5eead4;text-decoration:underline">Informativa</a></span><button type="button" onclick="dismissCookieBar()" class="cta-teal" style="padding:0.4rem 0.85rem;font-size:0.74rem;white-space:nowrap">Ho capito</button></div>"""


def get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, page_url, suffix="side", awin_kit="", awin_refurb=""):
    _sb_sub_html = html.escape(_cat_copy(item)["sub"])
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    batt_s = extract_batt_short(item["batteria_specifiche"])
    code_js = oem_s.replace("'", "\\'")
    btn_id = f"copyBtn_{suffix}"
    wa_base = "https" + "://api.whatsapp.com/send?text="
    wa_text = urllib.parse.quote(f"Scheda Ricambi {d_name} (Sigla {oem_s}): {page_url}")
    wa_url = f"{wa_base}{wa_text}"

    kit_lbl = html.escape(AWIN_KIT_NAME) if AWIN_KIT_NAME else "Store Partner"
    refurb_lbl = html.escape(AWIN_REFURB_NAME) if AWIN_REFURB_NAME else "Back Market"
    awin_kit_btn = f'<a id="sideAwinKit" href="{awin_kit}" target="_blank" rel="nofollow sponsored noopener" class="cta-awin" style="padding:0.72rem 1rem;font-size:0.82rem">Verifica su {kit_lbl} (30gg) &rarr;</a>' if awin_kit else ""

    refurb_block = f"""<div class="refurb-card no-print">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;margin-bottom:0.45rem">
            <span class="font-mono" style="font-size:10px;font-weight:700;color:#5eead4;text-transform:uppercase">ALTERNATIVA RICONDIZIONATA</span>
            <span class="font-mono" style="font-size:10px;color:#cbd5e1">{refurb_lbl}</span>
        </div>
        <p style="font-size:0.82rem;font-weight:700;margin-bottom:0.35rem">Riparare non conviene più?</p>
        <p style="font-size:0.74rem;color:#e2e8f0;line-height:1.45;margin-bottom:0.75rem">Confronta il prezzo di un {html.escape(d_name)} ricondizionato certificato con garanzia 12 mesi.</p>
        <a href="{awin_refurb}" target="_blank" rel="nofollow sponsored noopener" class="cta-teal" style="padding:0.65rem 0.9rem;font-size:0.78rem">Vedi Offerte su {refurb_lbl} &rarr;</a>
    </div>""" if awin_refurb else ""

    return f"""<div id="prezzi" style="display:flex;flex-direction:column;gap:1rem">
        <div class="panel no-print" style="border:2px solid var(--teal);padding:1.25rem">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.65rem">
                <span class="tag tag-teal">01. KIT MANUTENZIONE</span>
                <span class="font-mono" style="font-weight:800;font-size:0.85rem;color:var(--teal-dark)">{html.escape(item['fascia_prezzo_kit'])}</span>
            </div>
            <h2 id="sideKitTitle" class="font-display" style="font-size:1.08rem;font-weight:800;margin-bottom:0.2rem">Kit Completo {html.escape(d_name)}</h2>
            <p id="sideKitSub" style="font-size:0.75rem;color:var(--muted);margin-bottom:0.85rem">{_sb_sub_html}</p>
            <div style="display:flex;flex-direction:column;gap:0.55rem">
                <a id="sideAmzKit" href="{amz_kit}" target="_blank" rel="nofollow sponsored noopener" class="cta-amz">Kit Compatibile su Amazon.it &rarr;</a>
                <a id="sideAmzKitOem" href="{amz_kit_oem}" target="_blank" rel="nofollow sponsored noopener" class="pill-btn" style="text-align:center;padding:0.65rem;font-size:0.78rem">Ricambi Originali OEM su Amazon &rarr;</a>
                <a id="sideEbyKit" href="{eby_kit}" target="_blank" rel="nofollow sponsored noopener" class="cta-eby" style="padding:0.72rem 1rem;font-size:0.82rem">Confronta Offerte su eBay.it &rarr;</a>
                {awin_kit_btn}
            </div>
            <p style="font-size:10px;color:var(--muted);margin-top:0.65rem;line-height:1.4">Link affiliati: nessun costo extra per te, supporta il database tecnico.</p>
        </div>

        <div class="panel no-print" style="padding:1.25rem">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.6rem">
                <span class="tag tag-sky">02. BATTERIA LI-ION</span>
                <span class="font-mono" style="font-weight:700;font-size:0.8rem;color:var(--muted)">{html.escape(item['fascia_prezzo_batteria'])}</span>
            </div>
            <h3 style="font-size:0.95rem;font-weight:800;margin-bottom:0.85rem">Batteria {html.escape(batt_s)}</h3>
            <div style="display:flex;flex-direction:column;gap:0.5rem">
                <a href="{amz_bat}" target="_blank" rel="nofollow sponsored noopener" class="cta-teal" style="padding:0.7rem 1rem;font-size:0.8rem">Batteria su Amazon.it &rarr;</a>
                <a href="{eby_bat}" target="_blank" rel="nofollow sponsored noopener" class="cta-slate" style="padding:0.7rem 1rem;font-size:0.8rem">Batteria su eBay.it &rarr;</a>
            </div>
        </div>

        <div class="panel no-print" style="padding:1.15rem">
            <span class="tag" style="margin-bottom:0.65rem">03. FILTRI &amp; CURA ROBOT</span>
            <div style="display:flex;flex-direction:column;gap:0.55rem;margin-top:0.4rem">
                <a href="{amz_hepa}" target="_blank" rel="nofollow sponsored noopener" class="tile-soft" style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;font-size:0.79rem;font-weight:700"><span>Filtri HEPA &amp; Sacchetti Polvere</span><span style="color:var(--teal-dark);white-space:nowrap">Amazon &rarr;</span></a>
                <a href="{amz_det}" target="_blank" rel="nofollow sponsored noopener" class="tile-soft" style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;font-size:0.79rem;font-weight:700"><span>Detergente Non Schiumogeno (1L)</span><span style="color:var(--sky-dark);white-space:nowrap">Amazon &rarr;</span></a>
            </div>
        </div>

        {refurb_block}

        <div class="tile-teal">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.4rem;margin-bottom:0.65rem">
                <strong style="font-size:11px;text-transform:uppercase;color:#115e59">Checklist Compatibilità</strong>
                <div class="no-print" style="display:flex;gap:0.35rem">
                    <button type="button" id="{btn_id}" onclick="copyCodeText('{code_js}', '{btn_id}')" class="pill-btn">Copia Sigla</button>
                    <a href="{wa_url}" target="_blank" rel="noopener" class="pill-btn" style="color:#115e59">WhatsApp</a>
                    <button type="button" onclick="window.print()" class="pill-btn">Stampa / PDF</button>
                </div>
            </div>
            <div style="display:flex;flex-direction:column;gap:0.45rem;font-size:0.75rem">
                <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.6rem 0.75rem;border-radius:0.5rem;border:1px solid #5eead4">
                    <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:var(--muted);font-weight:700">1. SIGLA SCOCCA</span><span class="chk-state font-mono no-print" style="color:var(--teal-dark);font-weight:700">Tocca per confermare</span></div>
                    <strong class="font-mono" style="color:#115e59;display:block;margin-top:2px">{html.escape(item['codice_oem'])}</strong>
                </div>
                <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.6rem 0.75rem;border-radius:0.5rem;border:1px solid #5eead4">
                    <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:var(--muted);font-weight:700">2. FILTRO HEPA</span><span class="chk-state font-mono no-print" style="color:var(--teal-dark);font-weight:700">Tocca per confermare</span></div>
                    <strong style="display:block;margin-top:2px">{html.escape(item['filtro_hepa'])}</strong>
                </div>
                <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.6rem 0.75rem;border-radius:0.5rem;border:1px solid #5eead4">
                    <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:var(--muted);font-weight:700">3. VOLT &amp; MAH</span><span class="chk-state font-mono no-print" style="color:var(--teal-dark);font-weight:700">Tocca per confermare</span></div>
                    <strong class="font-mono" style="display:block;margin-top:2px">{html.escape(item['batteria_specifiche'])}</strong>
                </div>
            </div>
        </div>
    </div>"""


def get_related_grid(item, db):
    related = [x for x in db if x["marca"].lower() == item["marca"].lower() and x["id"] != item["id"]]
    if len(related) < 4:
        related.extend([x for x in db if get_cat_group(x["categoria"]) == get_cat_group(item["categoria"]) and x["id"] != item["id"] and x not in related][:4 - len(related)])
    return "".join([
        f'<a href="/modello/{r["id"]}/" class="v-card" data-cat="{get_cat_group(r["categoria"])}"><div><span class="tag" style="font-size:10px">{html.escape(r["marca"])}</span><p class="font-display" style="font-weight:800;font-size:0.95rem;margin-top:0.55rem">{html.escape(format_device_name(r))}</p></div><p class="font-mono" style="font-size:0.75rem;color:var(--teal-dark);font-weight:700;margin-top:0.65rem">{html.escape(clean_search_term(r["codice_oem"]))} &rarr;</p></a>'
        for r in related[:4]
    ])


def generate_model_page(item, db, brands_list, batt_list, batt_map, today_str):
    amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, awin_kit, awin_refurb = build_affiliate_links(item)
    brand_slug = brand_key(item)
    cat_slug = get_cat_group(item["categoria"])
    prob_slug = get_problem_hub_for_item(item)
    prob_meta = PROBLEM_HUBS[prob_slug]
    canonical_url = f"{DOMINIO_SITO}/modello/{item['id']}/"

    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    batt_s = extract_batt_short(item["batteria_specifiche"])
    low_p, high_p = parse_price_range(item["fascia_prezzo_kit"])

    _oem_meta = _oem_for_meta(oem_s)
    _oem_tag = f" ({_oem_meta})" if _oem_meta else ""
    _cat_c = _cat_copy(item)
    _h1_parts = _cat_c["h"]
    _sub_txt = _cat_c["sub"]
    _desc_parts = _cat_c["d"]
    title = f"Ricambi {d_name}{_oem_tag}: {_cat_c['t']}"
    desc = f"Scheda tecnica ricambi {d_name}{_oem_tag}: {_desc_parts} e fasce di prezzo indicative."

    b_slug, b_label = extract_batt_group_slug(item["batteria_specifiche"])
    siblings = [s for s in batt_map.get(b_slug, {}).get("items", []) if s["id"] != item["id"]]
    sibling_html = ""
    if siblings:
        sib_links = ", ".join([f'<a href="/modello/{s["id"]}/" style="font-weight:700;color:var(--teal-dark);text-decoration:underline">{html.escape(format_device_name(s))}</a>' for s in siblings[:6]])
        sibling_html = f'<div class="tile-soft" style="border-left:4px solid var(--teal);margin-bottom:1.25rem;font-size:0.8rem;color:var(--muted)"><strong style="color:var(--text)">Compatibilità Incrociata:</strong> il pacco batteria <a href="/batteria/{b_slug}/" class="font-mono" style="font-weight:700;color:var(--teal-dark);text-decoration:underline">{html.escape(b_label)}</a> è utilizzato anche su {sib_links}.</div>'

    d_name_js = json.dumps(d_name)
    batt_s_js = json.dumps(batt_s)
    amz_tag_js = json.dumps(AMAZON_TAG)
    eby_camp_js = json.dumps(EBAY_CAMPID)
    item_id_js = json.dumps(item["id"])
    amz_s_js = json.dumps("https" + "://www.amazon.it/s?k=")
    eby_s_js = json.dumps("https" + "://www.ebay.it/sch/i.html?_nkw=")

    quick_cfg_html = f"""<div class="panel no-print" style="padding:1.25rem;margin-bottom:1.25rem;border:1px solid var(--border-strong);background:#fff">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.65rem">
            <strong class="font-display" style="font-size:0.95rem">Configuratore Rapido Ricambi {html.escape(d_name)}</strong>
            <span class="tag tag-teal">Aggiorna link Amazon / eBay</span>
        </div>
        <div>
            <span style="font-size:11px;font-weight:700;color:var(--muted);display:block;margin-bottom:0.45rem">1. Quale intervento di manutenzione devi eseguire?</span>
            <div style="display:flex;flex-wrap:wrap;gap:0.45rem">
                <button type="button" onclick="selectRobotKit('full', this)" class="rk-pill pill-btn" style="padding:0.45rem 0.85rem">Kit Completo (Spazzole + Filtri + Panni)</button>
                <button type="button" onclick="selectRobotKit('hepa', this)" class="rk-pill pill-btn" style="padding:0.45rem 0.85rem">Solo Filtri HEPA &amp; Sacchetti Base</button>
                <button type="button" onclick="selectRobotKit('batt', this)" class="rk-pill pill-btn" style="padding:0.45rem 0.85rem">Batteria Li-Ion ({html.escape(batt_s)})</button>
            </div>
            <p id="rkCfgOut" class="hidden" style="font-size:0.78rem;font-weight:700;margin-top:0.55rem;color:var(--teal-dark)"></p>
        </div>
    </div>
    <script>
    var RCFG_NAME = {d_name_js}, RCFG_BATT = {batt_s_js}, RCFG_TAG = {amz_tag_js}, RCFG_EBY = {eby_camp_js}, RCFG_ID = {item_id_js}, AMZ_S = {amz_s_js}, EBY_S = {eby_s_js};
    function selectRobotKit(mode, btn) {{
        document.querySelectorAll('.rk-pill').forEach(function(b) {{ b.classList.remove('pill-active'); }});
        btn.classList.add('pill-active');
        var qComp = 'kit ricambi ' + RCFG_NAME + ' spazzole filtri';
        var qOem = 'ricambi originali ' + RCFG_NAME;
        var titleTxt = 'Kit Completo ' + RCFG_NAME;
        var subTxt = '{_sub_txt}';
        if (mode === 'hepa') {{
            qComp = 'filtri hepa sacchetti polvere ' + RCFG_NAME;
            qOem = 'filtri originali ' + RCFG_NAME;
            titleTxt = 'Filtri HEPA & Sacchetti ' + RCFG_NAME;
            subTxt = 'Ricambi filtrazione e base autosvuotante';
        }} else if (mode === 'batt') {{
            qComp = 'batteria ricambio ' + RCFG_NAME + ' ' + RCFG_BATT;
            qOem = 'batteria originale ' + RCFG_NAME;
            titleTxt = 'Batteria ' + RCFG_BATT;
            subTxt = 'Ripristino autonomia originale ' + RCFG_NAME;
        }}
        var uAmz = AMZ_S + encodeURIComponent(qComp) + '&tag=' + RCFG_TAG;
        var uOem = AMZ_S + encodeURIComponent(qOem) + '&tag=' + RCFG_TAG;
        var uEby = EBY_S + encodeURIComponent(qComp) + '&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid=' + RCFG_EBY + '&customid=' + RCFG_ID + '-' + mode + '&toolid=10001&mkevt=1';
        var elAmz = document.getElementById('sideAmzKit'); if (elAmz) elAmz.href = uAmz;
        var elOem = document.getElementById('sideAmzKitOem'); if (elOem) elOem.href = uOem;
        var elEby = document.getElementById('sideEbyKit'); if (elEby) elEby.href = uEby;
        var elT = document.getElementById('sideKitTitle'); if (elT) elT.textContent = titleTxt;
        var elS = document.getElementById('sideKitSub'); if (elS) elS.textContent = subTxt;
        var out = document.getElementById('rkCfgOut');
        if (out) {{
            out.textContent = 'Pulsanti di acquisto a destra aggiornati su: ' + titleTxt + '.';
            out.classList.remove('hidden');
        }}
    }}
    </script>"""

    mah_base = extract_mah_value(item["batteria_specifiche"])
    volt_base = extract_volt_value(item["batteria_specifiche"])
    calc_html = f"""<div id="calcolatore" class="panel no-print" style="padding:1.35rem;margin-bottom:1.5rem">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.45rem"><strong style="font-size:0.8rem;text-transform:uppercase">Calcolatore Capacità Batteria (mAh) &amp; Autonomia</strong><span class="tag tag-teal">Standard: {volt_base}V / {mah_base}mAh</span></div>
        <p style="font-size:0.8rem;color:var(--muted);margin-bottom:0.75rem">Inserisci i mAh della batteria di ricambio che stai valutando per {html.escape(d_name)} (mantenendo sempre il voltaggio <strong>{volt_base}V</strong>):</p>
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem">
            <input type="number" id="inMah" placeholder="mAh nuova batteria (es. {mah_base + 1200})" style="flex:1;min-width:170px;padding:0.6rem 0.8rem;border-radius:0.55rem;border:1px solid var(--border-strong);background:var(--surface-alt);font-size:0.85rem">
            <button type="button" onclick="checkRobotBatt({mah_base})" class="cta-teal" style="padding:0.6rem 1.05rem;font-size:0.78rem">Calcola Autonomia</button>
        </div>
        <p id="battCalcOut" class="hidden tile-teal" style="font-size:0.8rem;font-weight:700;margin-top:0.75rem"></p>
    </div>
    <script>function checkRobotBatt(baseMah){{var m=parseFloat(document.getElementById('inMah').value),o=document.getElementById('battCalcOut');if(!m||m<1000){{o.textContent='Inserisci una capacità valida in mAh (es. 5200 o 6400).';o.style.background='#fef2f2';o.style.color='#991b1b';o.classList.remove('hidden');return;}}if(m<baseMah){{o.textContent='ATTENZIONE: capacità inferiore allo standard ('+baseMah+' mAh). Autonomia ridotta rispetto all\\'originale.';o.style.background='#fef2f2';o.style.color='#991b1b';}}else{{var gain=Math.round(((m-baseMah)/baseMah)*100);o.textContent='COMPATIBILE: autonomia pari o superiore (+'+gain+'% di durata rispetto a '+baseMah+' mAh). Verifica solo il connettore.';o.style.background='#f0fdfa';o.style.color='#115e59';}}o.classList.remove('hidden');}}</script>"""

    faq_schema, faq_html = [], ""
    for f in item["faq_ai"]:
        faq_schema.append({"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}})
        faq_html += f'<div class="tile-soft" style="margin-bottom:0.75rem"><h3 style="font-size:0.95rem;font-weight:700"><span class="font-mono" style="color:var(--teal-dark);margin-right:0.45rem">Q.</span>{html.escape(f["q"])}</h3><p style="font-size:0.85rem;color:var(--muted);margin-top:0.4rem;line-height:1.6">{html.escape(f["a"])}</p></div>'

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {"@type": "Product", "name": f"Kit Ricambi e Batteria {d_name}", "description": desc, "brand": {"@type": "Brand", "name": item["marca"]}, "mpn": oem_s, "category": item["categoria"], "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": low_p, "highPrice": high_p, "offerCount": "6", "availability": f"{schema_ctx}/InStock"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}/"}, {"@type": "ListItem", "position": 3, "name": d_name, "item": canonical_url}]},
            {"@type": "FAQPage", "mainEntity": faq_schema}
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')
    sidebar_html = get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, canonical_url, suffix="model", awin_kit=awin_kit, awin_refurb=awin_refurb)

    return f"""<!DOCTYPE html><html lang="it"><head>{head_html}</head><body class="has-cmp">{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell">
        <nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.75rem;overflow-x:auto;white-space:nowrap"><a href="/">Catalogo</a> / <a href="/categoria/{cat_slug}/">{CATEGORIES_META[cat_slug]['short']}</a> / <a href="/marca/{brand_slug}/">{html.escape(item['marca'])}</a> / <strong style="color:var(--text)">{html.escape(d_name)}</strong></nav>
        <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:0.75rem">
            <span class="tag tag-teal">Verificato {verified_label()}</span>
            <a href="/categoria/{cat_slug}/" class="tag">{html.escape(item['categoria'])}</a>
            <a href="/problema/{prob_slug}/" class="tag tag-sky">{html.escape(prob_meta['short'])}</a>
        </div>
        <h1 class="font-display" style="font-size:1.95rem;font-weight:800;line-height:1.18">Ricambi {html.escape(d_name)}: {_h1_parts}</h1>
        <p style="color:var(--muted);font-size:0.92rem;margin-top:0.5rem;max-width:52rem">Tabella compatibilità verificata per sigla modello (<strong class="font-mono" style="color:var(--text)">{html.escape(oem_s)}</strong>), filtri HEPA, sacchetti polvere base autosvuotante e batteria Li-Ion.</p>
        {get_device_nav_tabs(item, "scheda")}
    </div></section>

    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem">
        <div class="dash-grid">
            <div>
                {get_ten_second_verify_box(item)}

                <div class="tile-alert" style="margin-bottom:1.25rem">
                    <div style="display:flex;align-items:center;gap:0.45rem;margin-bottom:0.35rem">
                        <span class="tag-red" style="font-size:10px;padding:2px 7px;border-radius:4px;font-weight:800">VERIFICA SIGLA PRIMA DELL'ORDINE</span>
                        <strong style="font-size:0.8rem;color:#991b1b">Nota tecnica di compatibilità</strong>
                    </div>
                    <p style="font-size:0.85rem;color:#7f1d1d;line-height:1.55">{html.escape(item['avviso_compatibilita'])}</p>
                </div>

                {quick_cfg_html}

                {get_model_store_table(item, amz_kit, eby_kit, suffix='model')}
                {get_model_kit_box(item, 'model')}

                <div class="cols-2" style="margin-bottom:1.25rem">
                    <div class="panel" style="padding:1rem"><span style="font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase">Spazzola Principale &amp; Laterali</span><p style="font-size:0.84rem;font-weight:700;margin-top:0.25rem">{html.escape(item['spazzola_principale'])}</p></div>
                    <div class="panel" style="padding:1rem"><span style="font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase">Filtro Aria HEPA</span><p style="font-size:0.84rem;font-weight:700;color:var(--teal-dark);margin-top:0.25rem">{html.escape(item['filtro_hepa'])}</p></div>
                    <div class="panel" style="padding:1rem"><span style="font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase">Sacchetti &amp; Panni Lavaggio</span><p style="font-size:0.84rem;font-weight:700;margin-top:0.25rem">{html.escape(item['sacchetti_panni'])}</p></div>
                    <div class="panel" style="padding:1rem"><span style="font-size:10px;font-weight:700;color:var(--muted);text-transform:uppercase">Batteria Li-Ion</span><p class="font-mono" style="font-size:0.84rem;font-weight:700;color:var(--sky-dark);margin-top:0.25rem"><a href="/batteria/{b_slug}/" style="text-decoration:underline">{html.escape(item['batteria_specifiche'])}</a></p></div>
                </div>

                {sibling_html}
                {get_robot_anatomy_svg(item)}

                <div id="specifiche" class="data-box">
                    <div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Scheda Tecnica Completa {html.escape(d_name)}</strong><span class="font-mono" style="font-size:11px;color:var(--muted)">Sigla: {html.escape(oem_s)}</span></div>
                    <table class="data-tbl"><tbody>
                        <tr><th style="width:36%">Dispositivo</th><td style="font-weight:700">{html.escape(d_name)}</td></tr>
                        <tr><th>Codici Modello / OEM</th><td class="font-mono" style="font-weight:700">{html.escape(item['codice_oem'])}</td></tr>
                        <tr><th>Spazzola Centrale &amp; Laterali</th><td>{html.escape(item['spazzola_principale'])}</td></tr>
                        <tr><th>Filtro HEPA</th><td style="color:var(--teal-dark);font-weight:700">{html.escape(item['filtro_hepa'])}</td></tr>
                        <tr><th>Sacchetti Polvere &amp; Panni</th><td>{html.escape(item['sacchetti_panni'])}</td></tr>
                        <tr><th>Pacco Batteria Li-Ion</th><td class="font-mono">{html.escape(item['batteria_specifiche'])}</td></tr>
                    </tbody></table>
                </div>

                <div id="confronto" class="data-box">
                    <div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Confronto Costi: Ricambio Singolo vs Kit Completo Online</strong><span class="tag tag-teal">Risparmio fino al 55%</span></div>
                    <table class="data-tbl mob-stack"><thead><tr><th>Componente</th><th>Ricambio Singolo Ufficiale</th><th style="color:var(--teal-dark)">Kit Online Amazon / eBay</th></tr></thead><tbody>
                        <tr><td data-lbl="Componente" style="font-weight:600">Kit Spazzole + Filtri + Panni</td><td data-lbl="Singolo">€55 – €85</td><td data-lbl="Kit Online" class="font-mono" style="color:var(--teal-dark);font-weight:700">{html.escape(item['fascia_prezzo_kit'])}</td></tr>
                        <tr><td data-lbl="Componente" style="font-weight:600">Batteria {html.escape(batt_s)}</td><td data-lbl="Singolo">€79 – €110</td><td data-lbl="Kit Online" class="font-mono" style="color:var(--teal-dark);font-weight:700">{html.escape(item['fascia_prezzo_batteria'])}</td></tr>
                    </tbody></table>
                </div>

                {calc_html}

                <div class="panel no-print" style="padding:1.35rem;margin-bottom:1.5rem;border-left:4px solid var(--teal);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0.75rem">
                    <div style="flex:1;min-width:220px"><span style="font-size:10px;font-weight:800;text-transform:uppercase;color:var(--teal-dark)">Manutenzione &amp; Errori</span><p style="font-size:0.85rem;font-weight:700;margin-top:0.2rem">{html.escape(item['sintomo_guasto_ai'])}</p></div>
                    <div style="display:flex;gap:0.5rem"><a href="/diagnosi/errori-{item['id']}/" class="pill-btn" style="padding:0.55rem 0.85rem">Errori</a><a href="/guida/manutenzione-{item['id']}/" class="cta-teal" style="padding:0.55rem 0.95rem;font-size:0.78rem">Guida Cambio &rarr;</a></div>
                </div>

                <div class="panel" style="padding:1.5rem;margin-bottom:1.5rem">
                    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-bottom:0.6rem">Note Tecniche di Manutenzione</h2>
                    <p style="color:var(--muted);font-size:0.9rem;line-height:1.68">{html.escape(item['nota_tecnica_ai'])}</p>
                </div>

                <div class="panel" style="padding:1.5rem">
                    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-bottom:0.85rem">Domande Frequenti su {html.escape(d_name)}</h2>
                    {faq_html}
                </div>
            </div>

            <aside class="sticky-side">{sidebar_html}</aside>
        </div>

        <div class="no-print" style="margin-top:2.25rem"><h2 style="font-size:0.8rem;font-weight:800;text-transform:uppercase;color:var(--muted);margin-bottom:0.85rem">Modelli correlati della stessa marca: {html.escape(item['marca'])} &middot; <a href="/marca/{brand_slug}/" style="color:var(--text);text-decoration:underline">vedi tutti</a></h2><div class="cols-4">{get_related_grid(item, db)}</div></div>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>

    {get_footer(brands_list, batt_list)}
    <div id="cmpBar" class="cmp-bar no-print"><a href="#tabella-store" class="cmp-go" onclick="return goCompare(event)">Confronta Prezzi &darr;</a><button type="button" class="cmp-x" aria-label="Chiudi barra" onclick="closeCmpBar()">&times;</button></div>
    {COMMON_JS}
</body></html>"""


def generate_kit_page(item, db, brands_list, batt_list, today_str):
    amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, awin_kit, awin_refurb = build_affiliate_links(item, suffix="kit")
    brand_slug = brand_key(item)
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    low_p, high_p = parse_price_range(item["fascia_prezzo_kit"])
    canonical_url = f"{DOMINIO_SITO}/kit-ricambi/{item['id']}/"

    _k_oem = _oem_for_meta(oem_s)
    _k_tag = f" ({_k_oem})" if _k_oem else ""
    _k_c = _cat_copy(item)
    _k_title_p = _k_c["kt"]
    _k_h1_p = _k_c["kh"]
    _k_desc_p = _k_c["d"]
    _k_is_robot = _k_c["is_robot"]
    title = f"Kit Ricambi {d_name}{_k_tag}: {_k_title_p}"
    desc = f"Guida ai ricambi consumabili per {d_name}{_k_tag}: {item['spazzola_principale']}, {item['filtro_hepa']} e {item['sacchetti_panni']}." if _k_is_robot else f"Guida ai ricambi compatibili per {d_name}{_k_tag}: {_k_desc_p}."

    schema_ctx = "https" + "://schema.org"
    schemas = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {"@type": "Product", "name": f"Kit Manutenzione {d_name}", "description": desc, "brand": {"@type": "Brand", "name": item["marca"]}, "mpn": oem_s, "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": low_p, "highPrice": high_p, "offerCount": "5", "availability": f"{schema_ctx}/InStock"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": d_name, "item": f"{DOMINIO_SITO}/modello/{item['id']}/"}, {"@type": "ListItem", "position": 3, "name": "Kit Spazzole e Filtri", "item": canonical_url}]}
        ]
    }, ensure_ascii=False)

    sidebar_html = get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, canonical_url, suffix="kit", awin_kit=awin_kit, awin_refurb=awin_refurb)

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell">
        <nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.65rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}/">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}/">{html.escape(d_name)}</a> / <strong style="color:var(--text)">Spazzole, Filtri &amp; Sacchetti</strong></nav>
        <span class="tag tag-teal">CONSUMABILI COMPATIBILI</span>
        <h1 class="font-display" style="font-size:1.9rem;font-weight:800;margin-top:0.6rem">{_k_h1_p} {html.escape(d_name)}</h1>
        <p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">Confronto tra kit completi di manutenzione e ricambi originali per sigla <strong class="font-mono" style="color:var(--text)">{html.escape(oem_s)}</strong>.</p>
        {get_device_nav_tabs(item, "kit")}
    </div></section>

    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem">
        <div class="dash-grid">
            <div>
                <div class="panel" style="border:2px solid var(--teal);padding:1.35rem;margin-bottom:1.35rem">
                    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.65rem">
                        <span class="tag tag-teal">SET COMPLETO CONSIGLIATO</span>
                        <span class="font-mono" style="font-weight:800;color:var(--teal-dark)">{html.escape(item['fascia_prezzo_kit'])}</span>
                    </div>
                    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-bottom:0.35rem">Kit Manutenzione 6–12 Mesi per {html.escape(d_name)}</h2>
                    <p style="font-size:0.84rem;color:var(--muted);margin-bottom:1rem">Include rullo centrale, spazzole laterali, filtri HEPA lavabili e panni o sacchetti polvere dedicati.</p>
                    <div class="cols-2">
                        <a href="{amz_kit}" target="_blank" rel="nofollow sponsored noopener" class="cta-amz">Kit Completo su Amazon.it &rarr;</a>
                        <a href="{eby_kit}" target="_blank" rel="nofollow sponsored noopener" class="cta-eby">Confronta su eBay.it &rarr;</a>
                    </div>
                </div>

                {get_model_store_table(item, amz_kit, eby_kit, suffix='kit')}

                {get_filter_brush_svg(item)}

                <div class="data-box">
                    <div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Tabella Durata e Sostituzione Consumabili</strong></div>
                    <table class="data-tbl mob-stack"><thead><tr><th>Componente</th><th>Specifica {html.escape(d_name)}</th><th>Frequenza Cambio</th></tr></thead><tbody>
                        <tr><td data-lbl="Componente" style="font-weight:700">Spazzola Principale &amp; Laterali</td><td data-lbl="Specifica">{html.escape(item['spazzola_principale'])}</td><td data-lbl="Cambio" class="font-mono">Ogni 6 – 12 mesi</td></tr>
                        <tr><td data-lbl="Componente" style="font-weight:700">Filtro Aria HEPA</td><td data-lbl="Specifica">{html.escape(item['filtro_hepa'])}</td><td data-lbl="Cambio" class="font-mono">Ogni 2 – 3 mesi</td></tr>
                        <tr><td data-lbl="Componente" style="font-weight:700">Sacchetti &amp; Panni Lavaggio</td><td data-lbl="Specifica">{html.escape(item['sacchetti_panni'])}</td><td data-lbl="Cambio" class="font-mono">Sacchetto 45-60 gg / Panni 3 mesi</td></tr>
                    </tbody></table>
                </div>

                <div class="tile-alert"><strong style="font-size:0.8rem;color:#991b1b;display:block;margin-bottom:0.25rem">Attenzione alla Versione del Modello</strong><p style="font-size:0.83rem;color:#7f1d1d">{html.escape(item['avviso_compatibilita'])}</p></div>
            </div>
            <aside class="sticky-side">{sidebar_html}</aside>
        </div>
        <div class="no-print" style="margin-top:2rem"><div class="cols-4">{get_related_grid(item, db)}</div></div>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_robot_battery_page(item, db, brands_list, batt_list, today_str):
    amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, awin_kit, awin_refurb = build_affiliate_links(item, suffix="batt")
    brand_slug = brand_key(item)
    d_name = format_device_name(item)
    batt_s = extract_batt_short(item["batteria_specifiche"])
    volt_s = extract_volt_value(item["batteria_specifiche"])
    mah_s = extract_mah_value(item["batteria_specifiche"])
    low_p, high_p = parse_price_range(item["fascia_prezzo_batteria"])
    canonical_url = f"{DOMINIO_SITO}/batteria-robot/{item['id']}/"

    title = f"Batteria di Ricambio {d_name} ({batt_s}): Voltaggio, Connettore e Prezzi ({today_str})"
    desc = f"Specifiche batteria Li-Ion per {d_name}: {item['batteria_specifiche']}. Guida alla sostituzione del pacco batteria e confronto prezzi online."

    schema_ctx = "https" + "://schema.org"
    schemas = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {"@type": "Product", "name": f"Batteria {d_name} ({batt_s})", "description": desc, "brand": {"@type": "Brand", "name": item["marca"]}, "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": low_p, "highPrice": high_p, "offerCount": "4", "availability": f"{schema_ctx}/InStock"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": d_name, "item": f"{DOMINIO_SITO}/modello/{item['id']}/"}, {"@type": "ListItem", "position": 3, "name": "Batteria Li-Ion", "item": canonical_url}]}
        ]
    }, ensure_ascii=False)

    sidebar_html = get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, canonical_url, suffix="batt", awin_kit=awin_kit, awin_refurb=awin_refurb)

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell">
        <nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.65rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}/">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}/">{html.escape(d_name)}</a> / <strong style="color:var(--text)">Batteria Li-Ion</strong></nav>
        <span class="tag tag-sky">PACCO BATTERIA LI-ION</span>
        <h1 class="font-display" style="font-size:1.9rem;font-weight:800;margin-top:0.6rem">Batteria di Ricambio {html.escape(d_name)}: <span class="font-mono" style="color:var(--sky-dark)">{html.escape(batt_s)}</span></h1>
        <p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">Ripristina l'autonomia originale di {html.escape(d_name)} verificando tensione nominale (<strong>{volt_s}V</strong>), capacità in mAh e polarità del connettore.</p>
        {get_device_nav_tabs(item, "batteria")}
    </div></section>

    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem">
        <div class="dash-grid">
            <div>
                <div class="panel" style="border:2px solid var(--sky);padding:1.35rem;margin-bottom:1.35rem">
                    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.65rem">
                        <span class="tag tag-sky">SPECIFICA ELETTRICA VERIFICATA</span>
                        <span class="font-mono" style="font-weight:800;color:var(--teal-dark)">{html.escape(item['fascia_prezzo_batteria'])}</span>
                    </div>
                    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-bottom:0.35rem">{html.escape(item['batteria_specifiche'])}</h2>
                    <p style="font-size:0.84rem;color:var(--muted);margin-bottom:1rem">Celle agli ioni di litio ad alta densità con circuito BMS integrato contro sovraccarico e surriscaldamento.</p>
                    <div class="cols-2">
                        <a href="{amz_bat}" target="_blank" rel="nofollow sponsored noopener" class="cta-amz">Batteria Compatibile su Amazon &rarr;</a>
                        <a href="{eby_bat}" target="_blank" rel="nofollow sponsored noopener" class="cta-eby">Confronta su eBay.it &rarr;</a>
                    </div>
                </div>

                {get_model_store_table(item, amz_bat, eby_bat, title=f"Batteria {batt_s} per {d_name}", query=f"batteria ricambio {d_name} {batt_s}", suffix="batt")}

                <div class="data-box">
                    <div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Parametri Tecnici Pacco Batteria</strong></div>
                    <table class="data-tbl"><tbody>
                        <tr><th style="width:36%">Dispositivo</th><td style="font-weight:700">{html.escape(d_name)}</td></tr>
                        <tr><th>Specifica Batteria</th><td class="font-mono" style="font-weight:700;color:var(--sky-dark)">{html.escape(item['batteria_specifiche'])}</td></tr>
                        <tr><th>Tensione Nominale</th><td class="font-mono">{volt_s}V DC (Non montare batterie con voltaggio diverso)</td></tr>
                        <tr><th>Capacità di Riferimento</th><td class="font-mono">{mah_s} mAh (compatibile anche con tagli maggiorati da {mah_s + 1200} mAh)</td></tr>
                    </tbody></table>
                </div>

                <div class="panel" style="padding:1.45rem">
                    <h2 class="font-display" style="font-size:1.15rem;font-weight:800;margin-bottom:0.75rem">Sostituzione Sicura della Batteria (5 Minuti)</h2>
                    <div class="tile-soft" style="margin-bottom:0.65rem;font-size:0.85rem"><strong>1. Spegni completamente il dispositivo:</strong> Tieni premuto il tasto di accensione per 5 secondi finché i LED non si spengono e scollega dalla base.</div>
                    <div class="tile-soft" style="margin-bottom:0.65rem;font-size:0.85rem"><strong>2. Apri il vano inferiore:</strong> Svita le viti del coperchio batteria sul fondo della scocca, solleva il vecchio pacco e premi la linguetta del connettore per sfilarlo senza tirare i fili.</div>
                    <div class="tile-soft" style="font-size:0.85rem"><strong>3. Prima carica completa:</strong> Inserisci la nuova batteria, richiudi il coperchio e lascia il dispositivo sulla base per 4 ore prima del primo ciclo di pulizia.</div>
                </div>
            </div>
            <aside class="sticky-side">{sidebar_html}</aside>
        </div>
        <div class="no-print" style="margin-top:2rem"><div class="cols-4">{get_related_grid(item, db)}</div></div>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_guide_page(item, db, brands_list, batt_list, today_str):
    amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, awin_kit, awin_refurb = build_affiliate_links(item, suffix="guida")
    brand_slug = brand_key(item)
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    steps = item["guida_passi_ai"]
    canonical_url = f"{DOMINIO_SITO}/guida/manutenzione-{item['id']}/"

    title = f"Guida Manutenzione e Cambio Ricambi {d_name} - Procedura {today_str}"
    desc = f"Come sostituire spazzole, filtro HEPA, panni e batteria su {d_name} ({oem_s}) e azzerare i contatori dell'app."
    schema_ctx = "https" + "://schema.org"
    schemas = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "HowTo", "name": title, "description": desc, "step": [{"@type": "HowToStep", "name": s["name"], "text": s["text"]} for s in steps]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": d_name, "item": f"{DOMINIO_SITO}/modello/{item['id']}/"}, {"@type": "ListItem", "position": 3, "name": "Guida Manutenzione", "item": canonical_url}]}]}, ensure_ascii=False)
    steps_html = "".join([f'<div class="tile-soft" style="display:flex;gap:0.9rem;margin-bottom:0.85rem"><div class="logo-icon font-mono" style="width:2.1rem;height:2.1rem;font-size:0.78rem;font-weight:800;flex-shrink:0">0{i}</div><div><h3 style="font-size:0.95rem;font-weight:800">{html.escape(s["name"])}</h3><p style="font-size:0.85rem;color:var(--muted);margin-top:0.3rem;line-height:1.6">{html.escape(s["text"])}</p></div></div>' for i, s in enumerate(steps, 1)])
    sidebar_html = get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, canonical_url, suffix="guide", awin_kit=awin_kit, awin_refurb=awin_refurb)

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.65rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}/">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}/">{html.escape(d_name)}</a> / <strong style="color:var(--text)">Guida Manutenzione</strong></nav><span class="tag tag-teal">PROCEDURA MANUTENZIONE</span><h1 class="font-display" style="font-size:1.85rem;font-weight:800;margin-top:0.6rem">Sostituzione Ricambi e Manutenzione {html.escape(d_name)}</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">{html.escape(item['sintomo_guasto_ai'])} Codice riferimento: <strong class="font-mono" style="color:var(--teal-dark)">{html.escape(oem_s)}</strong>.</p>{get_device_nav_tabs(item, "guida")}</div></section>
    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem">
        <div class="dash-grid">
            <div>
                <div class="panel" style="padding:1.5rem;margin-bottom:1.5rem">
                    <h2 class="font-display" style="font-size:1.2rem;font-weight:800;margin-bottom:1rem">Procedura Passo-Passo</h2>
                    {steps_html}
                    <div class="tile-alert" style="margin-top:1rem"><strong style="font-size:0.8rem;color:#991b1b;display:block;margin-bottom:0.25rem">Avvertenza Tecnica</strong><p style="font-size:0.82rem;color:#7f1d1d">{html.escape(item['avviso_compatibilita'])}</p></div>
                </div>
                <div class="panel" style="padding:1.4rem"><h3 style="font-size:0.95rem;font-weight:800;margin-bottom:0.4rem">Note del Laboratorio</h3><p style="font-size:0.86rem;color:var(--muted);line-height:1.65">{html.escape(item['nota_tecnica_ai'])}</p></div>
            </div>
            <aside class="sticky-side">{sidebar_html}</aside>
        </div>
        <div class="no-print" style="margin-top:2rem"><div class="cols-4">{get_related_grid(item, db)}</div></div>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_diagnosis_page(item, db, brands_list, batt_list, today_str):
    amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, awin_kit, awin_refurb = build_affiliate_links(item, suffix="diagnosi")
    brand_slug = brand_key(item)
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    canonical_url = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}/"
    title = f"Errori e Problemi {d_name}: Spazzola Bloccata, Filtro e Batteria ({today_str})"
    desc = f"Tabella diagnosi rapida per errori spazzola, calo aspirazione e problemi batteria su {d_name} ({oem_s})."
    rows = "".join([f'<tr><td data-lbl="Errore" style="font-weight:700;color:#991b1b;background:#fef2f2">{html.escape(e)}</td><td data-lbl="Causa" style="color:var(--muted)">{html.escape(c)}</td><td data-lbl="Soluzione" style="font-weight:700;color:#115e59">{html.escape(f)}</td></tr>' for e, c, f in get_diagnostic_rows(item)])
    sidebar_html = get_buy_sidebar(item, amz_kit, amz_kit_oem, eby_kit, amz_hepa, eby_hepa, amz_bat, eby_bat, amz_det, canonical_url, suffix="diag", awin_kit=awin_kit, awin_refurb=awin_refurb)

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, '<meta name="robots" content="index, follow">')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.65rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}/">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}/">{html.escape(d_name)}</a> / <strong style="color:var(--text)">Errori &amp; Diagnosi</strong></nav><span class="tag-red" style="padding:3px 9px;border-radius:999px;font-size:11px;font-weight:800">DIAGNOSI DISPOSITIVO</span><h1 class="font-display" style="font-size:1.85rem;font-weight:800;margin-top:0.6rem">Diagnosi Errori, Aspirazione e Batteria {html.escape(d_name)}</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">Individua la causa dell'anomalia su {html.escape(d_name)} (<strong class="font-mono" style="color:var(--teal-dark)">{html.escape(oem_s)}</strong>) e il ricambio risolutivo.</p>{get_device_nav_tabs(item, "diagnosi")}</div></section>
    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem">
        <div class="dash-grid">
            <div>
                <div class="data-box"><div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Tabella Errori e Interventi Risolutivi</strong></div><table class="data-tbl mob-stack"><thead><tr><th>Sintomo / Avviso App</th><th>Causa Tecnica</th><th>Ricambio Consigliato</th></tr></thead><tbody>{rows}</tbody></table></div>
                <div class="tile-alert" style="margin-bottom:1.25rem"><strong style="font-size:0.8rem;color:#991b1b;display:block;margin-bottom:0.25rem">Attenzione Compatibilità</strong><p style="font-size:0.83rem;color:#7f1d1d">{html.escape(item['avviso_compatibilita'])}</p></div>
            </div>
            <aside class="sticky-side">{sidebar_html}</aside>
        </div>
        <div class="no-print" style="margin-top:2rem"><div class="cols-4">{get_related_grid(item, db)}</div></div>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def _oem_for_meta(val):
    s = (val or "").strip()
    low = s.lower()
    if not s or "verificare" in low or "targhetta" in low or low in ("n/d", "nd", "none", "-", "n.d."):
        return ""
    return s


def _cat_copy(item):
    blob = " ".join([
        str(item.get("categoria", "")),
        str(item.get("id", "")),
        str(item.get("modello", "")),
        str(item.get("nome", "")),
    ]).lower()
    if any(k in blob for k in ("e-bike", "ebike", "biciclett", "bici elettr")):
        return {
            "t": "Batteria, Caricabatterie e Ricambi",
            "h": "Batteria, Caricabatterie e Ricambi",
            "kt": "Batteria, Connettori e Accessori",
            "kh": "Kit Batteria e Accessori",
            "d": "batteria compatibile, caricabatterie, connettori e ricambi",
            "sub": "Batteria e Accessori E-Bike",
            "is_robot": False,
        }
    if any(k in blob for k in ("tagliaerba", "rasaerba", "rasa-erba", "lawn", "mower", "automower", "landroid", "indego", "sileno")):
        return {
            "t": "Lame, Batteria e Ricambi",
            "h": "Lame, Batteria e Ricambi",
            "kt": "Lame, Cavo e Accessori",
            "kh": "Kit Lame e Manutenzione",
            "d": "lame di ricambio, batteria, guarnizioni e accessori compatibili",
            "sub": "Lame, Batteria e Accessori",
            "is_robot": False,
        }
    if any(k in blob for k in ("caff", "espresso", "magnifica", "ecam", "dedica", "dinamica", "eletta", "primadonna", "autentica", "etam", "saeco", "jura")):
        return {
            "t": "Filtri, Guarnizioni e Ricambi",
            "h": "Filtri, Guarnizioni e Ricambi",
            "kt": "Filtri, Guarnizioni e Manutenzione",
            "kh": "Kit Manutenzione e Ricambi",
            "d": "filtri, guarnizioni, kit manutenzione e ricambi compatibili",
            "sub": "Filtri, Guarnizioni e Manutenzione",
            "is_robot": False,
        }
    if any(k in blob for k in ("lavavet", "wv2", "wv5", "wv6", "wv 2", "wv 5", "wv 6")):
        return {
            "t": "Batteria, Gomme e Ricambi",
            "h": "Batteria, Gomme e Ricambi",
            "kt": "Panni, Detergenti e Ricambi",
            "kh": "Kit Ricambi e Accessori",
            "d": "batteria, gomme e accessori compatibili per la pulizia vetri",
            "sub": "Accessori e Ricambi Lavavetri",
            "is_robot": False,
        }
    if any(k in blob for k in ("wd3", "wd4", "wd5", "wd6", "bidon", "aspiratutto", "cenere")):
        return {
            "t": "Filtri, Sacchetti e Accessori",
            "h": "Filtri, Sacchetti e Accessori",
            "kt": "Filtri, Sacchetti e Accessori",
            "kh": "Kit Filtri, Sacchetti e Accessori",
            "d": "filtri, sacchetti, tubi e accessori compatibili",
            "sub": "Filtri, Sacchetti e Accessori",
            "is_robot": False,
        }
    if any(k in blob for k in ("lavapav", "floor one", "crosswave", "vapore", "vaporetto", "polti")):
        return {
            "t": "Rulli, Filtri e Ricambi",
            "h": "Rulli, Filtri e Ricambi",
            "kt": "Rulli, Panni e Filtri",
            "kh": "Kit Rulli, Panni e Filtri",
            "d": "rulli, filtri, panni e ricambi compatibili",
            "sub": "Rulli, Filtri e Panni",
            "is_robot": False,
        }
    if any(k in blob for k in ("ferro da stiro", "caldaia", "umidificator", "deumidif", "purificator")):
        return {
            "t": "Filtri e Ricambi Compatibili",
            "h": "Filtri e Ricambi Compatibili",
            "kt": "Filtri e Accessori",
            "kh": "Kit Filtri e Ricambi",
            "d": "filtri, accessori e ricambi compatibili",
            "sub": "Filtri e Ricambi",
            "is_robot": False,
        }
    if any(k in blob for k in ("scopa elettric", "scopa senza fili", "dyson", "samsung jet", "shark", "rowenta x-force", "lg cordzero")):
        return {
            "t": "Batteria, Filtri e Spazzole",
            "h": "Batteria, Filtri e Spazzole",
            "kt": "Spazzole, Filtri e Accessori",
            "kh": "Kit Spazzole e Filtri",
            "d": "batteria, filtri HEPA, spazzole e ricambi compatibili",
            "sub": "Batteria, Filtri HEPA e Spazzole",
            "is_robot": False,
        }
    return {
        "t": "Spazzole, Filtri e Batteria",
        "h": "Spazzole, Filtri HEPA e Batteria",
        "kt": "Spazzole, Filtri HEPA, Panni e Sacchetti",
        "kh": "Kit Spazzole, Filtri HEPA e Sacchetti",
        "d": "spazzole principali e laterali, filtri HEPA, sacchetti polvere e batteria",
        "sub": "Spazzole, Filtri HEPA & Panni/Sacchetti",
        "is_robot": True,
    }


def generate_brand_page(brand_info, brand_items, brands_list, batt_list, today_str):
    brand_name, brand_slug = brand_info["name"], brand_info["slug"]
    canonical_url = f"{DOMINIO_SITO}/marca/{brand_slug}/"
    title = f"Ricambi {brand_name}: Compatibilità e Kit per Modello"
    desc = f"Archivio compatibilità per i {len(brand_items)} modelli {brand_name}: kit manutenzione, filtri HEPA, sacchetti e batterie Li-Ion."
    schema_ctx = "https" + "://schema.org"
    bc_schema = json.dumps({"@context": schema_ctx, "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": brand_name, "item": canonical_url}]}, ensure_ascii=False)
    table_rows = ""
    for it in brand_items:
        d_name = format_device_name(it)
        table_rows += f'<tr><td data-lbl="Modello" style="font-weight:700"><a href="/modello/{it["id"]}/" style="color:var(--teal-dark)">{html.escape(d_name)}</a></td><td data-lbl="Sigla" class="font-mono" style="font-weight:700">{html.escape(clean_search_term(it["codice_oem"]))}</td><td data-lbl="Filtro">{html.escape(it["filtro_hepa"].split("(")[0].strip())}</td><td data-lbl="Batteria" class="font-mono">{html.escape(extract_batt_short(it["batteria_specifiche"]))}</td><td style="text-align:right"><a href="/modello/{it["id"]}/" class="pill-btn">Scheda &rarr;</a></td></tr>'
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{bc_schema}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.5rem"><a href="/">Catalogo</a> / <strong style="color:var(--teal-dark)">{html.escape(brand_name)}</strong></nav><h1 class="font-display" style="font-size:2rem;font-weight:800">Ricambi e Accessori {html.escape(brand_name)} per Modello</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">Tabella tecnica comparativa dei {len(brand_items)} modelli {html.escape(brand_name)} verificati.</p></div></section>
    <main class="shell" style="padding-top:1.75rem"><div class="data-box"><div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Modelli {html.escape(brand_name)} ({len(brand_items)})</strong></div><table class="data-tbl mob-stack"><thead><tr><th>Modello</th><th>Sigla OEM</th><th>Filtro HEPA</th><th>Batteria</th><th></th></tr></thead><tbody>{table_rows}</tbody></table></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_batt_hub_page(batt_entry, brands_list, batt_list, today_str):
    b_lbl, b_slug, items = batt_entry["label"], batt_entry["slug"], batt_entry["items"]
    canonical_url = f"{DOMINIO_SITO}/batteria/{b_slug}/"
    title = f"Batteria Robot Li-Ion {b_lbl}: Modelli Compatibili e Prezzi ({today_str})"
    desc = f"Elenco dei {len(items)} robot aspirapolvere e scope elettriche compatibili con pacco batteria {b_lbl}."
    schema_ctx = "https" + "://schema.org"
    bc_schema = json.dumps({"@context": schema_ctx, "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": "Batterie Li-Ion", "item": f"{DOMINIO_SITO}/problema/robot-non-torna-base-batteria-scarica/"}, {"@type": "ListItem", "position": 3, "name": b_lbl, "item": canonical_url}]}, ensure_ascii=False)
    amz_s = "https" + "://www.amazon.it/s?k="
    eby_s = "https" + "://www.ebay.it/sch/i.html?_nkw="
    q_b = qp(f"batteria robot aspirapolvere {b_lbl}")
    amz_u = f"{amz_s}{q_b}&tag={AMAZON_TAG}"
    eby_u = f"{eby_s}{q_b}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid=batt-{b_slug}&toolid=10001&mkevt=1"
    rows = "".join([f'<tr><td data-lbl="Modello" style="font-weight:700"><a href="/modello/{it["id"]}/" style="color:var(--teal-dark)">{html.escape(format_device_name(it))}</a></td><td data-lbl="Sigla" class="font-mono">{html.escape(it["codice_oem"])}</td><td data-lbl="Specifica" class="font-mono">{html.escape(it["batteria_specifiche"])}</td><td style="text-align:right"><a href="/modello/{it["id"]}/" class="pill-btn">Scheda &rarr;</a></td></tr>' for it in items])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{bc_schema}</script>')}</head><body>{get_navbar(today_str)}
    <main class="shell-narrow" style="padding-top:1.75rem"><div class="panel panel-accent"><div class="panel-hdr"><span class="tag tag-sky">SPECIFICA BATTERIA LI-ION</span><h1 class="font-display" style="font-size:1.85rem;font-weight:800;margin-top:0.6rem">Pacco Batteria <span class="font-mono" style="color:var(--sky-dark)">{html.escape(b_lbl)}</span></h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">Compatibile con {len(items)} modelli verificati nell'archivio.</p></div>
    <div class="panel-cnt"><div class="cols-2" style="margin-bottom:1.5rem"><a href="{amz_u}" target="_blank" rel="nofollow sponsored noopener" class="cta-amz">Cerca Batteria {html.escape(b_lbl)} su Amazon.it &rarr;</a><a href="{eby_u}" target="_blank" rel="nofollow sponsored noopener" class="cta-eby">Confronta su eBay.it &rarr;</a></div>
    <div class="data-box" style="margin-bottom:0"><div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Dispositivi Compatibili ({len(items)})</strong></div><table class="data-tbl mob-stack"><thead><tr><th>Modello</th><th>Sigla</th><th>Batteria</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_category_page(cat_slug, cat_meta, cat_items, brands_list, batt_list, today_str):
    canonical_url = f"{DOMINIO_SITO}/categoria/{cat_slug}/"
    title = f"{cat_meta['name']} - Archivio Tecnico {today_str}"
    schema_ctx = "https" + "://schema.org"
    bc_schema = json.dumps({"@context": schema_ctx, "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": cat_meta["short"], "item": canonical_url}]}, ensure_ascii=False)
    cards = "".join([render_device_card(it, "default") for it in cat_items])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(cat_meta['desc']), canonical_url, f'<script type="application/ld+json">{bc_schema}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.5rem"><a href="/">Catalogo</a> / <strong style="color:var(--teal-dark)">{cat_meta['short']}</strong></nav><h1 class="font-display" style="font-size:2rem;font-weight:800">{cat_meta['name']}</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem">{cat_meta['desc']} ({len(cat_items)} modelli).</p></div></section>
    <main class="shell" style="padding-top:1.75rem"><div class="cols-3">{cards}</div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def generate_problem_hub_page(prob_slug, prob_meta, db, brands_list, batt_list, today_str):
    canonical_url = f"{DOMINIO_SITO}/problema/{prob_slug}/"
    title = f"{prob_meta['title']} ({today_str}) - {NOME_PORTALE}"
    schema_ctx = "https" + "://schema.org"
    bc_schema = json.dumps({"@context": schema_ctx, "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": prob_meta["short"], "item": canonical_url}]}, ensure_ascii=False)
    rows = "".join([f'<tr><td data-lbl="Modello" style="font-weight:700"><a href="/modello/{it["id"]}/" style="color:var(--teal-dark)">{html.escape(format_device_name(it))}</a></td><td data-lbl="Filtro">{html.escape(it["filtro_hepa"].split("(")[0].strip())}</td><td data-lbl="Batteria" class="font-mono">{html.escape(extract_batt_short(it["batteria_specifiche"]))}</td><td style="text-align:right"><a href="/modello/{it["id"]}/" class="pill-btn">Scheda &rarr;</a></td></tr>' for it in db[:80]])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(prob_meta['desc']), canonical_url, f'<script type="application/ld+json">{bc_schema}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><span class="tag tag-teal">GUIDA MANUTENZIONE</span><h1 class="font-display" style="font-size:1.95rem;font-weight:800;margin-top:0.6rem">{html.escape(prob_meta['title'])}</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.45rem;max-width:50rem">{html.escape(prob_meta['desc'])}</p></div></section>
    <main class="shell" style="padding-top:1.75rem"><div class="data-box"><div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">Modelli Verificati ({len(db)})</strong></div><table class="data-tbl mob-stack"><thead><tr><th>Dispositivo</th><th>Filtro HEPA</th><th>Batteria</th><th></th></tr></thead><tbody>{rows}</tbody></table></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


RICAMBI_HUBS = {
    "spazzole": {"short": "Spazzole", "h1": "Spazzole Ricambio per Robot e Scope: Centrali e Laterali", "desc": "Hub spazzole di ricambio per robot aspirapolvere e scope senza fili: rulli centrali e spazzole laterali per ogni modello verificato.", "intro": "Rullo centrale e spazzole laterali si consumano con l'uso: sostituiscile ogni 6-12 mesi. Scegli il modello e apri la ricerca già mirata.", "part": "spazzola ricambio", "generic": "spazzola laterale ricambio robot aspirapolvere", "kind": "pulizia"},
    "filtri-hepa": {"short": "Filtri HEPA", "h1": "Filtri HEPA di Ricambio per Robot e Scope Senza Fili", "desc": "Hub filtri HEPA di ricambio: classe filtro e ricerca mirata Marca Modello per robot aspirapolvere e scope.", "intro": "Il filtro HEPA va lavato ogni mese e sostituito ogni 3-6 mesi per mantenere la potenza di aspirazione.", "part": "filtro hepa", "generic": "filtro hepa ricambio robot aspirapolvere", "kind": "pulizia"},
    "batterie": {"short": "Batterie", "h1": "Batterie di Ricambio Li-Ion: Codice e Specifiche per Modello", "desc": "Hub batterie di ricambio Li-Ion per robot, scope, tagliaerba ed e-bike: tensione, capacità e ricerca mirata sugli store.", "intro": "Verifica codice, tensione, capacità e connettore sull'etichetta della batteria originale prima dell'acquisto.", "part": "batteria ricambio", "generic": "batteria ricambio li-ion robot aspirapolvere", "kind": "batterie"},
    "panni": {"short": "Panni", "h1": "Panni Mop e Microfibra di Ricambio per Robot Lavapavimenti", "desc": "Hub panni mop e microfibra di ricambio per robot lavapavimenti e scope lavapavimenti, con ricerca mirata per modello.", "intro": "I panni mop vanno sostituiti ogni 3-6 mesi per evitare aloni e cattivi odori.", "part": "panni mop", "generic": "panni mop ricambio robot lavapavimenti", "kind": "pulizia"},
}


def _hub_applies(item, kind):
    c = item["categoria"].lower()
    if "caffè" in c or "caffe" in c:
        return False
    if kind == "pulizia":
        return not ("tagliaerba" in c or "e-bike" in c or "ebike" in c)
    return True


def generate_ricambi_hub_page(slug, meta, db, brands_list, batt_list, today_str):
    canonical_url = f"{DOMINIO_SITO}/ricambi/{slug}/"
    title = f"{meta['h1']} ({verified_label()})"
    schema_ctx = "https" + "://schema.org"
    bc_schema = json.dumps({"@context": schema_ctx, "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": meta["short"], "item": canonical_url}]}, ensure_ascii=False)
    rows = ""
    for it in db:
        if not _hub_applies(it, meta["kind"]):
            continue
        d_name = format_device_name(it)
        q = f"{d_name} {meta['part']}"
        spec = it["batteria_specifiche"] if slug == "batterie" else (it["filtro_hepa"] if slug == "filtri-hepa" else (it["spazzola_principale"] if slug == "spazzole" else it["sacchetti_panni"]))
        amz = clean_aff_url(amazon_search_url(q)) if AMAZON_ENABLED else ""
        eby = clean_aff_url(ebay_search_url(q, f"{it['id']}-hub-{slug}")) if EBAY_ENABLED else ""
        btns = (_aff_btn(amz, "cta-amz", "Amazon") if amz else "") + (_aff_btn(eby, "cta-eby", "eBay") if eby else "")
        rows += f'<tr><td data-lbl="Modello" style="font-weight:700"><a href="/modello/{it["id"]}/" style="color:var(--teal-dark)">{html.escape(d_name)}</a></td><td data-lbl="Dato">{html.escape(spec)}</td><td style="text-align:right"><div style="display:flex;gap:0.4rem;justify-content:flex-end;flex-wrap:wrap">{btns}</div></td></tr>'
    others = " &middot; ".join(f'<a href="/ricambi/{s}/">{m["short"]}</a>' for s, m in RICAMBI_HUBS.items() if s != slug)
    g_amz = clean_aff_url(amazon_search_url(meta["generic"])) if AMAZON_ENABLED else ""
    g_eby = clean_aff_url(ebay_search_url(meta["generic"], f"hub-{slug}")) if EBAY_ENABLED else ""
    g_btns = (_aff_btn(g_amz, "cta-amz", "Cerca su Amazon") if g_amz else "") + (_aff_btn(g_eby, "cta-eby", "Cerca su eBay") if g_eby else "")
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(meta['desc']), canonical_url, f'<script type="application/ld+json">{bc_schema}</script>')}</head><body>{get_navbar(today_str)}
    <section class="sub-hero"><div class="shell"><nav style="font-size:0.75rem;color:var(--muted);margin-bottom:0.5rem"><a href="/">Catalogo</a> / <strong style="color:var(--teal-dark)">{meta['short']}</strong></nav><h1 class="font-display" style="font-size:2rem;font-weight:800">{html.escape(meta['h1'])}</h1><p style="color:var(--muted);font-size:0.9rem;margin-top:0.4rem;max-width:52rem">{html.escape(meta['intro'])}</p><p style="font-size:0.75rem;color:var(--muted);margin-top:0.4rem">Verificato {verified_label()}</p></div></section>
    <main class="shell" style="padding-top:1.75rem;padding-bottom:2rem"><div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.25rem">{g_btns}</div>
    <div class="data-box"><div class="data-hdr"><strong style="font-size:0.78rem;text-transform:uppercase">{meta['short']} per modello</strong></div><table class="data-tbl mob-stack"><thead><tr><th>Modello</th><th>Dato tecnico</th><th></th></tr></thead><tbody>{rows}</tbody></table></div>
    <p class="aff-note">{AFFILIATE_DISCLAIMER}</p><p style="font-size:0.82rem;margin-top:1rem"><strong>Altri ricambi:</strong> {others}</p><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""


def _write_marca_index_page(brands_list, site_domain, site_name, unit_label, disclaimer_text=""):
    import html as _h
    sorted_brands = sorted(brands_list, key=lambda b: b["name"].lower())
    cards = "".join(
        f'<a href="/marca/{_h.escape(b["slug"], quote=True)}/" '
        'style="display:flex;justify-content:space-between;align-items:center;padding:14px 16px;'
        'background:#1e293b;border:1px solid #334155;border-radius:10px;color:#f8fafc;'
        'text-decoration:none;font-weight:600;gap:10px;">'
        f'<span>{_h.escape(b["name"])}</span>'
        '<span style="font-size:12px;color:#cbd5e1;background:#0f172a;padding:3px 8px;'
        f'border-radius:999px;white-space:nowrap;">{b["count"]} {unit_label}</span></a>'
        for b in sorted_brands
    )
    disc_block = (
        '<footer style="max-width:1120px;margin:0 auto;padding:18px 18px 36px;'
        'border-top:1px solid #334155;font-size:12px;color:#94a3b8;line-height:1.6;">'
        f'<p style="margin:0;">{_h.escape(disclaimer_text)}</p></footer>'
        if disclaimer_text else ""
    )
    page_title = f"Tutte le Marche | {site_name}"
    page_desc = (
        f"Elenco completo delle {len(sorted_brands)} marche disponibili su {site_name} "
        "con accesso diretto a guide, codici e ricambi compatibili."
    )
    canonical = f"{site_domain}/marca/"
    doc = (
        '<!DOCTYPE html><html lang="it"><head>'
        '<meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        f'<title>{_h.escape(page_title)}</title>'
        f'<meta name="description" content="{_h.escape(page_desc, quote=True)}">'
        f'<link rel="canonical" href="{_h.escape(canonical, quote=True)}">'
        '</head><body style="margin:0;background:#0f172a;color:#f8fafc;'
        'font-family:system-ui,-apple-system,sans-serif;line-height:1.5;">'
        '<main style="max-width:1120px;margin:0 auto;padding:28px 18px 32px;">'
        '<nav style="font-size:13px;color:#94a3b8;margin-bottom:14px;">'
        '<a href="/" style="color:#fb923c;text-decoration:none;">Catalogo</a> / Marche</nav>'
        '<h1 style="margin:0 0 8px;font-size:28px;">Tutte le marche</h1>'
        f'<p style="margin:0 0 22px;color:#cbd5e1;font-size:15px;">{_h.escape(page_desc)}</p>'
        f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;">{cards}</div>'
        f'</main>{disc_block}</body></html>'
    )
    write_dir_html("marca", doc)


def _ensure_marca_in_sitemap(site_domain, out_dir):
    import os as _os
    sm = _os.path.join(out_dir, "sitemap.xml")
    if not _os.path.isfile(sm):
        return
    txt = open(sm, encoding="utf-8").read()
    loc = f"{site_domain}/marca/"
    if "<urlset" in txt and f"<loc>{loc}</loc>" not in txt and "</urlset>" in txt:
        txt = txt.replace("</urlset>", f"<url><loc>{loc}</loc></url>\n</urlset>", 1)
        with open(sm, "w", encoding="utf-8") as f:
            f.write(txt)


def generate_static_pages(brands_map, brands_list, batt_list, total_models, today_str):
    for folder, fname, content in [
        ("metodo-di-verifica", "index.html", f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Protocollo di Verifica Tecnica - {NOME_PORTALE}", "Come verifichiamo codici OEM, classe filtri HEPA, sacchetti base e batterie Li-Ion.", f"{DOMINIO_SITO}/metodo-di-verifica/")}</head><body>{get_navbar(today_str)}<main class="shell-narrow" style="padding-top:2rem"><div class="panel panel-accent panel-cnt" style="font-size:0.9rem;color:var(--muted);line-height:1.7"><h1 class="font-display" style="font-size:1.9rem;color:var(--text);margin-bottom:0.6rem">Protocollo di Verifica Tecnica {NOME_PORTALE}</h1><p style="margin-bottom:1rem">Archivio attivo: <strong>{total_models} modelli verificati</strong> (aggiornato al {today_str}). Ogni scheda incrocia sigle scocca, dimensioni dei collari dei sacchetti polvere, classe filtrante HEPA E11/H13 e specifiche dei pacchi batteria Li-Ion.</p><p style="margin-bottom:1rem">Ogni riferimento viene confrontato con le etichette sotto scocca e le versioni commerciali (Standard, Plus, Pro, Max, Ultra e Omni) per evitare incompatibilità tra serbatoi e basi autosvuotanti.</p><div class="tile-teal"><strong style="color:#115e59">Segnalazioni tecniche:</strong> <a href="mailto:{CONTACT_EMAIL}" class="font-mono" style="text-decoration:underline">{CONTACT_EMAIL}</a></div></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""),
        ("privacy-e-note-legali", "index.html", f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Privacy Policy e Note Legali - {NOME_PORTALE}", "Informativa privacy, uso descrittivo marchi e trasparenza affiliazione.", f"{DOMINIO_SITO}/privacy-e-note-legali/")}</head><body>{get_navbar(today_str)}<main class="shell-narrow" style="padding-top:2rem"><div class="panel panel-accent panel-cnt" style="font-size:0.9rem;color:var(--muted);line-height:1.7"><h1 class="font-display" style="font-size:1.9rem;color:var(--text);margin-bottom:0.75rem">Privacy Policy e Note Legali</h1><div class="tile-warn" style="margin-bottom:1rem"><strong style="color:#92400e">{AFFILIATE_DISCLAIMER}</strong></div><p style="margin-bottom:0.75rem">I marchi citati appartengono ai rispettivi proprietari e sono utilizzati esclusivamente a scopo descrittivo per identificare la compatibilità dei ricambi ai sensi dell'Art. 21 del Codice della Proprietà Industriale.</p><p style="margin-bottom:0.75rem"><strong>Cookie e Tracciamento:</strong> il portale è generato in modo statico e non installa cookie di profilazione proprietari. Cliccando sui pulsanti verso gli store partner (Amazon, eBay, Awin), i rispettivi siti possono impostare cookie tecnici di attribuzione affiliazione secondo le loro informative.</p><p>Per richieste o segnalazioni: <a href="mailto:{CONTACT_EMAIL}" class="font-mono" style="text-decoration:underline">{CONTACT_EMAIL}</a></p></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
<div style="max-width:72ch;margin:1.25rem auto 0;padding:1rem 1.25rem;border:1px solid rgba(148,163,184,0.28);border-radius:10px;font-size:0.92rem;line-height:1.6;"><strong>Titolare e Gestore del sito:</strong> Simone Scicchitani (progetto editoriale indipendente; per contatti e richieste privacy fare riferimento all&rsquo;indirizzo email indicato in questa pagina).<br><strong>Hosting e dati tecnici:</strong> il sito &egrave; statico, non utilizza script di tracciamento di terze parti n&eacute; cookie di profilazione ed &egrave; erogato tramite Cloudflare Pages (i log tecnici di accesso, come indirizzo IP e user-agent, sono trattati da Cloudflare secondo la relativa informativa privacy).</div></main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>"""),
        ("", "404.html", f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Pagina Non Trovata (404) - {NOME_PORTALE}", "Cerca il modello nel catalogo aggiornato.", f"{DOMINIO_SITO}/404.html", '<meta name="robots" content="noindex">')}</head><body>{get_navbar(today_str)}<main class="shell-narrow" style="padding-top:2.5rem"><div class="panel panel-danger panel-cnt" style="text-align:center"><span class="tag-red" style="padding:3px 9px;border-radius:999px;font-size:11px;font-weight:800">ERRORE 404</span><h1 class="font-display" style="font-size:1.85rem;margin:0.75rem 0 0.4rem">Scheda Modello Non Trovata</h1><p style="color:var(--muted);font-size:0.9rem;margin-bottom:1.25rem">Torna al configuratore principale per cercare marca, modello o sigla ricambio.</p><a href="/" class="cta-teal" style="display:inline-flex">Torna alla Homepage &rarr;</a></div><div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>""")
    ]:
        out_dir = os.path.join(OUTPUT_DIR, folder) if folder else OUTPUT_DIR
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as f:
            f.write(content)

    sections = ""
    for b in brands_list:
        lis = ""
        for it in brands_map[b["slug"]]["items"]:
            extra_links = f'<a href="/kit-ricambi/{it["id"]}/" style="color:var(--teal-dark);margin-right:0.75rem">Kit</a><a href="/batteria-robot/{it["id"]}/" style="color:var(--sky-dark);margin-right:0.75rem">Batteria</a>'
            lis += f'<li style="padding:0.5rem 0;border-bottom:1px solid var(--border);display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;font-size:0.82rem"><a href="/modello/{it["id"]}/" style="font-weight:700">{html.escape(format_device_name(it))} <span class="font-mono" style="color:var(--teal-dark)">({html.escape(clean_search_term(it["codice_oem"]))})</span></a><span>{extra_links}<a href="/diagnosi/errori-{it["id"]}/" style="color:var(--crimson);margin-right:0.75rem">Errori</a><a href="/guida/manutenzione-{it["id"]}/" style="color:var(--text);font-weight:600">Guida &rarr;</a></span></li>'
        sections += f'<div class="panel panel-cnt" style="margin-bottom:1rem"><div style="display:flex;justify-content:space-between;padding-bottom:0.65rem;border-bottom:1px solid var(--border);margin-bottom:0.45rem"><h2 class="font-display" style="font-size:1.1rem;font-weight:800"><a href="/marca/{b["slug"]}/">{html.escape(b["name"])}</a></h2><span class="tag">{b["count"]} modelli</span></div><ul>{lis}</ul></div>'
    map_dir = os.path.join(OUTPUT_DIR, "mappa-completa")
    os.makedirs(map_dir, exist_ok=True)
    with open(os.path.join(map_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Mappa Completa Catalogo ({today_str}) - {NOME_PORTALE}", "Indice completo di robot aspirapolvere, scope elettriche, kit ricambi e batterie.", f"{DOMINIO_SITO}/mappa-completa/")}</head><body>{get_navbar(today_str)}<section class="sub-hero"><div class="shell"><h1 class="font-display" style="font-size:2rem;font-weight:800">Indice Completo Robot Aspirapolvere, Scope e Ricambi</h1></div></section><main class="shell" style="padding-top:1.75rem">{sections}<div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>{get_footer(brands_list, batt_list)}{COMMON_JS}</body></html>""")


def render_device_card(item, mode="default"):
    cat_g = get_cat_group(item["categoria"])
    b_slug = brand_key(item)
    d_name = format_device_name(item)
    oem_s = clean_search_term(item["codice_oem"])
    hepa_s = item["filtro_hepa"].split("(")[0].strip()
    batt_s = extract_batt_short(item["batteria_specifiche"])
    search_blob = html.escape(f"{item['marca'].lower()} {d_name.lower()} {oem_s.lower()} {hepa_s.lower()} {batt_s.lower()} {item['categoria'].lower()}")
    badge = '<span class="tag tag-teal" style="font-size:10px">NUOVO</span>' if mode == "new" else f'<span class="font-mono" style="font-size:11px;font-weight:700;color:var(--teal-dark)">{html.escape(item["fascia_prezzo_kit"])}</span>'
    cls = "v-card" if mode == "new" else "v-card model-card"
    return f"""<a href="/modello/{item["id"]}/" class="{cls}" data-cat="{cat_g}" data-brand="{b_slug}" data-search="{search_blob}">
        <div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;margin-bottom:0.55rem">
                <span class="tag" style="font-size:10px">{html.escape(item["marca"])}</span>
                {badge}
            </div>
            <h3 class="font-display" style="font-size:1.02rem;font-weight:800;line-height:1.28">{html.escape(d_name)}</h3>
            <p style="font-size:0.75rem;color:var(--muted);margin-top:0.2rem">{html.escape(item["categoria"])}</p>
        </div>
        <div style="margin-top:0.95rem;padding-top:0.75rem;border-top:1px solid var(--border);display:flex;flex-direction:column;gap:0.35rem;font-size:0.75rem">
            <div style="display:flex;justify-content:space-between;gap:0.5rem"><span style="color:var(--muted)">Sigla:</span><span class="font-mono" style="font-weight:700;color:var(--teal-dark)">{html.escape(oem_s)}</span></div>
            <div style="display:flex;justify-content:space-between;gap:0.5rem"><span style="color:var(--muted)">Filtro:</span><span style="font-weight:600;text-align:right">{html.escape(hepa_s[:28])}</span></div>
            <div style="display:flex;justify-content:space-between;gap:0.5rem"><span style="color:var(--muted)">Batteria:</span><span class="font-mono" style="font-weight:600">{html.escape(batt_s)}</span></div>
        </div>
    </a>"""



SEARCH_JS = r"""
const SEARCH_INDEX = __INDEX__;
function normQ(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9\/.+ ]+/g, ' ').replace(/\s+/g, ' ').trim(); }
function matchQ(hay, q) { var h = normQ(hay), t = normQ(q).split(' '); for (var i = 0; i < t.length; i++) { if (t[i] && h.indexOf(t[i]) < 0) return false; } return true; }
function escQ(s) { return String(s).replace(/[&<>"]/g, function(c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
function instantSuggest() {
    var box = document.getElementById('sgBox'), inp = document.getElementById('searchInput');
    if (!box || !inp) return;
    if (normQ(inp.value).length < 2) { box.classList.add('hidden'); box.innerHTML = ''; return; }
    var out = [];
    for (var i = 0; i < SEARCH_INDEX.length && out.length < 8; i++) { if (matchQ(SEARCH_INDEX[i][5], inp.value)) out.push(SEARCH_INDEX[i]); }
    box.innerHTML = out.length ? out.map(function(r) { return '<a class="sg-item" href="/modello/' + r[0] + '/"><strong>' + escQ(r[1]) + '</strong><span class="sg-oem">' + escQ(r[2]) + '</span></a>'; }).join('') : '<div class="sg-empty">Nessun risultato: prova con marca, modello o codice OEM.</div>';
    box.classList.remove('hidden');
}
"""


def generate_index_page(db, brands_map, brands_list, batt_list, today_str):
    hot_items = [x for x in db if any(k in format_device_name(x).lower() for k in BESTSELLER_KEYWORDS)][:10]
    if not hot_items:
        hot_items = db[:10]
    hot_rows = "".join([
        f'<tr><td data-lbl="Modello" style="font-weight:700"><a href="/modello/{it["id"]}/" style="color:var(--text)">{html.escape(format_device_name(it))}</a><span style="display:block;font-size:11px;color:var(--muted);font-weight:500">{html.escape(it["categoria"])}</span></td>'
        f'<td data-lbl="Sigla" class="font-mono" style="font-weight:700;color:var(--teal-dark)">{html.escape(clean_search_term(it["codice_oem"]))}</td>'
        f'<td data-lbl="Filtro">{html.escape(it["filtro_hepa"].split("(")[0].strip())}</td>'
        f'<td data-lbl="Batteria" class="font-mono">{html.escape(extract_batt_short(it["batteria_specifiche"]))}</td>'
        f'<td style="text-align:right"><a href="/modello/{it["id"]}/" class="cta-teal" style="display:inline-flex;padding:0.42rem 0.75rem;font-size:0.75rem">Apri &rarr;</a></td></tr>'
        for it in hot_items
    ])
    recent_cards = "".join([render_device_card(it, "new") for it in reversed(db[-3:])])
    all_cards = "".join([render_device_card(it, "default") for it in db])
    sorted_brands = sorted(brands_list, key=lambda x: x["name"].lower())
    brand_opts = "".join([f'<option value="{b["slug"]}">{html.escape(b["name"])} ({b["count"]})</option>' for b in sorted_brands])
    brand_pills = "".join([f'<a href="/marca/{b["slug"]}/" class="pill-dark">{html.escape(b["name"])} ({b["count"]})</a>' for b in brands_list[:10]])
    batt_pills = "".join([f'<a href="/batteria/{b["slug"]}/" class="pill-dark font-mono">{html.escape(b["label"])}</a>' for b in batt_list[:6]])

    brand_models_data = {}
    for b in sorted_brands:
        b_sl = b["slug"]
        brand_models_data[b_sl] = [
            {"id": it["id"], "name": format_device_name(it), "oem": clean_search_term(it["codice_oem"])}
            for it in sorted(brands_map[b_sl]["items"], key=lambda x: format_device_name(x).lower())
        ]
    brand_models_json = json.dumps(brand_models_data, ensure_ascii=False).replace("</", "<\\/")
    search_index = [[it["id"], format_device_name(it), clean_search_term(it["codice_oem"]), it["marca"], brand_key(it), f'{it["marca"]} {format_device_name(it)} {it["codice_oem"]} {it["filtro_hepa"]} {it["batteria_specifiche"]} {it["categoria"]}'] for it in db]
    search_js = SEARCH_JS.replace("__INDEX__", json.dumps(search_index, ensure_ascii=False).replace("</", "<\\/"))
    all_brand_links = "".join([f'<a href="/marca/{b["slug"]}/" class="brand-chip">{html.escape(b["name"])}<span>{b["count"]} modelli</span></a>' for b in sorted_brands])

    schema_ctx = "https" + "://schema.org"
    ws_schema = json.dumps({"@context": schema_ctx, "@type": "WebSite", "name": NOME_PORTALE, "url": f"{DOMINIO_SITO}/", "inLanguage": "it-IT"}, ensure_ascii=False)
    extra = f'<link rel="alternate" type="application/rss+xml" title="{NOME_PORTALE} RSS" href="{DOMINIO_SITO}/feed.xml"><script type="application/ld+json">{ws_schema}</script>'
    head = get_head_assets(f"Ricambi Robot Aspirapolvere, Filtri HEPA e Batterie ({today_str}) | {NOME_PORTALE}", "Archivio tecnico indipendente di spazzole, filtri HEPA, sacchetti polvere e batterie Li-Ion per Roborock, Dreame, Roomba, Xiaomi, Dyson e Tineco.", f"{DOMINIO_SITO}/", extra)

    return f"""<!DOCTYPE html><html lang="it"><head>{head}</head><body>{get_navbar(today_str)}
    <section class="lab-hero"><div class="shell">
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.9rem">
            <span class="tag-mint" style="padding:3px 9px;border-radius:999px;font-size:11px;font-weight:800">CONFIGURATORE RICAMBI SMART HOME</span>
            <span class="pill-dark font-mono" style="border-radius:999px">{len(db)} MODELLI &middot; {len(brands_list)} MARCHI</span>
        </div>
        <h1 class="font-display" style="font-size:2.3rem;font-weight:800;max-width:48rem;line-height:1.12;letter-spacing:-0.03em">Trova subito spazzole, filtri HEPA, sacchetti e batteria per il tuo robot.</h1>
        <p style="color:#cbd5e1;font-size:0.96rem;margin-top:0.7rem;max-width:44rem">Compatibilità verificata per sigla scocca, rulli anti-groviglio, sacchetti base autosvuotante e pacchi batteria Li-Ion 14.4V / 25.2V.</p>

        <div class="config-box">
            <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#5eead4;margin-bottom:0.6rem">Ricerca Guidata per Dispositivo (2 Clic)</div>
            <div class="config-grid">
                <select id="cfgBrand" onchange="updateCfgModels()" class="cfg-select">
                    <option value="">1. Scegli Marca ({len(sorted_brands)})...</option>
                    {brand_opts}
                </select>
                <select id="cfgModel" class="cfg-select" disabled style="opacity:0.75">
                    <option value="">2. Scegli Modello...</option>
                </select>
                <button type="button" onclick="goCfgDevice()" class="cta-teal" style="padding:0.85rem 1.35rem;font-size:0.9rem;white-space:nowrap">Vedi Ricambi &rarr;</button>
            </div>
            <div style="margin-top:0.85rem;padding-top:0.85rem;border-top:1px solid rgba(255,255,255,0.12)">
                <input type="text" id="searchInput" oninput="filterModels();instantSuggest()" autocomplete="off" aria-label="Cerca modello, marca o codice OEM" placeholder="Oppure cerca per modello, codice scocca o voltaggio (es. S8 Pro Ultra, L10s Ultra, V15, 5200mAh)..." class="search-field"><div id="sgBox" class="sg-box hidden" role="listbox"></div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-top:0.85rem;align-items:center"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#94a3b8">Marchi:</span>{brand_pills}</div>
            <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-top:0.5rem;align-items:center"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#94a3b8">Batterie:</span>{batt_pills}</div>
        </div>
    </div></section>

    <main class="shell" style="padding-top:1.75rem">
        <section style="margin-bottom:2.25rem">
            <div class="cols-4">
                <a href="/problema/errore-spazzola-principale-bloccata/" class="cat-tile"><div class="cat-ico"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" d="M4 12h16M7 8v8M12 8v8M17 8v8"/></svg></div><div><strong style="font-size:0.88rem;display:block">Spazzole &amp; Rulli</strong><span style="font-size:0.75rem;color:var(--muted)">Gomma anti-groviglio e laterali</span></div></a>
                <a href="/problema/calo-aspirazione-filtro-hepa-intasato/" class="cat-tile"><div class="cat-ico" style="background:#f0f9ff;color:var(--sky-dark);border-color:#bae6fd"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="14" rx="2"/><path d="M8 5v14M12 5v14M16 5v14"/></svg></div><div><strong style="font-size:0.88rem;display:block">Filtri HEPA E11/H13</strong><span style="font-size:0.75rem;color:var(--muted)">Lavabili e ad alta ritenzione</span></div></a>
                <a href="/problema/sacchetti-base-autosvuotante-panni-lavaggio/" class="cat-tile"><div class="cat-ico" style="background:#fffbeb;color:var(--amber);border-color:#fde68a"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M6 7h12l-1 12H7L6 7zM9 7V5h6v2"/></svg></div><div><strong style="font-size:0.88rem;display:block">Sacchetti &amp; Panni</strong><span style="font-size:0.75rem;color:var(--muted)">Basi Ultra/Omni e microfibra</span></div></a>
                <a href="/problema/robot-non-torna-base-batteria-scarica/" class="cat-tile"><div class="cat-ico" style="background:#f5f5f4;color:var(--text);border-color:#d6d3d1"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="3" y="7" width="16" height="10" rx="2"/><path d="M21 10v4M8 12h4"/></svg></div><div><strong style="font-size:0.88rem;display:block">Batterie Li-Ion</strong><span style="font-size:0.75rem;color:var(--muted)">Pacchi 14.4V – 25.2V mAh</span></div></a>
            </div>
        </section>

        <section id="hubRicambi" style="margin-bottom:2.25rem">
            <h2 class="font-display" style="font-size:1.25rem;font-weight:800;margin-bottom:0.7rem">Ricambi per Categoria</h2>
            <div class="cols-4">{"".join(f'<a href="/ricambi/{s}/" class="cat-tile"><div><strong style="font-size:0.9rem;display:block">{m["short"]}</strong><span style="font-size:0.75rem;color:var(--muted)">Tutti i modelli &rarr;</span></div></a>' for s, m in RICAMBI_HUBS.items())}</div>
        </section>

        <section id="bestsellerSection" style="margin-bottom:2.25rem">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:0.85rem"><div><span class="font-mono" style="font-size:11px;font-weight:700;color:var(--teal-dark);text-transform:uppercase">Tabella Rapida Modelli Top</span><h2 class="font-display" style="font-size:1.4rem;font-weight:800">Robot &amp; Scope Più Cercati in Italia</h2></div><a href="#catalogoCompleto" style="font-size:0.78rem;font-weight:700;color:var(--sky-dark)">Tutti i {len(db)} modelli &darr;</a></div>
            <div class="data-box" style="margin-bottom:0"><table class="data-tbl mob-stack"><thead><tr><th>Modello</th><th>Sigla Scocca</th><th>Filtro HEPA</th><th>Batteria</th><th></th></tr></thead><tbody>{hot_rows}</tbody></table></div>
        </section>

        <section id="recentSection" style="margin-bottom:2.25rem">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:0.85rem"><div><span class="font-mono" style="font-size:11px;font-weight:700;color:var(--sky-dark);text-transform:uppercase">Ultimi Inserimenti</span><h2 class="font-display" style="font-size:1.4rem;font-weight:800">Nuove Schede Verificate</h2></div><a href="/mappa-completa/" style="font-size:0.78rem;font-weight:700;color:var(--teal-dark)">Indice A-Z &rarr;</a></div>
            <div class="cols-3">{recent_cards}</div>
        </section>

        <section id="tutteMarche" style="margin-bottom:2.25rem"><h2 class="font-display" style="font-size:1.4rem;font-weight:800;margin-bottom:0.85rem">Tutte le marche</h2><div class="brand-grid">{all_brand_links}</div></section>

        <section id="catalogoCompleto" style="padding-top:1.5rem;border-top:1px solid var(--border)">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;margin-bottom:1rem">
                <div><h2 class="font-display" style="font-size:1.4rem;font-weight:800">Archivio Completo Dispositivi</h2><p id="resultsCounter" class="font-mono" style="font-size:0.75rem;color:var(--muted)">Visualizzati: {len(db)} modelli</p></div>
                <div><label for="brandSelect" style="font-size:0.78rem;font-weight:700;margin-right:0.35rem">Marca:</label><select id="brandSelect" onchange="filterModels()" style="font-size:0.78rem;font-weight:700;background:#fff;border:1px solid var(--border-strong);border-radius:0.45rem;padding:0.45rem 0.7rem"><option value="all">Tutte ({len(brands_list)})</option>{brand_opts}</select></div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:1.25rem">
                <button type="button" onclick="setCategory('all',this)" class="cat-btn cta-slate" style="padding:0.48rem 0.85rem;font-size:0.75rem">Tutti ({len(db)})</button>
                <button type="button" onclick="setCategory('robot-autosvuotanti',this)" class="cat-btn pill-btn" style="padding:0.48rem 0.85rem">Base Autosvuotante</button>
                <button type="button" onclick="setCategory('robot-aspirapolvere',this)" class="cat-btn pill-btn" style="padding:0.48rem 0.85rem">Robot Aspirapolvere</button>
                <button type="button" onclick="setCategory('scope-elettriche',this)" class="cat-btn pill-btn" style="padding:0.48rem 0.85rem">Scope Senza Fili</button>
                <button type="button" onclick="setCategory('lavapavimenti',this)" class="cat-btn pill-btn" style="padding:0.48rem 0.85rem">Lavapavimenti</button>
            </div>
            <div id="modelsGrid" class="cols-3">{all_cards}</div>
        </section>
    <div style="margin:24px 0;padding:18px;border-radius:12px;background:#f8fafc;border:1px solid #cbd5e1;"><strong style="display:block;font-size:16px;color:#0f172a;margin-bottom:6px;">Ti hanno chiesto troppo per riparare il robot?</strong><p style="margin:0 0 12px;font-size:14px;color:#334155;">Carica il preventivo di riparazione o confronta i costi medi di batteria e ricambi con l&apos;AI.</p><a href="https://preventivogiusto.vercel.app/preventivo/batteria-robot-aspirapolvere?utm_source=ricambirobotcheck&utm_medium=box_articolo" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;background:#2563eb;color:#fff;text-decoration:none;border-radius:8px;font-weight:600;font-size:14px;">Verifica il preventivo gratis &rarr;</a></div>
</main>
    {get_footer(brands_list, batt_list)}
    <script>
    const BRAND_MODELS = {brand_models_json};
    {search_js}
    function updateCfgModels() {{
        const b = document.getElementById('cfgBrand').value;
        const mSel = document.getElementById('cfgModel');
        mSel.innerHTML = '<option value="">2. Scegli Modello...</option>';
        if (!b || !BRAND_MODELS[b]) {{
            mSel.disabled = true;
            mSel.style.opacity = '0.75';
            return;
        }}
        BRAND_MODELS[b].forEach(function(item) {{
            const opt = document.createElement('option');
            opt.value = item.id;
            opt.textContent = item.name + ' (' + item.oem + ')';
            mSel.appendChild(opt);
        }});
        mSel.disabled = false;
        mSel.style.opacity = '1';
        if (BRAND_MODELS[b].length === 1) {{
            mSel.value = BRAND_MODELS[b][0].id;
        }}
    }}
    function goCfgDevice() {{
        const mid = document.getElementById('cfgModel').value;
        const b = document.getElementById('cfgBrand').value;
        if (mid) {{
            window.location.href = '/modello/' + mid + '/';
        }} else if (b) {{
            window.location.href = '/marca/' + b + '/';
        }} else {{
            document.getElementById('cfgBrand').focus();
        }}
    }}
    let currentCat='all';
    function setCategory(c,btn){{currentCat=c;document.querySelectorAll('.cat-btn').forEach(b=>{{b.className='cat-btn pill-btn';b.style.padding='0.48rem 0.85rem';}});btn.className='cat-btn cta-slate';btn.style.padding='0.48rem 0.85rem';btn.style.fontSize='0.75rem';filterModels();}}
    function filterModels(){{const q=document.getElementById('searchInput').value.toLowerCase().trim(),bs=document.getElementById('brandSelect').value,ex=(q===''&&currentCat==='all'&&bs==='all')?'block':'none';document.getElementById('bestsellerSection').style.display=ex;document.getElementById('recentSection').style.display=ex;let v=0;document.querySelectorAll('#modelsGrid .model-card').forEach(c=>{{const ok=matchQ(c.getAttribute('data-search'),q)&&(currentCat==='all'||c.getAttribute('data-cat')===currentCat)&&(bs==='all'||c.getAttribute('data-brand')===bs);c.style.display=ok?'flex':'none';if(ok)v++;}});document.getElementById('resultsCounter').textContent='Visualizzati: '+v+' modelli';}}
    </script>{COMMON_JS}</body></html>"""


def write_urlset_xml(filepath, entries):
    ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="{ns}">\n{"".join(entries)}\n</urlset>')


def generate_pinterest_cover_png(filepath):
    w, h = 1000, 1500
    c_slate = bytes((15, 23, 42))
    c_grid = bytes((30, 41, 59))
    c_white = bytes((250, 250, 249))
    c_teal = bytes((13, 148, 136))
    c_sky = bytes((2, 132, 199))
    c_ink = bytes((28, 25, 23))
    c_border = bytes((214, 211, 209))

    rows = [bytearray(c_slate * w) for _ in range(h)]

    def fill_rect(x0, y0, x1, y1, color_b):
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        span = color_b * (x1 - x0)
        for y in range(y0, y1):
            rows[y][x0 * 3:x1 * 3] = span

    for gx in range(0, w, 50):
        fill_rect(gx, 0, gx + 2, h, c_grid)
    for gy in range(0, h, 50):
        fill_rect(0, gy, w, gy + 2, c_grid)

    fill_rect(0, 0, w, 26, c_teal)
    fill_rect(0, h - 26, w, h, c_teal)
    fill_rect(85, 130, 915, 1370, c_white)
    fill_rect(85, 130, 915, 150, c_sky)

    fill_rect(310, 290, 690, 630, c_slate)
    fill_rect(340, 320, 660, 600, c_grid)
    fill_rect(410, 420, 590, 465, c_teal)
    fill_rect(410, 495, 590, 535, c_sky)

    font_5x7 = {
        "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
        "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
        "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
        "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
        "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
        "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
        "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
        "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
        "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
        ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
        " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    }

    def draw_centered_text(text, y_top, scale, color_b):
        chars = [c for c in text.upper() if c in font_5x7]
        if not chars:
            return
        total_w = len(chars) * (6 * scale) - scale
        x_cursor = (w - total_w) // 2
        for ch in chars:
            glyph = font_5x7[ch]
            for r_idx, row_bits in enumerate(glyph):
                for c_idx, bit in enumerate(row_bits):
                    if bit == "1":
                        px0, py0 = x_cursor + c_idx * scale, y_top + r_idx * scale
                        fill_rect(px0, py0, px0 + scale, py0 + scale, color_b)
            x_cursor += 6 * scale

    draw_centered_text("RICAMBIROBOT", 700, 11, c_ink)
    draw_centered_text("CHECK OEM", 805, 11, c_teal)
    fill_rect(180, 920, 820, 926, c_border)
    draw_centered_text("ROBOT E SCOPE ELETTRICHE", 975, 5, c_sky)
    draw_centered_text("COMPATIBILITA VERIFICATA", 1060, 5, c_teal)
    fill_rect(180, 1150, 820, 1245, c_slate)
    draw_centered_text("RICAMBIROBOTCHECK.IT", 1180, 5, c_white)

    raw_data = b"".join(b"\x00" + bytes(r) for r in rows)
    compressed = zlib.compress(raw_data, level=6)

    def png_chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(filepath, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", compressed) + png_chunk(b"IEND", b""))


def ping_indexnow(url_list):
    host = DOMINIO_SITO.replace("https" + "://", "").replace("http" + "://", "").strip("/")
    payload = {"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{DOMINIO_SITO}/{INDEXNOW_KEY}.txt", "urlList": url_list[:10000]}
    # api.indexnow.org inoltra a Bing: se risponde 403 (sito non ancora verificato lato Bing)
    # si ripiega su Yandex, che accetta la stessa chiave.
    for endpoint in (INDEXNOW_ENDPOINT, INDEXNOW_FALLBACK_ENDPOINT):
        try:
            res = requests.post(endpoint, json=payload, timeout=15)
            print(f"[IndexNow] {endpoint} per {len(url_list)} URL -> HTTP {res.status_code}")
            if res.status_code in (200, 202):
                return
            print(f"[IndexNow] Risposta: {res.text[:200]}")
        except Exception as e:
            print(f"[IndexNow] Avviso ({endpoint}): {e}")


def brand_key(item):
    """Slug marca coerente con brands_map (prima parte prima di '/')."""
    return slugify(item["marca"].split("/")[0].strip())


_SEEN_HEAD = {"title": {}, "desc": {}}
_TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
_DESC_RE = re.compile(r'<meta name="description" content="(.*?)"')


def ensure_unique_head(rel_dir, content):
    """Garantisce <title> e meta description univoci: se gia usati da un'altra pagina aggiunge un riferimento."""
    tag = rel_dir.strip("/").split("/")[-1] or "home"
    for kind, rx in (("title", _TITLE_RE), ("desc", _DESC_RE)):
        m = rx.search(content)
        if not m:
            continue
        val = m.group(1)
        seen = _SEEN_HEAD[kind]
        if val in seen and seen[val] != rel_dir:
            new_val = f"{val} [Rif. {tag}]"
            content = content.replace(val, new_val)
            val = new_val
        seen.setdefault(val, rel_dir)
    return content


def write_dir_html(rel_dir, html_content):
    html_content = ensure_unique_head(rel_dir, html_content)
    target_dir = os.path.join(OUTPUT_DIR, rel_dir) if rel_dir else OUTPUT_DIR
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)


def apply_disclaimer_to_legacy_pages():
    """Pagine storiche (non rigenerate da build_site): sostituisce la vecchia dicitura affiliati con quella obbligatoria. Idempotente."""
    import glob
    legacy_rx = re.compile(r"In qualità di Affiliato Amazon io ricevo[^<]*")
    fixed = 0
    for fp in glob.glob(os.path.join(OUTPUT_DIR, "**", "*.html"), recursive=True):
        if os.path.basename(fp).startswith("google"):
            continue
        with open(fp, "r", encoding="utf-8") as f:
            src = f.read()
        if "Affiliato Amazon, eBay e Awin" in src:
            continue
        if legacy_rx.search(src):
            new = legacy_rx.sub(lambda m: AFFILIATE_DISCLAIMER, src, count=1)
        elif "</footer>" in src:
            new = src.replace("</footer>", f'<p class="aff-note" style="padding:0 1rem 1rem">{AFFILIATE_DISCLAIMER}</p></footer>', 1)
        else:
            new = src.replace("</body>", f'<p class="aff-note" style="padding:1rem">{AFFILIATE_DISCLAIMER}</p></body>', 1)
        if new != src:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(new)
            fixed += 1
    return fixed


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    today_str = datetime.now().strftime("%d/%m/%Y")
    today_iso = datetime.now().strftime("%Y-%m-%d")
    rss_date = datetime.now().strftime("%a, %d %b %Y 03:00:00 +0000")

    cover_filename = "pinterest-cover.png"
    cover_path = os.path.join(OUTPUT_DIR, cover_filename)
    generate_pinterest_cover_png(cover_path)
    cover_size = os.path.getsize(cover_path)
    cover_url = f"{DOMINIO_SITO}/{cover_filename}"

    with open(DB_FILE, "r", encoding="utf-8") as f:
        raw_db = json.load(f)

    db = [normalize_robot_item(r) for r in raw_db]

    brands_map, batt_map = {}, {}
    cats_map = {k: [] for k in CATEGORIES_META}

    for item in db:
        b_name = item["marca"].split("/")[0].strip()
        b_slug = slugify(b_name)
        brands_map.setdefault(b_slug, {"name": b_name, "slug": b_slug, "items": []})["items"].append(item)
        cats_map[get_cat_group(item["categoria"])].append(item)

        bt_slug, bt_label = extract_batt_group_slug(item["batteria_specifiche"])
        bt_entry = batt_map.setdefault(bt_slug, {"label": bt_label, "slug": bt_slug, "items": []})
        if item not in bt_entry["items"]:
            bt_entry["items"].append(item)

    brands_list = sorted([{"name": v["name"], "slug": v["slug"], "count": len(v["items"])} for v in brands_map.values()], key=lambda x: x["count"], reverse=True)
    batt_list = sorted([{"label": v["label"], "slug": v["slug"], "count": len(v["items"])} for v in batt_map.values()], key=lambda x: (-x["count"], x["label"]))

    candidate_models = discover_gemini_models()
    ai_calls, stop_reason, start_t, db_dirty = 0, "", time.time(), False

    for item in db:
        ed = get_editorial_content(item)
        if not item.get("nota_tecnica_ai") or not item.get("faq_ai") or not item.get("guida_passi_ai"):
            item["nota_tecnica_ai"] = ed["nota_tecnica"]
            item["sintomo_guasto_ai"] = ed["sintomo_guasto"]
            item["faq_ai"] = ed["faq"]
            item["guida_passi_ai"] = ed["guida_passi"]
            db_dirty = True

        if (not item.get("ai_enriched", False)) and ai_calls < MAX_AI_CALLS_PER_RUN and candidate_models and not stop_reason:
            if time.time() - start_t > MAX_AI_SECONDS:
                stop_reason = "timeout"
            else:
                ai_res, status = call_gemini_ai(item, candidate_models)
                if status == "ok" and ai_res and "nota_tecnica" in ai_res and "faq" in ai_res and "guida_passi" in ai_res:
                    item["nota_tecnica_ai"] = sanitize_prose(ai_res["nota_tecnica"])
                    item["sintomo_guasto_ai"] = sanitize_prose(ai_res.get("sintomo_guasto", ed["sintomo_guasto"]))
                    item["faq_ai"] = [{"q": sanitize_prose(x["q"]), "a": sanitize_prose(x["a"])} for x in ai_res["faq"]]
                    item["guida_passi_ai"] = [{"name": sanitize_prose(s["name"]), "text": sanitize_prose(s["text"])} for s in ai_res["guida_passi"]]
                    item["ai_enriched"] = True
                    ai_calls += 1
                    db_dirty = True
                elif status == "rate_limit":
                    stop_reason = "429"

        write_dir_html(f"modello/{item['id']}", generate_model_page(item, db, brands_list, batt_list, batt_map, today_str))
        write_dir_html(f"kit-ricambi/{item['id']}", generate_kit_page(item, db, brands_list, batt_list, today_str))
        write_dir_html(f"batteria-robot/{item['id']}", generate_robot_battery_page(item, db, brands_list, batt_list, today_str))
        write_dir_html(f"guida/manutenzione-{item['id']}", generate_guide_page(item, db, brands_list, batt_list, today_str))
        write_dir_html(f"diagnosi/errori-{item['id']}", generate_diagnosis_page(item, db, brands_list, batt_list, today_str))

    if db_dirty:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

    for b_slug, b_data in brands_map.items():
        write_dir_html(f"marca/{b_slug}", generate_brand_page(b_data, b_data["items"], brands_list, batt_list, today_str))
    for c_slug, c_meta in CATEGORIES_META.items():
        write_dir_html(f"categoria/{c_slug}", generate_category_page(c_slug, c_meta, cats_map[c_slug], brands_list, batt_list, today_str))
    for p_slug, p_meta in PROBLEM_HUBS.items():
        write_dir_html(f"problema/{p_slug}", generate_problem_hub_page(p_slug, p_meta, db, brands_list, batt_list, today_str))
    for bt_slug, bt_data in batt_map.items():
        write_dir_html(f"batteria/{bt_slug}", generate_batt_hub_page(bt_data, brands_list, batt_list, today_str))

    for r_slug, r_meta in RICAMBI_HUBS.items():
        write_dir_html(f"ricambi/{r_slug}", generate_ricambi_hub_page(r_slug, r_meta, db, brands_list, batt_list, today_str))

    generate_static_pages(brands_map, brands_list, batt_list, len(db), today_str)
    _write_marca_index_page(brands_list, DOMINIO_SITO, "RicambiRobotCheck", "modelli", "Trasparenza Affiliazione In qualità di Affiliato Amazon, ricevo un guadagno dagli acquisti idonei. Partecipo inoltre ai programmi eBay Partner Network e Awin (commissioni senza costi aggiuntivi per l'utente).")
    write_dir_html("", generate_index_page(db, brands_map, brands_list, batt_list, today_str))

    all_urls = [f"{DOMINIO_SITO}/", f"{DOMINIO_SITO}/mappa-completa/", f"{DOMINIO_SITO}/metodo-di-verifica/", f"{DOMINIO_SITO}/privacy-e-note-legali/"]
    xml_pagine = [f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>" for u in all_urls]
    xml_modelli, xml_kit_batt, xml_guide_diag, xml_hubs, rss_items, llms_lines = [], [], [], [], [], []

    for c_slug in CATEGORIES_META:
        u = f"{DOMINIO_SITO}/categoria/{c_slug}/"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")
    for r_slug in RICAMBI_HUBS:
        u = f"{DOMINIO_SITO}/ricambi/{r_slug}/"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")
    for p_slug in PROBLEM_HUBS:
        u = f"{DOMINIO_SITO}/problema/{p_slug}/"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")
    for b in brands_list:
        u = f"{DOMINIO_SITO}/marca/{b['slug']}/"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")
    for bt in batt_list:
        u = f"{DOMINIO_SITO}/batteria/{bt['slug']}/"
        all_urls.append(u)
        xml_hubs.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")

    for item in db:
        p_u = f"{DOMINIO_SITO}/modello/{item['id']}/"
        k_u = f"{DOMINIO_SITO}/kit-ricambi/{item['id']}/"
        b_u = f"{DOMINIO_SITO}/batteria-robot/{item['id']}/"
        g_u = f"{DOMINIO_SITO}/guida/manutenzione-{item['id']}/"
        all_urls.extend([p_u, k_u, b_u, g_u])
        xml_modelli.append(f"<url><loc>{p_u}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")
        xml_kit_batt.append(f"<url><loc>{k_u}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")
        xml_kit_batt.append(f"<url><loc>{b_u}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")
        xml_guide_diag.append(f"<url><loc>{g_u}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")

        d_name = format_device_name(item)
        oem_s = clean_search_term(item["codice_oem"])
        rss_items.append(
            f'<item><title>{html.escape(f"Ricambi {d_name} ({oem_s})")}</title>'
            f'<link>{p_u}</link><guid>{p_u}</guid><pubDate>{rss_date}</pubDate>'
            f'<description>{html.escape(item["nota_tecnica_ai"])}</description>'
            f'<enclosure url="{cover_url}" length="{cover_size}" type="image/png" />'
            f'<media:content url="{cover_url}" type="image/png" medium="image" width="1000" height="1500" /></item>'
        )
        llms_lines.append(f"- [{d_name}]({p_u}): Sigla `{oem_s}`, filtro `{item['filtro_hepa']}`, batteria `{item['batteria_specifiche']}`.")

    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-pagine.xml"), xml_pagine)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-modelli.xml"), xml_modelli)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-kit-batterie.xml"), xml_kit_batt)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-guide-diagnosi.xml"), xml_guide_diag)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-hubs.xml"), xml_hubs)

    s_ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    subs = ["sitemap-pagine.xml", "sitemap-modelli.xml", "sitemap-kit-batterie.xml", "sitemap-guide-diagnosi.xml", "sitemap-hubs.xml"]
    # Sitemap storiche gia pubblicate (non rigenerate da questo script): incluse nell'indice se presenti
    for legacy in ("sitemap-codici-oem.xml", "sitemap-diagnosi-guide.xml"):
        if os.path.exists(os.path.join(OUTPUT_DIR, legacy)) and legacy not in subs:
            subs.append(legacy)
    with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as out:
        out.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="{s_ns}">\n' + "".join([f"<sitemap><loc>{DOMINIO_SITO}/{s}</loc><lastmod>{today_iso}</lastmod></sitemap>" for s in subs]) + "\n</sitemapindex>")

    rss_media_ns = "http" + "://search.yahoo.com/mrss/"
    with open(os.path.join(OUTPUT_DIR, "feed.xml"), "w", encoding="utf-8") as out:
        out.write(
            f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<rss version="2.0" xmlns:media="{rss_media_ns}">'
            f'<channel><title>{html.escape(NOME_PORTALE)}</title><link>{DOMINIO_SITO}/</link>'
            f'<description>Archivio tecnico compatibilità spazzole, filtri HEPA, sacchetti e batterie per robot aspirapolvere e scope elettriche.</description>'
            f'<image><url>{cover_url}</url><title>{html.escape(NOME_PORTALE)}</title><link>{DOMINIO_SITO}/</link></image>'
            f'{"".join(rss_items)}</channel></rss>'
        )

    llms_intro = f"# {NOME_PORTALE} ({DOMINIO_SITO})\n> Archivio tecnico italiano indipendente di ricambi, filtri HEPA, sacchetti base e batterie Li-Ion per robot aspirapolvere e scope elettriche.\n\n## Categorie\n" + "\n".join([f"- [{m['short']}]({DOMINIO_SITO}/categoria/{s}/): {m['desc']}" for s, m in CATEGORIES_META.items()])
    with open(os.path.join(OUTPUT_DIR, "llms.txt"), "w", encoding="utf-8") as out:
        out.write(llms_intro + "\n\n## Modelli Principali\n" + "\n".join(llms_lines[:60]))
    with open(os.path.join(OUTPUT_DIR, "llms-full.txt"), "w", encoding="utf-8") as out:
        out.write(llms_intro + "\n\n## Catalogo Completo Verificato\n" + "\n".join(llms_lines))

    with open(os.path.join(OUTPUT_DIR, "robots.txt"), "w", encoding="utf-8") as out:
        out.write(f"User-agent: *\nAllow: /\nDisallow: /cdn-cgi/\nSitemap: {DOMINIO_SITO}/sitemap.xml\n")
    with open(os.path.join(OUTPUT_DIR, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf-8") as out:
        out.write(INDEXNOW_KEY)
    pages_dev_src = "https" + "://ricambi-robot.pages.dev/*"
    prod_dst = "https" + "://ricambirobotcheck.it/:splat"
    with open(os.path.join(OUTPUT_DIR, "_redirects"), "w", encoding="utf-8") as out:
        out.write(f"{pages_dev_src} {prod_dst} 301\n/guida/sostituzione-:id/ /guida/manutenzione-:id/ 301\n")
    with open(os.path.join(OUTPUT_DIR, "_headers"), "w", encoding="utf-8") as out:
        out.write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n\n/*.xml\n  Cache-Control: public, max-age=3600\n")

    legacy_fixed = apply_disclaimer_to_legacy_pages()
    print(f"[Compliance] Dicitura affiliati applicata a {legacy_fixed} pagine storiche.")
    ping_indexnow(all_urls)
    print(f"Portale ricambirobotcheck.it v4.6 CleanTech Lab generato: {len(all_urls)} pagine!")


if __name__ == "__main__":
    main()
    _ensure_marca_in_sitemap(DOMINIO_SITO, os.path.join(os.path.dirname(os.path.abspath(__file__)), "public"))
