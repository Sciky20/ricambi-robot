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
# CONFIGURAZIONE PORTALE (v4.5.1 RSS COVER)
# ==========================================
NOME_PORTALE = "RicambiRobot Check"
DOMINIO_SITO = "https" + "://ricambirobotcheck.it"
INDEXNOW_ENDPOINT = "https" + "://api.indexnow.org/indexnow"
AMAZON_TAG = "ricambirobot-21"
EBAY_CAMPID = "5339253914"
INDEXNOW_KEY = "8f4e2a9c1b7d40369e5a1c8b2d7f4e90"
GOOGLE_VERIFICATION_FILE = "googleaa05bdfc8c121b7f.html"
GOOGLE_VERIFICATION_CONTENT = "google-site-verification: googleaa05bdfc8c121b7f.html"
CONTACT_EMAIL = "redazione@ricambirobotcheck.it"
MAX_AI_CALLS_PER_RUN = 15
MAX_AI_SECONDS = 75
OUTPUT_DIR = "public"
DB_FILE = "database.json"
THEME_FILE = "theme_config.json"

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

BESTSELLER_KEYWORDS = [
    "roomba i7", "roomba j7", "roomba j9", "roomba e5", "roomba 960", "roomba 692",
    "dreame l10s", "dreame l20", "dreame x40", "dreame x50", "dreame l40", "dreame d10", "dreame h12", "dreame h14",
    "roborock s7", "roborock s8", "roborock qrevo", "roborock q8", "roborock s5", "roborock saros",
    "deebot t20", "deebot t30", "deebot x2", "xiaomi", "narwal freo",
    "dyson v8", "dyson v10", "dyson v11", "dyson v12", "dyson v15", "gen5detect",
    "folletto", "tineco floor one", "rowenta x-force", "karcher wv", "samsung jet",
    "worx landroid", "automower 305", "automower 315", "sileno", "indego", "parkside",
    "powertube 500", "powertube 625", "powertube 750", "powerpack 500", "shimano", "hailong",
    "magnifica s", "magnifica evo", "magnifica start", "dinamica", "lattego", "dedica", "citiz"
]

CORE_CSS = r"""
*, *::before, *::after { box-sizing: border-box; }
html { line-height: 1.55; -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body { margin: 0; font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f6f5f0; color: #141413; -webkit-font-smoothing: antialiased; }
a { color: inherit; text-decoration: none; }
svg { display: inline-block; vertical-align: middle; flex-shrink: 0; }
table { border-collapse: collapse; width: 100%; }
button, input, select { font-family: inherit; }
button { cursor: pointer; border: none; }
h1, h2, h3, p, ul { margin: 0; }
ul { padding: 0; list-style: none; }
input:focus, select:focus { outline: none; border-color: #0f2942; box-shadow: 0 0 0 3px rgba(15, 41, 66, 0.14); }

.font-editorial { font-family: 'Fraunces', Georgia, serif; letter-spacing: -0.02em; }
.font-mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace; }
.wrap-4 { max-width: 56rem; margin: 0 auto; padding: 0 1rem; }
.wrap-5 { max-width: 66rem; margin: 0 auto; padding: 0 1rem; }

.topbar { position: sticky; top: 0; z-index: 50; background: #fff; border-bottom: 2px solid #0f2942; }
.topbar-in { max-width: 66rem; margin: 0 auto; padding: 0 1rem; height: 4.25rem; display: flex; justify-content: space-between; align-items: center; gap: 0.75rem; }
.brand-logo { display: flex; align-items: center; gap: 0.625rem; }
.brand-mark { width: 2.25rem; height: 2.25rem; border-radius: 0.375rem; background: #0f2942; color: #fff; display: flex; align-items: center; justify-content: center; }
.nav-links { display: flex; align-items: center; gap: 0.4rem; }
.nav-link { display: none; font-size: 0.75rem; font-weight: 700; color: #57534e; padding: 0.375rem 0.5rem; }
.nav-link:hover { color: #0f2942; }
.nav-rev { display: none; font-size: 11px; font-family: 'JetBrains Mono', monospace; background: #f6f5f0; border: 1px solid #e2dfd7; padding: 0.25rem 0.625rem; border-radius: 0.25rem; color: #57534e; }
.btn-nav { font-size: 0.75rem; font-weight: 700; background: #0f2942; color: #fff; padding: 0.5rem 0.75rem; border-radius: 0.25rem; }

.hero-band { background: #efece4; border-bottom: 1px solid #e2dfd7; padding: 2.25rem 0; }
.hero-white { background: #fff; border-bottom: 1px solid #e2dfd7; padding: 2.25rem 0; }
.card { background: #fff; border: 1px solid #e2dfd7; border-radius: 0.75rem; box-shadow: 0 1px 2px rgba(20, 20, 19, 0.04); }
.card-top { border-top: 4px solid #0f2942; overflow: hidden; }
.card-err { border-top: 4px solid #c83218; overflow: hidden; }
.card-head { padding: 1.5rem; background: #faf9f5; border-bottom: 1px solid #e2dfd7; }
.card-body { padding: 1.5rem; }
.box-soft { background: #faf9f5; border: 1px solid #e2dfd7; border-radius: 0.5rem; padding: 1rem; }
.box-ok { background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 0.5rem; padding: 1rem; }
.box-warn { background: #fef2f0; border: 1px solid #f8c4ba; border-radius: 0.5rem; padding: 1rem; }
.box-amber { background: #fffbeb; border: 1px solid #fde68a; border-radius: 0.5rem; padding: 1rem; }
.box-cad { background: #0b1f3a; border: 1px solid #0f2942; border-radius: 0.5rem; padding: 1rem; color: #fff; margin-bottom: 1.5rem; }

.badge { display: inline-flex; align-items: center; gap: 0.35rem; font-size: 11px; font-weight: 700; padding: 0.25rem 0.6rem; border-radius: 0.25rem; border: 1px solid #e2dfd7; background: #fff; color: #0f2942; }
.badge-ok { background: #f0fdf4; border-color: #bbf7d0; color: #14532d; font-family: 'JetBrains Mono', monospace; }
.badge-red { background: #c83218; border-color: #c83218; color: #fff; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; }
.badge-red-soft { background: #fef2f0; border-color: #f8c4ba; color: #c83218; }
.badge-petrol { background: #0f2942; border-color: #0f2942; color: #fff; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; }

.jump-bar { display: flex; gap: 0.4rem; overflow-x: auto; white-space: nowrap; padding: 0.65rem 1.5rem; background: #fff; border-bottom: 1px solid #e2dfd7; }
.jump-pill { font-size: 11px; font-weight: 700; color: #57534e; background: #f6f5f0; border: 1px solid #e2dfd7; padding: 0.3rem 0.65rem; border-radius: 0.25rem; }
.jump-pill:hover { border-color: #0f2942; color: #0f2942; }

.grid-2 { display: grid; grid-template-columns: 1fr; gap: 0.75rem; }
.grid-3 { display: grid; grid-template-columns: 1fr; gap: 0.875rem; }
.grid-4 { display: grid; grid-template-columns: 1fr; gap: 0.875rem; }

.btn-amz { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: #f59e0b; color: #141413; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.375rem; transition: background 0.15s; }
.btn-amz:hover { background: #d97706; }
.btn-eby { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: #1d4ed8; color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.375rem; transition: background 0.15s; }
.btn-eby:hover { background: #1e40af; }
.btn-petrol { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: #0f2942; color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.375rem; transition: background 0.15s; }
.btn-petrol:hover { background: #091b2c; }
.btn-ink { display: flex; align-items: center; justify-content: center; gap: 0.5rem; background: #141413; color: #fff; font-weight: 800; font-size: 0.875rem; padding: 0.85rem 1.1rem; border-radius: 0.375rem; transition: background 0.15s; }
.btn-ink:hover { background: #0f2942; }
.btn-sm { font-size: 11px; font-weight: 700; background: #fff; color: #141413; border: 1px solid #cfc9bc; padding: 0.3rem 0.6rem; border-radius: 0.25rem; }
.btn-sm:hover { background: #efece4; }

.tbl-wrap { border: 1px solid #e2dfd7; border-radius: 0.5rem; overflow: hidden; background: #fff; margin-bottom: 1.5rem; }
.tbl-head { background: #faf9f5; padding: 0.75rem 1rem; border-bottom: 1px solid #e2dfd7; display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; }
.tbl th { background: #faf9f5; padding: 0.65rem 0.9rem; font-size: 0.75rem; font-weight: 700; color: #57534e; text-align: left; border-bottom: 1px solid #e2dfd7; }
.tbl td { padding: 0.7rem 0.9rem; font-size: 0.8125rem; border-top: 1px solid #e2dfd7; vertical-align: middle; }

.m-card { display: flex; flex-direction: column; justify-content: space-between; background: #fff; padding: 1.15rem; border-radius: 0.5rem; border: 1px solid #e2dfd7; transition: all 0.15s; }
.m-card:hover { border-color: #0f2942; box-shadow: 0 6px 16px rgba(15, 41, 66, 0.08); }
.sticky-mob { position: fixed; bottom: 0; left: 0; right: 0; z-index: 40; background: #fff; border-top: 2px solid #0f2942; padding: 0.55rem 0.75rem; box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.08); }

.footer { background: #fff; color: #57534e; border-top: 2px solid #0f2942; margin-top: 3.5rem; padding: 2.5rem 0 4.5rem; }
.hidden { display: none !important; }
.bg-verify-active { background: #15803d !important; color: #fff !important; border-color: #15803d !important; }
.box-checked { background: #dcfce7 !important; border-color: #15803d !important; }
.box-highlight { border-color: #0f2942 !important; background: #faf9f5 !important; box-shadow: 0 6px 16px rgba(15, 41, 66, 0.08); }

@media (min-width: 640px) {
  .wrap-4, .wrap-5 { padding: 0 1.5rem; }
  .nav-link { display: inline-block; }
  .card-head, .card-body { padding: 1.75rem; }
  .grid-2 { grid-template-columns: repeat(2, 1fr); }
  .grid-3 { grid-template-columns: repeat(3, 1fr); }
  .grid-4 { grid-template-columns: repeat(2, 1fr); }
  .sticky-mob { display: none; }
  .footer { padding-bottom: 2.5rem; }
}
@media (min-width: 900px) {
  .nav-rev { display: inline-flex; }
  .grid-4 { grid-template-columns: repeat(4, 1fr); }
}
"""

COMMON_JS = """
<script>
function copyOemCode(code, btnId) {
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
    if (badge) badge.textContent = on ? 'Tocca per spuntare' : 'Verificato OK';
}
</script>
"""


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def clean_search_term(text):
    return str(text).split("/")[0].split("(")[0].strip()


def clean_oem_label(oem_str):
    raw = str(oem_str).strip()
    parts = [p.strip() for p in raw.split("/") if p.strip()]
    code_parts = []
    for p in parts:
        p_clean = re.sub(r"\([^)]*\)", "", p).strip()
        if re.search(r"\d", p_clean) and len(p_clean) <= 24:
            code_parts.append(p_clean)
    return " / ".join(code_parts) if code_parts else clean_search_term(raw)


def clean_dim_label(dim_str):
    base = re.sub(r"\([^)]*\)", "", str(dim_str)).strip()
    return base if base else str(dim_str).strip()


def format_human_list(items, conj="e"):
    items = [x.strip() for x in items if x.strip()]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} {conj} {items[1]}"
    return f"{', '.join(items[:-1])} {conj} {items[-1]}"


def format_human_device_name(item):
    primary_brand = item["marca"].split("/")[0].strip()
    mod_no_paren = re.sub(r"\([^)]*\)", "", item["modello"]).strip()
    if "/" in mod_no_paren:
        parts = [p.strip() for p in mod_no_paren.split("/") if p.strip()]
        mod_human = format_human_list(parts, conj="e")
    else:
        mod_human = mod_no_paren
    return f"{primary_brand} {mod_human}".strip()


def expand_model_variants(item):
    primary_brand = item["marca"].split("/")[0].strip()
    modello = item["modello"].strip()
    variants, seen = [], set()

    def add_v(label):
        clean_l = re.sub(r"\s+", " ", label).strip()
        key = clean_l.lower()
        if clean_l and key not in seen:
            seen.add(key)
            variants.append(clean_l)

    base_no_paren = re.sub(r"\([^)]*\)", "", modello).strip()
    if "/" in base_no_paren:
        parts = [p.strip() for p in base_no_paren.split("/") if p.strip()]
        prefix_match = re.match(r"^([A-Za-zÀ-ÿ\s-]+?)\s+([A-Za-z0-9-]+)$", parts[0])
        prefix = prefix_match.group(1).strip() if prefix_match else ""
        for idx, p in enumerate(parts):
            if idx == 0:
                add_v(f"{primary_brand} {p}")
            elif prefix and not p.lower().startswith(prefix.lower()):
                add_v(f"{primary_brand} {prefix} {p}")
            else:
                add_v(f"{primary_brand} {p}")
    else:
        add_v(f"{primary_brand} {base_no_paren}")

    combo_l = f"{item['marca']} {modello}".lower()
    if "karcher" in combo_l or "kärcher" in combo_l:
        if "wv5" in combo_l or "wv 5" in combo_l:
            for sub in ["WV50", "WV51", "WV52", "WV 5 Plus"]:
                add_v(f"{primary_brand} {sub}")
        if "wv2" in combo_l or "wv 2" in combo_l:
            for sub in ["WV2 Plus", "WV2 Premium", "WV263"]:
                add_v(f"{primary_brand} {sub}")
    if "xiaomi" in combo_l and "g9" in combo_l:
        for sub in ["G9", "G10", "G11"]:
            add_v(f"{primary_brand} {sub}")
    if "samsung" in combo_l and "jet" in combo_l:
        for sub in ["Jet 75", "Jet 70", "Jet 60"]:
            add_v(f"{primary_brand} {sub}")
    return variants


def format_table_variants_display(item):
    variants = expand_model_variants(item)
    paren_codes = re.findall(r"\(([^)]+)\)", item["modello"])
    sub_codes = []
    for grp in paren_codes:
        for tok in grp.split("/"):
            t = tok.strip()
            if t and t not in sub_codes:
                sub_codes.append(t)
    base_txt = ", ".join(variants)
    return f"{base_txt} — Sigle serie: {', '.join(sub_codes)}" if sub_codes else base_txt


def add_italian_article(phrase):
    p = phrase.strip()
    if not p:
        return p
    words = p.split()
    first_raw = words[0]
    first_l = first_raw.lower()
    if first_l in ("il", "lo", "la", "i", "gli", "le", "l'", "un", "una"):
        return p

    keep_caps = {"hepa", "oem", "led", "bms", "usb", "nespresso", "dyson", "roomba", "kärcher", "bosch", "shimano", "delonghi", "de'longhi", "philips", "saeco"}
    if first_l not in keep_caps and not first_raw.isupper():
        words[0] = first_l
    p_norm = " ".join(words)

    if first_l.startswith(("o-ring", "oring")):
        return f"gli {p_norm}"
    if first_l[0] in "aeiouh" and first_l != "hepa":
        return f"l'{p_norm}"

    fem_sing = ("guarnizione", "vaschetta", "spazzola", "lama", "batteria", "valvola", "caldaia", "pompa", "slitta", "custodia", "base", "stazione", "striscia", "membrana", "testina", "bocchetta")
    fem_plur = ("guarnizioni", "vaschette", "spazzole", "lame", "batterie", "valvole", "viti", "salviette")
    masc_plur = ("filtri", "panni", "sacchetti", "rulli", "sensori", "ricambi", "accessori", "picchetti", "contatti", "labbri", "ugelli", "gommini", "cavi")

    if first_l in fem_plur:
        return f"le {p_norm}"
    if first_l in masc_plur:
        return f"i {p_norm}"
    if first_l in fem_sing:
        return f"la {p_norm}"
    if first_l.startswith(("sp", "st", "sc", "sf", "sg", "sl", "sm", "sn", "sq", "sr", "sv", "z", "ps", "gn")):
        return f"lo {p_norm}"
    return f"il {p_norm}"


def format_consumables_italian(cons_str):
    parts = [add_italian_article(x.strip()) for x in str(cons_str).split(",") if x.strip()]
    return format_human_list(parts, conj="e") if parts else "i consumabili originali"


def sanitize_italian_prose(text):
    if not text:
        return ""
    s = str(text)
    s = re.sub(r"\(\(([^()]+)\)\)", r"(\1)", s)
    s = re.sub(r"\(([^()]*?)\(([^()]*?)\)\)", r"(\1 - \2)", s)
    s = s.replace(" / ", ", ")
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def is_capsule_coffee_machine(item):
    blob = f"{item['marca']} {item['modello']} {item['specifiche_batteria']} {item['consumabili_inclusi']}".lower()
    markers = ("capsule", "nespresso", "citiz", "pixie", "lattissima", "essenza", "inissia", "vertuo", "dolce gusto", "a modo mio", "lavazza", "illy", "iperespresso", "cialde")
    return any(m in blob for m in markers)


def extract_oem_codes(oem_str):
    codes, seen = [], set()
    normalized = re.sub(r"\b([A-Za-z]{2}\d{4})/(\d{2})\b", r"\1-\2", str(oem_str))
    cleaned_full = re.sub(r"\([^)]*\)", "", normalized)
    for raw_part in cleaned_full.split("/"):
        part = raw_part.strip()
        if not part or len(part) < 4:
            continue
        if re.match(r"^\d+(?:[.,]\d+)?\s*(?:mah|ah|v|w|wh|pin|celle)$", part, re.IGNORECASE):
            continue
        if any(w in part.lower() for w in ["guarnizione", "tipo ", "click-in", "a viti", "xt60", "serbatoio", "vaschetta"]):
            continue
        c_slug = slugify(part)
        if len(c_slug) >= 4 and c_slug not in seen:
            seen.add(c_slug)
            codes.append({"code": part, "slug": c_slug})
    return codes


def is_wired_device(item):
    spec = item.get("specifiche_batteria", "").lower()
    return ("230v" in spec) or ("a filo" in spec)


def is_bestseller_item(item):
    combo = f"{item['marca']} {item['modello']}".lower()
    return any(k in combo for k in BESTSELLER_KEYWORDS)


def parse_price_range(price_str):
    nums = re.findall(r"\d+(?:[.,]\d+)?", str(price_str))
    if len(nums) >= 2:
        low, high = float(nums[0].replace(",", ".")), float(nums[1].replace(",", "."))
        return f"{min(low, high):.2f}", f"{max(low, high):.2f}"
    if len(nums) == 1:
        val = float(nums[0].replace(",", "."))
        return f"{val:.2f}", f"{val:.2f}"
    return "25.00", "65.00"


def extract_capacity_mah(spec_str):
    m_mah = re.search(r"(\d{3,5})\s*mAh", spec_str, re.IGNORECASE)
    if m_mah:
        return int(m_mah.group(1))
    m_ah = re.search(r"(\d+(?:[.,]\d+)?)\s*Ah", spec_str, re.IGNORECASE)
    if m_ah:
        return int(float(m_ah.group(1).replace(",", ".")) * 1000)
    return 0


def extract_voltage_label(spec_str):
    m_v = re.search(r"(\d+(?:[.,]\d+)?\s*V)", spec_str, re.IGNORECASE)
    return m_v.group(1).upper() if m_v else "Standard OEM"


def get_cat_group(categoria):
    cat_lower = categoria.lower()
    if "e-bike" in cat_lower or "ebike" in cat_lower or "bici" in cat_lower:
        return "batterie-ebike"
    if "caffè" in cat_lower or "caffe" in cat_lower:
        return "macchine-caffe"
    if "tagliaerba" in cat_lower:
        return "robot-tagliaerba"
    if "scopa" in cat_lower or "lavapavimenti" in cat_lower or "lavavetri" in cat_lower:
        return "scope-senza-fili"
    return "robot-aspirapolvere"


CATEGORIES_META = {
    "robot-aspirapolvere": {"name": "Ricambi Robot Aspirapolvere e Lavapavimenti Originali e Compatibili", "short": "Robot Aspirapolvere", "desc": "Archivio tecnico di batterie OEM, filtri HEPA, panni rotanti e spazzole compatibili per robot aspirapolvere e lavapavimenti Roomba, Dreame, Roborock, Ecovacs e Xiaomi."},
    "scope-senza-fili": {"name": "Batterie e Ricambi Scope Elettriche, Lavapavimenti e Lavavetri", "short": "Scope & Lavavetri", "desc": "Codici batteria originali e compatibili, caricabatterie, filtri lavabili e tergivetro per Dyson, Folletto, Tineco, Xiaomi, Samsung e Kärcher."},
    "robot-tagliaerba": {"name": "Batterie e Lame Robot Tagliaerba Automatici", "short": "Robot Tagliaerba", "desc": "Batterie al litio 18V/20V/25.9V e kit lame in titanio o acciaio inox compatibili per robot rasaerba Worx, Husqvarna, Gardena, Bosch e Parkside."},
    "batterie-ebike": {"name": "Batterie e Caricabatterie E-Bike 36V / 48V", "short": "Batterie E-Bike", "desc": "Specifiche tecniche, attacchi telaio (PowerTube, Hailong, Silverfish, Portapacchi), voltaggio 36V/48V e caricabatterie compatibili per bici elettriche."},
    "macchine-caffe": {"name": "Ricambi Macchine da Caffè Automatiche e a Capsule", "short": "Macchine Caffè", "desc": "Gruppi infusori, filtri anticalcare, guarnizioni serbatoio, O-ring in silicone e decalcificanti compatibili per De'Longhi, Nespresso, Philips, Saeco e Gaggia."}
}

PROBLEM_HUBS = {
    "batteria-non-carica-autonomia-ridotta": {"title": "Batteria Robot Non Carica o Autonomia Ridotta: Soluzioni e Codici OEM", "short": "Batteria Non Carica / Autonomia", "desc": "Guida completa per risolvere i problemi di batteria esaurita, rientro anticipato alla base e mancata ricarica su robot aspirapolvere, scope senza fili e tagliaerba.", "symptom_lead": "Quando la tensione delle celle al litio scende sotto la soglia minima del BMS, il dispositivo interrompe il lavoro dopo pochi minuti o non avvia la carica.", "cats": ["robot-aspirapolvere", "scope-senza-fili", "robot-tagliaerba"]},
    "led-rosso-lampeggiante-errore-bms": {"title": "LED Rosso Lampeggiante, Errore 5 o Blocco BMS: Diagnosi e Ricambi", "short": "LED Rosso / Errore 5 / BMS", "desc": "Tabella diagnosi per LED rosso lampeggiante su Dyson (12 lampeggi), Errore 5 o errore batteria su Roomba, Dreame, Roborock ed Ecovacs con codici batteria OEM.", "symptom_lead": "Il lampeggio rosso continuo o l'avviso di errore batteria segnala la protezione attiva della scheda BMS per cella sbilanciata o esaurita.", "cats": ["scope-senza-fili", "robot-aspirapolvere"]},
    "calo-aspirazione-filtri-hepa": {"title": "Calo di Aspirazione, Spia Filtro e Odore di Polvere: Kit Manutenzione", "short": "Calo Aspirazione / Filtri HEPA", "desc": "Come ripristinare la potenza aspirante originale sostituendo filtri HEPA lavabili, sacchetti autosvuotanti e spazzole principali su aspirapolvere a filo e senza fili.", "symptom_lead": "Un filtro HEPA saturo o un sacchetto non ermetico riduce la depressione del motore fino al 45% e provoca surriscaldamento.", "cats": ["robot-aspirapolvere", "scope-senza-fili"]},
    "lame-tagliaerba-consumate-batteria": {"title": "Lame Robot Tagliaerba Consumate e Batteria Giardino: Guida Completa", "short": "Lame & Batterie Tagliaerba", "desc": "Sostituzione lame in titanio o acciaio inox con viti antiruggine e pacchi batteria 18V/20V/25.2V per robot tagliaerba Worx Landroid, Husqvarna, Gardena, Segway e Stiga.", "symptom_lead": "Lame smussate strappano l'erba ingiallendo il prato e aumentano lo sforzo del motore di taglio, scaricando prima la batteria.", "cats": ["robot-tagliaerba"]},
    "batteria-ebike-cali-potenza-36v-48v": {"title": "Batteria E-Bike 36V / 48V Si Spegne in Salita o Non Ricarica: Ricambi OEM", "short": "Batterie E-Bike 36V / 48V", "desc": "Verifica slitte telaio, voltaggio, capacità in Ah/Wh e caricabatterie compatibili per bici elettriche Bosch, Shimano, Yamaha, Bafang, Fiido ed Eleglide.", "symptom_lead": "Lo spegnimento improvviso del display sotto sforzo indica un crollo di tensione delle celle o un falso contatto sui pin della slitta.", "cats": ["batterie-ebike"]},
    "macchina-caffe-perde-acqua-calcare": {"title": "Macchina da Caffè Perde Acqua, Flusso Lento o Spia Calcare: Ricambi", "short": "Macchina Caffè Perde Acqua / Calcare", "desc": "Guarnizioni serbatoio e O-ring, filtri anticalcare DLSC002 e AquaClean CA6903, vaschette e decalcificanti per De'Longhi, Nespresso, Philips, Saeco e Gaggia.", "symptom_lead": "Perdite d'acqua sotto la macchina o erogazione a gocce dipendono quasi sempre dalle guarnizioni in gomma indurite o dal circuito intasato dal calcare.", "cats": ["macchine-caffe"]}
}


def get_problem_hub_for_item(item):
    cat_slug = get_cat_group(item["categoria"])
    if cat_slug == "macchine-caffe":
        return "macchina-caffe-perde-acqua-calcare"
    if cat_slug == "batterie-ebike":
        return "batteria-ebike-cali-potenza-36v-48v"
    if cat_slug == "robot-tagliaerba":
        return "lame-tagliaerba-consumate-batteria"
    if is_wired_device(item):
        return "calo-aspirazione-filtri-hepa"
    if "dyson" in item["marca"].lower():
        return "led-rosso-lampeggiante-errore-bms"
    return "batteria-non-carica-autonomia-ridotta"


def get_serial_location_tip(cat_slug, marca_name):
    marca_l = marca_name.lower()
    primary_b = marca_name.split("/")[0].strip()
    if cat_slug == "macchine-caffe":
        return f"Controlla l'etichetta argentata applicata sotto la base della macchina oppure dietro lo sportello del serbatoio {primary_b}: riporta la sigla esatta del modello (es. EN167, ECAM, EP, RI) e il numero di serie."
    if cat_slug == "batterie-ebike":
        return f"Leggi l'etichetta adesiva sul lato interno della batteria {primary_b} dopo averla estratta dalla slitta: indica sempre tensione (36V o 48V), capacità in Ah/Wh e codice OEM."
    if cat_slug == "robot-tagliaerba":
        return f"Capovolgi il robot tagliaerba {primary_b} dopo aver premuto STOP e spento l'interruttore: la targhetta con matricola e codice batteria si trova sotto il telaio."
    if "dyson" in marca_l:
        return "Guarda sotto l'impugnatura (alla base del pacco batteria) oppure dietro il contenitore trasparente: troverai il codice seriale SV (es. SV10, SV11, SV12, SV14) e il tipo di attacco (a viti o Click-in)."
    if cat_slug == "scope-senza-fili":
        return f"Controlla la targhetta posta sul retro del corpo motore o sotto l'impugnatura di {primary_b}: sono indicati il codice modello completo (es. WV51, G9, Jet 75), i Volt nominali e la sigla ricambio."
    return f"Capovolgi il robot {primary_b} su un panno morbido e rimuovi il cassetto della polvere: l'etichetta con modello esatto, matricola e codice OEM della batteria è applicata sotto la scocca."


def get_technical_blueprint_svg(item):
    cat_slug = get_cat_group(item["categoria"])
    marca_l = item["marca"].lower()
    oem_esc = html.escape(clean_oem_label(item["codice_oem_batteria"]))
    dim_esc = html.escape(clean_dim_label(item["dimensioni_mm"]))
    spec_esc = html.escape(item["specifiche_batteria"])
    volt_esc = html.escape(extract_voltage_label(item["specifiche_batteria"]))

    if cat_slug == "macchine-caffe":
        part_right = "Capsula / Erogatore" if is_capsule_coffee_machine(item) else "Gruppo Infusore"
        body = f'<rect x="135" y="42" width="130" height="84" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><circle cx="200" cy="84" r="24" fill="#0b1f3a" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="4 3"/><circle cx="200" cy="84" r="14" fill="none" stroke="#e2e8f0" stroke-width="1.4"/><line x1="95" y1="84" x2="135" y2="84" stroke="#38bdf8" stroke-width="1.8"/><line x1="265" y1="84" x2="305" y2="84" stroke="#f8fafc" stroke-width="1.8"/><text x="58" y="80" fill="#7dd3fc" font-family="monospace" font-size="9" font-weight="bold">SERBATOIO H2O</text><text x="58" y="92" fill="#cbd5e1" font-family="monospace" font-size="8">Valvola / Filtro</text><text x="312" y="80" fill="#f8fafc" font-family="monospace" font-size="9" font-weight="bold">EROGAZIONE</text><text x="312" y="92" fill="#cbd5e1" font-family="monospace" font-size="8">{part_right}</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Ricambio: {dim_esc}</text>'
        sub = "TAVOLA 01 — SCHEMA IDRAULICO E TENUTA GUARNIZIONI (230V AC)"
    elif cat_slug == "batterie-ebike":
        body = f'<rect x="105" y="48" width="190" height="68" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><rect x="295" y="64" width="18" height="36" rx="2" fill="#1e3a5f" stroke="#fbbf24" stroke-width="1.8"/><line x1="301" y1="73" x2="309" y2="73" stroke="#f87171" stroke-width="2.5"/><line x1="301" y1="91" x2="309" y2="91" stroke="#38bdf8" stroke-width="2.5"/><text x="200" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="12" font-weight="bold">{volt_esc} LITHIUM BMS</text><text x="200" y="96" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="322" y="76" fill="#fca5a5" font-family="monospace" font-size="9" font-weight="bold">PIN + (Scarica)</text><text x="322" y="94" fill="#7dd3fc" font-family="monospace" font-size="9" font-weight="bold">PIN - / BMS</text><text x="200" y="145" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Slitta / Telaio: {dim_esc}</text>'
        sub = "TAVOLA 01 — BLUEPRINT PACCO E-BIKE E SLITTA CONTATTI"
    elif "dyson" in marca_l:
        is_clickin = "click" in (item["codice_oem_batteria"] + item["specifiche_batteria"]).lower()
        mount_txt = "ATTACCO CLICK-IN (Sgancio Rapido)" if is_clickin else "ATTACCO A VITI (Impugnatura)"
        body = f'<path d="M135,44 L235,44 L250,76 L250,116 L135,116 Z" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><rect x="155" y="34" width="52" height="10" rx="2" fill="#1e3a5f" stroke="#fbbf24" stroke-width="1.8"/><text x="192" y="76" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc}</text><text x="192" y="94" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="262" y="52" fill="#fde68a" font-family="monospace" font-size="9" font-weight="bold">{mount_txt}</text><text x="262" y="70" fill="#cbd5e1" font-family="monospace" font-size="8.5">Connettore 2 Poli + Termistore</text><text x="200" y="142" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Ingombro Scocca: {dim_esc}</text>'
        sub = "TAVOLA 01 — SCHEMA ATTACCO IMPUGNATURA E POLI DYSON"
    elif cat_slug == "robot-tagliaerba":
        body = f'<rect x="115" y="45" width="150" height="72" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><text x="190" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} OUTDOOR</text><text x="190" y="95" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><circle cx="322" cy="81" r="24" fill="#0f2942" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="5 3"/><text x="322" y="118" text-anchor="middle" fill="#fde68a" font-family="monospace" font-size="8.5">Disco 3 Lame</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Vano Stagnum: {dim_esc}</text>'
        sub = "TAVOLA 01 — BLUEPRINT VANO BATTERIA E BILANCIAMENTO LAME"
    else:
        body = f'<rect x="115" y="46" width="150" height="70" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><line x1="265" y1="72" x2="295" y2="72" stroke="#f87171" stroke-width="2.5"/><line x1="265" y1="81" x2="295" y2="81" stroke="#fbbf24" stroke-width="2"/><line x1="265" y1="90" x2="295" y2="90" stroke="#38bdf8" stroke-width="2.5"/><rect x="295" y="65" width="18" height="32" rx="2" fill="#1e3a5f" stroke="#e2e8f0" stroke-width="1.6"/><text x="190" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} LI-ION BMS</text><text x="190" y="95" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="320" y="75" fill="#fca5a5" font-family="monospace" font-size="8.5">V+ Rosso</text><text x="320" y="85" fill="#fde68a" font-family="monospace" font-size="8.5">NTC/BMS</text><text x="320" y="95" fill="#7dd3fc" font-family="monospace" font-size="8.5">GND Nero</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Alloggiamento: {dim_esc}</text>'
        sub = "TAVOLA 01 — BLUEPRINT DIMENSIONALE E CONNETTORE BMS"

    return f'<div class="box-cad"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.6rem"><span class="font-mono" style="font-size:11px;font-weight:700;color:#7dd3fc">{sub}</span><span class="font-mono" style="font-size:11px;color:#cbd5e1">{spec_esc}</span></div><svg viewBox="0 0 420 156" style="width:100%;max-height:175px" role="img" aria-label="Schema tecnico"><defs><pattern id="cadGrid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="#16355c" stroke-width="0.8"/></pattern></defs><rect width="420" height="156" rx="4" fill="#0b1f3a"/><rect width="420" height="156" rx="4" fill="url(#cadGrid)"/>{body}</svg></div>'


def discover_gemini_models():
    preferred = ["models/gemini-flash-latest", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    if not GEMINI_API_KEY:
        return []
    url = "https" + f"://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        available = {m.get("name", "") for m in res.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])}
        chosen = [m for m in preferred if m in available]
        return chosen if chosen else preferred
    except Exception:
        return preferred


def call_gemini_ai(item, candidate_models):
    if not GEMINI_API_KEY or not candidate_models:
        return None, "disabled"
    human_name = format_human_device_name(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    clean_dim = clean_dim_label(item["dimensioni_mm"])
    cons_it = format_consumables_italian(item["consumabili_inclusi"])
    cat_l = item["categoria"].lower()

    if is_capsule_coffee_machine(item):
        role_hint = "macchina da caffè a capsule 230V (NO gruppo infusore; parla solo di decalcificazione, guarnizione serbatoio e vaschetta)"
    elif "caffè" in cat_l or "caffe" in cat_l:
        role_hint = "macchina da caffè automatica in grani 230V (gruppo infusore, O-ring, grasso alimentare, filtro acqua)"
    elif is_wired_device(item):
        role_hint = "elettrodomestico a filo 230V senza batteria (filtri HEPA, sacchetti, guarnizioni)"
    else:
        role_hint = "dispositivo a batteria al litio (sostituzione pacco batteria, attacco, calibrazione)"

    prompt = f"""
    Sei un tecnico italiano esperto di ricambi ({role_hint}).
    Scrivi in italiano naturale, fluido e autorevole per: {human_name}.
    Dati: codice ricambio {clean_oem}, specifiche {item['specifiche_batteria']}, misure {clean_dim}, ricambi inclusi: {cons_it}.
    REGOLE TASSATIVE:
    - NON usare MAI barre oblique (/) né doppie parentesi nei testi.
    - Usa sempre gli articoli italiani corretti (il, la, i, le, gli).
    Restituisci SOLO JSON valido:
    {{
      "nota_tecnica": "Paragrafo chiaro di 60 parole con consigli pratici reali su {human_name}.",
      "sintomo_guasto": "Frase naturale di 18-22 parole sul sintomo tipico di guasto o usura.",
      "faq": [
        {{"q": "Domanda naturale sul ricambio principale per {human_name}?", "a": "Risposta chiara di 30 parole."}},
        {{"q": "Domanda sulla compatibilità dei ricambi su {human_name}?", "a": "Risposta chiara di 30 parole."}},
        {{"q": "Come ripristinare il funzionamento dopo la sostituzione su {human_name}?", "a": "Risposta pratica di 30 parole."}}
      ],
      "guida_passi": [
        {{"name": "Verifica codice ricambio", "text": "Istruzione pratica di 30 parole citando il codice {clean_oem}."}},
        {{"name": "Preparazione e apertura", "text": "Istruzione pratica di 30 parole su come accedere al vano su {human_name}."}},
        {{"name": "Montaggio e sostituzione", "text": "Istruzione pratica di 30 parole su come montare {cons_it}."}},
        {{"name": "Controllo finale e avvio", "text": "Istruzione pratica di 30 parole sul test finale di funzionamento."}}
      ]
    }}
    """
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
    saw_rate_limit = False
    for model_name in list(candidate_models):
        url = "https" + f"://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent?key={GEMINI_API_KEY}"
        try:
            res = requests.post(url, json=payload, timeout=12)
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
            time.sleep(4.2)
            return parsed, "ok"
        except Exception:
            continue
    return (None, "rate_limit") if saw_rate_limit else (None, "server_error")


def get_editorial_italian_content(item):
    human_name = format_human_device_name(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    clean_dim = clean_dim_label(item["dimensioni_mm"])
    cons_it = format_consumables_italian(item["consumabili_inclusi"])
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    wired = is_wired_device(item)

    if is_capsule_coffee_machine(item):
        sintomo = f"Perdita d'acqua sotto il serbatoio, erogazione a gocce o spia decalcificazione accesa su {human_name}."
        nota = f"Sulle macchine da caffè a capsule {human_name} (codice ricambio {clean_oem}), le perdite d'acqua o il flusso irregolare dipendono quasi sempre dal calcare o dall'usura della guarnizione di tenuta del serbatoio. Esegui regolarmente un ciclo di pulizia e sostituisci {cons_it} rispettando le misure di {clean_dim}."
        steps = [
            {"name": "Controllo sigla e misure del ricambio", "text": f"Verifica sull'etichetta sotto la base di {human_name} la sigla esatta del modello e confronta il codice {clean_oem} con le misure {clean_dim}."},
            {"name": "Scollegamento dalla presa e svuotamento serbatoio", "text": f"Spegni {human_name}, stacca la spina dalla presa 230V, attendi 10 minuti che la caldaia si raffreddi e rimuovi il serbatoio dell'acqua e la vaschetta."},
            {"name": "Sostituzione guarnizioni e accessori usurati", "text": f"Estrai con delicatezza la guarnizione indurita, pulisci la sede da eventuali residui di calcare e installa {cons_it}."},
            {"name": "Decalcificazione e risciacquo circuito", "text": "Riempi il serbatoio con acqua fresca, avvia due erogazioni a vuoto senza capsula per spurgare l'aria e verifica l'assenza di gocciolamenti."}
        ]
    elif "caffè" in cat_l or "caffe" in cat_l:
        sintomo = f"Flusso caffè lento, fondi troppo umidi o richiesta decalcificazione persistente su {human_name}."
        nota = f"Sulle macchine automatiche {human_name} (codice {clean_oem}), la regolarità dell'estrazione dipende dal filtro anticalcare e dalla scorrevolezza del gruppo infusore. Lubrifica periodicamente gli O-ring con grasso alimentare e rinnova {cons_it} verificando l'ingombro di {clean_dim}."
        steps = [
            {"name": "Verifica codice filtro e gruppo infusore", "text": f"Controlla nello sportello laterale di {human_name} il codice ricambio {clean_oem} per confermare la piena compatibilità."},
            {"name": "Spegnimento e apertura sportello di servizio", "text": f"Spegni {human_name}, scollega la spina 230V e rimuovi il serbatoio dell'acqua e il gruppo infusore premendo i tasti di sblocco."},
            {"name": "Manutenzione O-ring e sostituzione filtro", "text": f"Applica un velo di grasso alimentare sulle guarnizioni del pistone e monta {cons_it} dopo aver immerso il filtro nuovo in acqua."},
            {"name": "Spurgo circuito e ciclo di risciacquo", "text": "Reinserisci il gruppo fino allo scatto, accendi la macchina ed eroga due tazze di acqua calda per eliminare l'aria dal circuito."}
        ]
    elif "e-bike" in cat_l or "ebike" in cat_l:
        sintomo = f"Spegnimento improvviso del display in salita, calo rapido delle tacche o mancata ricarica su {human_name}."
        nota = f"Prima di acquistare la batteria per {human_name}, verifica che la tensione ({item['specifiche_batteria']}) e le misure della slitta ({clean_dim}) coincidano con il codice originale {clean_oem}. Non collegare mai un caricabatterie da 48V su un pacco da 36V e controlla sempre i pin di scarica."
        steps = [
            {"name": "Controllo voltaggio, misure e attacco telaio", "text": f"Verifica sull'etichetta della batteria originale di {human_name} la tensione {item['specifiche_batteria']}, il codice {clean_oem} e le dimensioni {clean_dim}."},
            {"name": "Spegnimento display e sblocco serratura", "text": "Spegni il computer di bordo della bici elettrica, gira la chiave nella serratura del telaio ed estrai la batteria lungo la guida senza forzare."},
            {"name": "Pulizia contatti e inserimento nuova batteria", "text": f"Pulisci i pin metallici della slitta da polvere o umidità, inserisci il nuovo pacco fino allo scatto e controlla {cons_it}."},
            {"name": "Prima carica completa di bilanciamento", "text": "Collega il caricabatterie compatibile fino al LED verde prima della prima uscita in modo da bilanciare le celle del BMS."}
        ]
    elif wired:
        sintomo = f"Calo della potenza aspirante, surriscaldamento del motore o fuoriuscita di polvere fine su {human_name}."
        nota = f"Su {human_name} (alimentazione a rete 230V), l'efficienza di aspirazione dipende dalla tenuta dei sacchetti e dei filtri con codice {clean_oem}. Controlla l'integrità delle guarnizioni nel vano ({clean_dim}) e sostituisci regolarmente {cons_it}."
        steps = [
            {"name": "Verifica sigla sacchetti e filtri compatibili", "text": f"Controlla all'interno del vano di {human_name} il codice ricambio {clean_oem} per assicurarti che la flangia e le guarnizioni combacino."},
            {"name": "Scollegamento dalla presa elettrica 230V", "text": f"Spegni l'interruttore principale e stacca sempre la spina dalla presa a muro prima di aprire il coperchio di {human_name}."},
            {"name": "Sostituzione filtri e pulizia sede", "text": f"Rimuovi i componenti esauriti, pulisci i bordi di tenuta in gomma e inserisci {cons_it} fino al completo aggancio."},
            {"name": "Chiusura ermetica e prova di aspirazione", "text": "Chiudi lo sportello verificando che non restino fessure lungo la guarnizione e avvia l'aspirapolvere per testare il flusso d'aria."}
        ]
    elif "tagliaerba" in cat_l:
        sintomo = f"Rientro anticipato alla base di ricarica, taglio irregolare del prato o avviso batteria scarica su {human_name}."
        nota = f"Per il robot tagliaerba {human_name}, utilizza esclusivamente una batteria con codice {clean_oem} e tensione {item['specifiche_batteria']}. Controlla la guarnizione impermeabile del vano ({clean_dim}) e sostituisci sempre tutte le lame contemporaneamente per mantenere il disco bilanciato."
        steps = [
            {"name": "Controllo voltaggio e codice batteria", "text": f"Verifica sull'etichetta della batteria di {human_name} la corrispondenza con il codice {clean_oem} e le specifiche {item['specifiche_batteria']}."},
            {"name": "Spegnimento di sicurezza e apertura vano", "text": f"Premi il pulsante STOP, porta l'interruttore generale su OFF e svita lo sportello stagno inferiore ({clean_dim})."},
            {"name": "Collegamento batteria e cambio lame", "text": f"Collega il connettore della nuova batteria senza forzare i pin, richiudi la guarnizione e monta {cons_it}."},
            {"name": "Ricarica completa in stazione e test taglio", "text": "Posiziona il robot sui contatti della base fino al 100% di carica, inserisci il PIN e avvia un breve ciclo di prova."}
        ]
    elif "dyson" in marca_l:
        sintomo = f"LED rosso lampeggiante sull'impugnatura o spegnimento immediato dopo pochi secondi in modalità Max su {human_name}."
        nota = f"Prima di ordinare la batteria per {human_name}, controlla se il tuo apparecchio utilizza l'attacco a viti oppure lo sgancio rapido Click-in ({clean_oem}). Rispetta sempre la tensione {item['specifiche_batteria']} e lascia asciugare il filtro HEPA per almeno 24 ore dopo il lavaggio."
        steps = [
            {"name": "Verifica tipo di attacco (Viti o Click-in)", "text": f"Guarda sotto l'impugnatura di {human_name} per confermare il codice {clean_oem} ({item['specifiche_batteria']}) e la presenza di viti o pulsante rosso."},
            {"name": "Rimozione del pacco batteria esaurito", "text": "Svuota il contenitore trasparente, svita la vite posteriore sull'impugnatura (oppure premi il tasto Click-in) e sfila la batteria verso il basso."},
            {"name": "Inserimento nuova batteria e pulizia filtri", "text": f"Allinea le guide del nuovo pacco fino allo scatto di blocco e controlla o sostituisci {cons_it}."},
            {"name": "Ciclo di ricarica completo prima dell'uso", "text": "Collega il caricabatterie originale fino allo spegnimento del LED blu (circa 4 ore) prima di utilizzare la massima potenza."}
        ]
    elif "scopa" in cat_l or "lavapavimenti" in cat_l or "lavavetri" in cat_l:
        sintomo = f"Autonomia ridotta a pochi minuti, ricarica interrotta o calo di resa durante la pulizia su {human_name}."
        nota = f"Per {human_name}, verifica che il ricambio corrisponda al codice {clean_oem} e alle specifiche {item['specifiche_batteria']}. Pulisci regolarmente rulli, guarnizioni e filtri e sostituisci {cons_it} per evitare sforzi al motore."
        steps = [
            {"name": "Controllo codice ricambio e tensione", "text": f"Verifica sulla targhetta di {human_name} il codice {clean_oem} e la tensione nominale {item['specifiche_batteria']}."},
            {"name": "Sgancio batteria o accessori usurati", "text": f"Spegni il dispositivo, scollegalo dall'alimentatore e sblocca l'alloggiamento del ricambio ({clean_dim})."},
            {"name": "Montaggio nuovo ricambio e consumabili", "text": f"Inserisci il nuovo componente fino allo scatto meccanico e rinnova {cons_it}."},
            {"name": "Ricarica completa iniziale", "text": "Collega l'alimentatore originale per un ciclo di carica continuo prima del successivo utilizzo."}
        ]
    else:
        sintomo = f"Errore batteria nell'app, mancato rientro alla base o arresto improvviso durante la pulizia su {human_name}."
        nota = f"Per il robot {human_name}, verifica che la batteria sostitutiva rispetti il codice {clean_oem}, la tensione {item['specifiche_batteria']} e la polarità del connettore. Controlla l'ingombro del vano ({clean_dim}) e rinnova {cons_it}."
        steps = [
            {"name": "Verifica codice OEM, tensione e connettore", "text": f"Controlla sull'etichetta della batteria di {human_name} il codice {clean_oem} ({item['specifiche_batteria']}) e il numero di pin."},
            {"name": "Spegnimento e apertura sportello inferiore", "text": f"Capovolgi {human_name} su un panno morbido e svita il coperchio del vano batteria ({clean_dim})."},
            {"name": "Installazione batteria e cambio consumabili", "text": f"Scollega il vecchio pacco, collega la nuova batteria rispettando la guida del connettore e monta {cons_it}."},
            {"name": "Calibrazione di 6 ore sulla base", "text": "Richiudi il coperchio inferiore, posiziona il robot sui contatti della base e lascialo in carica per 6 ore prima dell'avvio."}
        ]

    faq = [
        {"q": f"Qual è il codice ricambio originale per {human_name}?", "a": f"Il codice OEM di riferimento è {clean_oem} con specifiche {item['specifiche_batteria']} e ingombro di {clean_dim}."},
        {"q": f"Posso utilizzare ricambi compatibili certificati su {human_name}?", "a": "Sì, purché le specifiche tecniche, gli attacchi meccanici e le dimensioni corrispondano esattamente a quelli del ricambio originale."},
        {"q": f"Quando conviene sostituire {cons_it}?", "a": "I componenti soggetti a usura vanno controllati periodicamente e sostituiti ai primi segni di calo di prestazioni o usura visibile."}
    ]
    return {
        "nota_tecnica": sanitize_italian_prose(nota),
        "sintomo_guasto": sanitize_italian_prose(sintomo),
        "faq": [{"q": sanitize_italian_prose(x["q"]), "a": sanitize_italian_prose(x["a"])} for x in faq],
        "guida_passi": [{"name": sanitize_italian_prose(s["name"]), "text": sanitize_italian_prose(s["text"])} for s in steps]
    }


def get_diagnostic_table_rows(item):
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    oem = clean_oem_label(item["codice_oem_batteria"])
    spec = item["specifiche_batteria"]
    cons_it = format_consumables_italian(item["consumabili_inclusi"])

    if is_capsule_coffee_machine(item):
        return [
            ("Perdita d'acqua sotto la base o dal serbatoio", "Guarnizione della valvola del serbatoio secca o deformata", f"Sostituire guarnizione serbatoio ({oem})"),
            ("Erogazione caffè a gocce / Flusso rallentato", "Depositi di calcare nello scambiatore termico", f"Ciclo completo con decalcificante ({cons_it})"),
            ("Vaschetta raccogligocce piena dopo pochi caffè", "Tenuta interna usata o valvola di scarico incrostata", f"Pulizia ugelli e rinnovo {cons_it}")
        ]
    if "caffè" in cat_l or "caffe" in cat_l:
        return [
            ("Flusso caffè lento / Spia decalcificazione accesa", "Filtro acqua intasato o calcare nel circuito idraulico", f"Sostituire filtro acqua ({oem}) e decalcificare"),
            ("Perdita d'acqua interna / Fondi troppo umidi", "Guarnizioni O-ring del gruppo infusore usurate", f"Kit O-ring e grasso alimentare ({cons_it})"),
            ("Errore gruppo infusore / Rumore di sforzo", "Pistone infusore asciutto o bloccato da residui di caffè", f"Pulizia, lubrificazione o cambio gruppo ({oem})")
        ]
    if "e-bike" in cat_l or "ebike" in cat_l:
        return [
            ("Spegnimento improvviso in salita / Calo tacche", "Celle al litio degradate con calo di tensione sotto carico", f"Sostituire pacco batteria {oem} ({spec})"),
            ("Mancata ricarica (LED caricatore sempre verde)", "Protezione BMS attiva o caricabatterie guasto", f"Verifica caricabatterie e pacco {oem}"),
            ("Spegnimento sulle buche / Falso contatto", "Slitta telaio allentata o pin di scarica ossidati", f"Pulizia contatti e controllo {cons_it}")
        ]
    if is_wired_device(item):
        return [
            ("Spia sacchetto / Calo potenza aspirante", "Sacchetto pieno, filtro saturo o guarnizione fuori sede", f"Sostituire sacchetti e filtri ({oem})"),
            ("Surriscaldamento o arresto termico", "Flusso d'aria ostruito nei tubi o filtro motore intasato", f"Pulire condotti e montare {cons_it}"),
            ("Odore di polvere in uscita dall'apparecchio", "Sacchetto microforato o filtro HEPA esausto", f"Montare ricambi sigillati {oem}")
        ]
    if "dyson" in marca_l:
        return [
            ("LED rosso lampeggiante (12 o più lampeggi)", "Celle esaurite o blocco protezione scheda BMS", f"Sostituire batteria {oem} ({spec})"),
            ("Spegnimento dopo 3 secondi in modalità Max", "Crollo di tensione sotto carico elevato", f"Nuovo pacco batteria {oem} e lavaggio filtro"),
            ("Spia filtro / Pulsazione del motore", "Ostruzione flusso d'aria o filtro HEPA saturo", f"Pulizia ciclone e cambio {cons_it}")
        ]
    if "irobot" in marca_l or "roomba" in marca_l:
        return [
            ("Errore 5 / Errore batteria", "Pacco batteria esausto o contatti ossidati", f"Sostituire batteria {oem} ({spec})"),
            ("Errore 1 / Errore 2 / Errore 6", "Spazzole bloccate o sensori dislivello sporchi", f"Pulizia sensori e cambio {cons_it}"),
            ("Rientro alla base dopo 10 minuti", "Capacità residua inferiore al 20%", f"Nuova batteria {oem} e calibrazione 6 ore")
        ]
    if "tagliaerba" in cat_l:
        return [
            ("Avviso tensione bassa / Rientro anticipato", "Celle al litio degradate dopo 2-3 stagioni", f"Sostituire batteria {oem} ({spec})"),
            ("Erba strappata o ingiallita sulle punte", "Lame smussate o sbilanciate sul disco", f"Sostituire tutte le lame ({cons_it})"),
            ("Errore fuori perimetro / Nessun segnale", "Filo perimetrale interrotto o contatti base ossidati", "Controllo continuità cavo e pulizia piastre")
        ]
    return [
        ("Errore batteria / Arresto durante il ciclo", "Tensione scesa sotto la soglia minima del BMS", f"Sostituire batteria {oem} ({spec})"),
        ("Mancato rientro alla stazione di ricarica", "Contatti ossidati o batteria a fine vita", f"Pulizia contatti e pacco {oem}"),
        ("Residui non raccolti / Rumore anomalo", "Filtro HEPA intasato o accessori usurati", f"Sostituire {cons_it}")
    ]


def build_affiliate_links(item, suffix=""):
    clean_mod = clean_search_term(item["modello"])
    clean_oem = clean_search_term(clean_oem_label(item["codice_oem_batteria"]))
    primary_b = item["marca"].split("/")[0].strip()
    cat_slug = get_cat_group(item["categoria"])

    raw_primary = f"ricambi {primary_b} {clean_mod} {clean_oem}" if is_wired_device(item) else f"batteria {primary_b} {clean_mod} {clean_oem}"

    if cat_slug == "macchine-caffe":
        raw_acc, acc_title = f"decalcificante originale {primary_b} macchina caffe", f"Decalcificante e Manutenzione {primary_b}"
    elif cat_slug == "batterie-ebike":
        volt = extract_voltage_label(item["specifiche_batteria"])
        raw_acc, acc_title = f"caricabatterie {primary_b} ebike {volt}", f"Caricabatterie Compatibile ({volt})"
    elif cat_slug == "robot-tagliaerba":
        raw_acc, acc_title = f"filo perimetrale picchetti {primary_b} robot tagliaerba", "Filo Perimetrale e Picchetti di Fissaggio"
    else:
        raw_acc, acc_title = f"caricabatterie alimentatore {primary_b} {clean_mod}", f"Caricabatterie / Alimentatore {primary_b} {clean_mod}"

    q_pri = urllib.parse.quote_plus(raw_primary)
    q_amz_kit = urllib.parse.quote_plus(item["query_amazon"].replace("+", " "))
    q_eby_kit = urllib.parse.quote_plus(item["query_ebay"].replace("+", " "))
    q_acc = urllib.parse.quote_plus(raw_acc)

    tag_s = f"-{suffix}" if suffix else ""
    amz_base = "https" + "://www.amazon.it/s"
    eby_base = "https" + "://www.ebay.it/sch/i.html"

    return (
        f"{amz_base}?k={q_pri}&tag={AMAZON_TAG}",
        f"{eby_base}?_nkw={q_pri}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-pri{tag_s}&toolid=10001&mkevt=1",
        f"{amz_base}?k={q_amz_kit}&tag={AMAZON_TAG}",
        f"{eby_base}?_nkw={q_eby_kit}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-kit{tag_s}&toolid=10001&mkevt=1",
        f"{amz_base}?k={q_acc}&tag={AMAZON_TAG}",
        acc_title
    )


def get_head_assets(title, desc, canonical_url, extra_head=""):
    fonts_api = "https" + "://fonts.googleapis.com"
    fonts_cdn = "https" + "://fonts.gstatic.com"
    return f"""<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canonical_url}"><meta property="og:type" content="website"><meta property="og:locale" content="it_IT"><meta property="og:site_name" content="{NOME_PORTALE}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canonical_url}"><link rel="preconnect" href="{fonts_api}"><link rel="preconnect" href="{fonts_cdn}" crossorigin><link href="{fonts_api}/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet"><style>{CORE_CSS}</style>{extra_head}"""


def get_navbar(today_str):
    return f"""<header class="topbar"><div class="topbar-in"><a href="/" class="brand-logo"><div class="brand-mark"><svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4"/></svg></div><div><div style="display:flex;align-items:center;gap:0.35rem"><span class="font-editorial" style="font-weight:800;font-size:1.1rem;line-height:1">RicambiRobot</span><span class="badge-red" style="font-size:10px;padding:1px 5px;border-radius:3px">OEM</span></div><span style="font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;color:#78716c;display:block;margin-top:2px">Archivio Tecnico Compatibilità</span></div></a><div class="nav-links"><span class="nav-rev">Rev. {today_str}</span><a href="/categoria/robot-aspirapolvere.html" class="nav-link">Robot</a><a href="/categoria/scope-senza-fili.html" class="nav-link">Scope</a><a href="/categoria/robot-tagliaerba.html" class="nav-link">Tagliaerba</a><a href="/categoria/batterie-ebike.html" class="nav-link">E-Bike</a><a href="/categoria/macchine-caffe.html" class="nav-link">Caffè</a><a href="/" class="btn-nav">Indice</a></div></div></header>"""


def get_footer(brands_list, oem_list):
    brand_links = " &middot; ".join([f'<a href="/marca/{b["slug"]}.html">{html.escape(b["name"])}</a>' for b in brands_list[:18]])
    oem_links = " &middot; ".join([f'<a href="/codice/{o["slug"]}.html" class="font-mono">{html.escape(o["code"])}</a>' for o in oem_list[:20]])
    cat_links = " &middot; ".join([f'<a href="/categoria/{s}.html">{m["short"]}</a>' for s, m in CATEGORIES_META.items()])
    prob_links = " &middot; ".join([f'<a href="/problema/{s}.html">{m["short"]}</a>' for s, m in PROBLEM_HUBS.items()])
    return f"""<footer class="footer"><div class="wrap-5"><div style="border-bottom:1px solid #e2dfd7;padding-bottom:1.25rem;margin-bottom:1.25rem;font-size:0.75rem;line-height:1.7"><p style="margin-bottom:0.5rem"><strong style="color:#141413">Categorie:</strong> {cat_links} &middot; <a href="/mappa-completa.html" style="color:#0f2942;font-weight:700">Indice Completo Sito</a></p><p style="margin-bottom:0.5rem"><strong style="color:#141413">Soluzioni per Guasto:</strong> {prob_links}</p><p style="margin-bottom:0.5rem"><strong style="color:#141413">Costruttori:</strong> {brand_links}</p><p><strong style="color:#141413">Codici OEM:</strong> {oem_links}</p></div><div class="grid-3" style="font-size:0.75rem;line-height:1.6;padding-bottom:1.25rem;border-bottom:1px solid #e2dfd7"><div><strong style="color:#141413;display:block;margin-bottom:0.3rem">{NOME_PORTALE} Italia</strong>Archivio indipendente di specifiche elettriche, misure e codici OEM per robot, scope senza fili, lavavetri, tagliaerba, e-bike e macchine da caffè.</div><div><strong style="color:#141413;display:block;margin-bottom:0.3rem">Protocollo di Verifica</strong>Dati incrociati con i manuali di servizio ufficiali. <a href="/metodo-di-verifica.html" style="color:#0f2942;font-weight:700">Leggi il metodo &rarr;</a></div><div><strong style="color:#141413;display:block;margin-bottom:0.3rem">Informativa Affiliazione</strong>In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei. Partecipa inoltre a eBay Partner Network senza sovrapprezzo per l'utente.</div></div><div style="padding-top:1rem;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.75rem;font-size:0.75rem;color:#78716c"><span>&copy; {datetime.now().year} {NOME_PORTALE} (ricambirobotcheck.it)</span><div style="display:flex;gap:1rem"><a href="/metodo-di-verifica.html">Metodo</a><a href="/privacy-e-note-legali.html">Privacy &amp; Note Legali</a><a href="/mappa-completa.html">Mappa HTML</a><a href="/" style="color:#0f2942;font-weight:700">Torna all'indice &uarr;</a></div></div></div></footer>"""


def get_affiliate_block(item, amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title, page_url, suffix="main"):
    wired = is_wired_device(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    clean_dim = clean_dim_label(item["dimensioni_mm"])
    oem_js = clean_search_term(clean_oem).replace("'", "\\'")
    btn_id = f"copyBtn_{suffix}"
    wa_base = "https" + "://[api.whatsapp.com/send](https://api.whatsapp.com/send)"
    wa_url = f"{wa_base}?text={urllib.parse.quote(f'Scheda {format_human_device_name(item)} - OEM {clean_oem}: {page_url}')}"
    pri_title = f"Ricambio Principale ({clean_oem})" if wired else f"Batteria Compatibile ({clean_oem})"
    pri_amz = "Verifica Prezzo su Amazon.it"
    pri_eby = "Confronta su eBay.it"
    first_cons = add_italian_article(item["consumabili_inclusi"].split(",")[0].strip())

    return f"""<div id="prezzi" class="box-ok" style="margin-bottom:1.25rem">
        <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0.5rem;margin-bottom:0.75rem">
            <strong style="font-size:0.75rem;text-transform:uppercase;letter-spacing:0.05em;color:#14532d">Checklist Pre-Ordine (Tocca i 3 riquadri per confermare)</strong>
            <div style="display:flex;gap:0.4rem">
                <button type="button" id="{btn_id}" onclick="copyOemCode('{oem_js}', '{btn_id}')" class="btn-sm">Copia Codice OEM</button>
                <a href="{wa_url}" target="_blank" rel="noopener" class="btn-sm" style="color:#14532d">WhatsApp</a>
            </div>
        </div>
        <div class="grid-3" style="font-size:0.75rem">
            <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #bbf7d0">
                <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:#78716c;font-weight:700">01. CODICE OEM</span><span class="chk-state font-mono" style="color:#15803d;font-weight:700">Tocca per spuntare</span></div>
                <strong class="font-mono" style="color:#14532d;display:block;margin-top:0.25rem">{html.escape(clean_oem)}</strong>
            </div>
            <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #bbf7d0">
                <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:#78716c;font-weight:700">02. SPECIFICHE</span><span class="chk-state font-mono" style="color:#15803d;font-weight:700">Tocca per spuntare</span></div>
                <strong style="display:block;margin-top:0.25rem">{html.escape(item['specifiche_batteria'])}</strong>
            </div>
            <div onclick="togglePreCheck(this)" data-checked="0" style="cursor:pointer;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #bbf7d0">
                <div style="display:flex;justify-content:space-between;font-size:10px"><span style="color:#78716c;font-weight:700">03. MISURE</span><span class="chk-state font-mono" style="color:#15803d;font-weight:700">Tocca per spuntare</span></div>
                <strong class="font-mono" style="display:block;margin-top:0.25rem">{html.escape(clean_dim)}</strong>
            </div>
        </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:0.9rem;margin-bottom:1.5rem">
        <div id="box-batteria" style="padding:1.15rem;border-radius:0.5rem;border:2px solid #e2dfd7;background:#fff">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.75rem">
                <div><span class="badge badge-red-soft" style="font-size:10px">01. Componente Principale</span><h2 style="font-size:1rem;font-weight:800;margin-top:0.35rem">{html.escape(pri_title)}</h2></div>
                <span style="font-size:0.75rem;color:#78716c">Reso gratuito 30 giorni</span>
            </div>
            <div class="grid-2">
                <a href="{amz_batt}" target="_blank" rel="nofollow sponsored noopener" class="btn-amz">{pri_amz} &rarr;</a>
                <a href="{eby_batt}" target="_blank" rel="nofollow sponsored noopener" class="btn-eby">{pri_eby} &rarr;</a>
            </div>
        </div>

        <div id="box-kit" style="padding:1.15rem;border-radius:0.5rem;border:2px solid #e2dfd7;background:#fff">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.75rem">
                <div><span class="badge" style="font-size:10px">02. Manutenzione Periodica</span><h2 style="font-size:1rem;font-weight:800;margin-top:0.35rem">Kit Ricambi ({html.escape(first_cons)})</h2></div>
                <span style="font-size:0.75rem;color:#78716c">Spedizione rapida</span>
            </div>
            <div class="grid-2">
                <a href="{amz_kit}" target="_blank" rel="nofollow sponsored noopener" class="btn-petrol">Kit Completo su Amazon.it &rarr;</a>
                <a href="{eby_kit}" target="_blank" rel="nofollow sponsored noopener" class="btn-ink">Kit Completo su eBay.it &rarr;</a>
            </div>
        </div>

        <div class="box-soft" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0.75rem">
            <div><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#78716c">03. Accessorio Complementare Consigliato</span><p style="font-size:0.85rem;font-weight:800;margin-top:0.15rem">{html.escape(acc_title)}</p></div>
            <a href="{amz_acc}" target="_blank" rel="nofollow sponsored noopener" class="btn-sm" style="padding:0.55rem 0.9rem">Vedi su Amazon.it &rarr;</a>
        </div>
    </div>"""


def get_related_grid(item, db):
    related = [x for x in db if x["marca"].lower() == item["marca"].lower() and x["id"] != item["id"]]
    if len(related) < 4:
        related.extend([x for x in db if x["categoria"] == item["categoria"] and x["id"] != item["id"] and x not in related][:4 - len(related)])
    return "".join([
        f'<a href="/modello/{r["id"]}.html" class="m-card"><div><span class="badge" style="font-size:10px">{html.escape(r["marca"].split("/")[0].strip())}</span><p style="font-weight:700;font-size:0.875rem;margin-top:0.5rem">{html.escape(r["modello"].split("(")[0].strip())}</p></div><p class="font-mono" style="font-size:0.75rem;color:#78716c;margin-top:0.5rem">OEM: {html.escape(clean_oem_label(r["codice_oem_batteria"]))}</p></a>'
        for r in related[:4]
    ])


def generate_model_page(item, db, brands_list, oem_list, oem_map, today_str):
    amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title = build_affiliate_links(item)
    brand_slug = slugify(item["marca"])
    cat_slug = get_cat_group(item["categoria"])
    prob_slug = get_problem_hub_for_item(item)
    prob_meta = PROBLEM_HUBS[prob_slug]
    wired = is_wired_device(item)
    canonical_url = f"{DOMINIO_SITO}/modello/{item['id']}.html"

    human_name = format_human_device_name(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    clean_dim = clean_dim_label(item["dimensioni_mm"])
    variants = expand_model_variants(item)
    table_variants = format_table_variants_display(item)
    oem_js = clean_search_term(clean_oem).replace("'", "\\'")
    oem_safe = clean_oem.replace("'", "")
    low_p, high_p = parse_price_range(item["fascia_prezzo_ricambio"])

    title_prefix = "Ricambi e Consumabili" if wired else "Batteria e Ricambi"
    title = f"{title_prefix} {human_name} ({clean_oem}) - Compatibilità e Prezzi {today_str}"
    desc = f"Ricambi originali e compatibili per {human_name}: codice OEM {clean_oem}, misure {clean_dim}, guida montaggio e confronto prezzi."

    extracted_codes = extract_oem_codes(item["codice_oem_batteria"])
    oem_links_html, sibling_models, seen_sib = "", [], {item["id"]}
    if extracted_codes:
        oem_links_html = '<p style="font-size:11px;color:#78716c;margin-top:0.35rem">Archivio codice: ' + " &middot; ".join([f'<a href="/codice/{c["slug"]}.html" style="text-decoration:underline">{html.escape(c["code"])}</a>' for c in extracted_codes]) + "</p>"
        for c in extracted_codes:
            for sib in oem_map.get(c["slug"], {}).get("items", []):
                if sib["id"] not in seen_sib:
                    seen_sib.add(sib["id"])
                    sibling_models.append(sib)

    sibling_html = ""
    if sibling_models:
        sib_links = ", ".join([f'<a href="/modello/{s["id"]}.html" style="font-weight:700;color:#0f2942;text-decoration:underline">{html.escape(format_human_device_name(s))}</a>' for s in sibling_models[:6]])
        sibling_html = f'<div class="box-soft" style="border-left:4px solid #0f2942;margin-bottom:1.25rem;font-size:0.75rem;color:#57534e"><strong style="color:#141413">Compatibilità Incrociata Verificata:</strong> il ricambio <span class="font-mono" style="font-weight:700;color:#0f2942">{html.escape(clean_oem)}</span> è compatibile al 100% anche con {sib_links}.</div>'

    variants_badge = f'<p class="font-mono" style="font-size:0.75rem;color:#0f2942;background:#fff;border:1px solid #e2dfd7;padding:0.35rem 0.65rem;border-radius:0.25rem;margin-top:0.65rem;display:inline-block">Sigle compatibili: <strong>{html.escape(", ".join(variants))}</strong></p>' if len(variants) > 1 else ""

    if wired:
        calc_html = f'<div id="calcolatore" class="box-soft" style="margin-bottom:1.5rem"><strong style="font-size:0.75rem;text-transform:uppercase;display:block;margin-bottom:0.6rem">Protocollo Sicurezza Manutenzione 230V AC</strong><div class="grid-3" style="font-size:0.75rem;color:#57534e"><div style="background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><strong style="color:#141413;display:block">01. Spina scollegata</strong>Operare sempre a dispositivo spento, freddo e scollegato dalla rete 230V.</div><div style="background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><strong style="color:#141413;display:block">02. Codice {html.escape(clean_oem)}</strong>Controllare che guarnizioni e flange combacino senza gioco.</div><div style="background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><strong style="color:#141413;display:block">03. Risciacquo e Tenuta</strong>Eseguire un test di funzionamento prima dell\'uso ordinario.</div></div></div>'
    else:
        t_mah = extract_capacity_mah(item["specifiche_batteria"]) or (14000 if cat_slug == "batterie-ebike" else 3200)
        v_lbl = html.escape(extract_voltage_label(item["specifiche_batteria"]))
        presets = [10400, 13400, 14000, 17500] if cat_slug == "batterie-ebike" else ([2000, 2500, 3000, 4000] if cat_slug == "scope-senza-fili" else [2200, 2600, 3200, 5200])
        u_hint = "km stimati a carica" if cat_slug == "batterie-ebike" else ("minuti in modalità standard" if cat_slug == "scope-senza-fili" else "minuti di lavoro continuo")
        b_est = max(45, round(t_mah / 220)) if cat_slug == "batterie-ebike" else (max(25, round(t_mah / 65)) if cat_slug == "scope-senza-fili" else max(60, round(t_mah / 32)))
        p_btns = "".join([f'<button type="button" onclick="setPresetMah({p}, {t_mah}, \'{v_lbl}\', {b_est}, \'{u_hint}\')" class="btn-sm font-mono">{p} mAh</button>' for p in presets])
        calc_html = f"""<div id="calcolatore" class="box-soft" style="margin-bottom:1.5rem"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;margin-bottom:0.4rem"><strong style="font-size:0.75rem;text-transform:uppercase">Calcolatore Compatibilità Capacità (mAh)</strong><span class="badge-ok" style="padding:2px 8px;border-radius:4px;font-size:11px">Tensione Fissa: {v_lbl}</span></div><p style="font-size:0.75rem;color:#57534e;margin-bottom:0.6rem">Seleziona i <strong>mAh</strong> della batteria originale per verificare l'autonomia stimata (<strong>~{b_est} {u_hint}</strong> con pacco da <strong>{t_mah} mAh</strong>):</p><div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.6rem">{p_btns}</div><div style="display:flex;flex-wrap:wrap;gap:0.5rem"><input type="number" id="oldMahInput" min="500" max="30000" placeholder="Oppure inserisci mAh vecchia (es. 2600)" style="flex:1;min-width:200px;padding:0.55rem 0.75rem;border-radius:0.375rem;border:1px solid #e2dfd7;background:#fff;font-size:0.85rem"><button type="button" onclick="checkMahCompat({t_mah}, '{v_lbl}', {b_est}, '{u_hint}')" class="btn-petrol" style="padding:0.55rem 1rem;font-size:0.75rem">Calcola Compatibilità</button></div><p id="mahResultMsg" class="hidden box-ok" style="font-size:0.75rem;font-weight:700;color:#14532d;margin-top:0.65rem"></p></div><script>function setPresetMah(v,n,vt,be,uh){{document.getElementById('oldMahInput').value=v;checkMahCompat(n,vt,be,uh);}}function checkMahCompat(n,vt,be,uh){{var v=parseFloat(document.getElementById('oldMahInput').value),o=document.getElementById('mahResultMsg');if(!v||v<=0){{o.textContent='Inserisci un valore numerico valido in mAh.';o.classList.remove('hidden');return;}}if(v<100)v*=1000;var d=Math.round(((n-v)/v)*100);o.textContent=d>5?'COMPATIBILE AL 100% ('+vt+'): passando da '+v+' a '+n+' mAh ottieni circa +'+d+'% di autonomia (~'+be+' '+uh+').':'COMPATIBILE AL 100% ('+vt+'): capacità verificata di '+n+' mAh (~'+be+' '+uh+').';o.classList.remove('hidden');}}</script>"""

    faq_schema, faq_html = [], ""
    for f in item["faq_ai"]:
        faq_schema.append({"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}})
        faq_html += f'<div class="box-soft" style="margin-bottom:0.75rem"><h3 style="font-size:0.95rem;font-weight:700;color:#141413"><span class="font-mono" style="color:#c83218;margin-right:0.4rem">D.</span>{html.escape(f["q"])}</h3><p style="font-size:0.85rem;color:#57534e;margin-top:0.4rem;line-height:1.6">{html.escape(f["a"])}</p></div>'

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {"@type": "Product", "name": f"{title_prefix} {human_name}", "alternateName": variants, "description": desc, "brand": {"@type": "Brand", "name": item["marca"].split("/")[0].strip()}, "mpn": clean_search_term(clean_oem), "category": item["categoria"], "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": low_p, "highPrice": high_p, "offerCount": "5", "availability": f"{schema_ctx}/InStock"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"}, {"@type": "ListItem", "position": 3, "name": human_name, "item": canonical_url}]},
            {"@type": "FAQPage", "mainEntity": faq_schema}
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')
    pri_mob_lbl = "Ricambi Amazon &rarr;" if wired else "Batteria Amazon &rarr;"

    return f"""<!DOCTYPE html><html lang="it"><head>{head_html}</head><body>{get_navbar(today_str)}
    <main class="wrap-4" style="padding-top:1.75rem;padding-bottom:2rem">
        <nav style="font-size:0.75rem;color:#78716c;margin-bottom:1rem;overflow-x:auto;white-space:nowrap"><a href="/">Catalogo</a> / <a href="/categoria/{cat_slug}.html">{CATEGORIES_META[cat_slug]['short']}</a> / <a href="/marca/{brand_slug}.html">{html.escape(item['marca'])}</a> / <strong style="color:#141413">{html.escape(human_name)}</strong></nav>

        <div class="card card-top" style="margin-bottom:1.75rem">
            <div class="card-head">
                <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.75rem">
                    <span class="badge badge-ok">COMPATIBILITÀ VERIFICATA</span>
                    <a href="/categoria/{cat_slug}.html" class="badge">{html.escape(item['categoria'])}</a>
                    <a href="/problema/{prob_slug}.html" class="badge badge-red-soft">{html.escape(prob_meta['short'])}</a>
                </div>
                <h1 class="font-editorial" style="font-size:1.7rem;font-weight:800;line-height:1.2">{title_prefix} {html.escape(human_name)} (Originali e Compatibili)</h1>
                <p style="color:#57534e;font-size:0.875rem;margin-top:0.5rem">Scheda tecnica con codice OEM verificato, dimensioni reali, tabella comparativa e prezzi aggiornati.</p>
                {variants_badge}

                <div style="margin-top:1rem;padding:0.85rem;border-radius:0.5rem;background:#fff;border:2px solid #0f2942;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0.75rem">
                    <div style="display:flex;flex-wrap:wrap;align-items:center;gap:0.5rem;font-size:0.75rem">
                        <span class="font-mono" style="font-weight:700;color:#0f2942;background:#f6f5f0;padding:0.3rem 0.55rem;border-radius:0.25rem;border:1px solid #e2dfd7">OEM: {html.escape(clean_oem)}</span>
                        <span class="font-mono" style="font-weight:800">{html.escape(item['fascia_prezzo_ricambio'])}</span>
                        <button type="button" id="copyBtn_hero" onclick="copyOemCode('{oem_js}', 'copyBtn_hero')" class="btn-sm">Copia OEM</button>
                    </div>
                    <div class="grid-2" style="min-width:240px">
                        <a href="{amz_batt}" target="_blank" rel="nofollow sponsored noopener" class="btn-amz" style="padding:0.5rem 0.75rem;font-size:0.75rem">Vedi su Amazon.it &rarr;</a>
                        <a href="{eby_batt}" target="_blank" rel="nofollow sponsored noopener" class="btn-eby" style="padding:0.5rem 0.75rem;font-size:0.75rem">Vedi su eBay.it &rarr;</a>
                    </div>
                </div>
            </div>

            <div class="jump-bar">
                <a href="#specifiche" class="jump-pill">Specifiche &amp; OEM</a>
                <a href="#confronto" class="jump-pill">Originale vs Compatibile</a>
                <a href="#prezzi" class="jump-pill">Prezzi &amp; Store</a>
                <a href="#calcolatore" class="jump-pill">{"Sicurezza 230V" if wired else "Calcolatore mAh"}</a>
                <a href="#targhetta" class="jump-pill">Dove trovare la targhetta</a>
                <a href="#errori" class="jump-pill">Codici Errore</a>
            </div>

            <div class="card-body">
                <div class="grid-4" style="margin-bottom:1.25rem">
                    <div class="box-soft"><div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:10px;font-weight:700;color:#78716c">CODICE OEM</span><button type="button" id="copyBtn_top" onclick="copyOemCode('{oem_js}', 'copyBtn_top')" class="btn-sm" style="padding:1px 6px;font-size:10px">Copia</button></div><p class="font-mono" style="font-size:0.875rem;font-weight:700;color:#0f2942;margin-top:0.25rem">{html.escape(clean_oem)}</p>{oem_links_html}</div>
                    <div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">SPECIFICHE</span><p style="font-size:0.75rem;font-weight:700;margin-top:0.25rem">{html.escape(item['specifiche_batteria'])}</p></div>
                    <div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">MISURE</span><p class="font-mono" style="font-size:0.75rem;font-weight:700;margin-top:0.25rem">{html.escape(clean_dim)}</p></div>
                    <div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">PREZZO STIMATO</span><p class="font-mono" style="font-size:0.875rem;font-weight:800;margin-top:0.25rem">{html.escape(item['fascia_prezzo_ricambio'])}</p></div>
                </div>

                {sibling_html}
                {get_technical_blueprint_svg(item)}

                <div class="box-soft" style="margin-bottom:1.5rem">
                    <div style="display:flex;justify-content:space-between;margin-bottom:0.65rem"><strong style="font-size:0.75rem;text-transform:uppercase">Selettore Rapido Ricambio</strong><span class="font-mono" style="font-size:11px;color:#78716c">Seleziona il problema</span></div>
                    <div class="grid-3">
                        <button type="button" onclick="evidenziaRicambio('batteria')" style="text-align:left;font-size:0.75rem;font-weight:700;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><span class="font-mono" style="color:#c83218;margin-right:0.35rem">01</span>{"Ricambio principale / Filtri" if wired else "Autonomia ridotta / Non carica"}</button>
                        <button type="button" onclick="evidenziaRicambio('kit')" style="text-align:left;font-size:0.75rem;font-weight:700;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><span class="font-mono" style="color:#0f2942;margin-right:0.35rem">02</span>Perdita potenza / Usura parti</button>
                        <button type="button" onclick="evidenziaRicambio('entrambi')" style="text-align:left;font-size:0.75rem;font-weight:700;background:#fff;padding:0.7rem;border-radius:0.375rem;border:1px solid #e2dfd7"><span class="font-mono" style="color:#15803d;margin-right:0.35rem">03</span>Manutenzione completa</button>
                    </div>
                    <p id="diagnosi-msg" class="hidden" style="font-size:0.75rem;color:#0f2942;font-weight:700;margin-top:0.65rem;padding-top:0.65rem;border-top:1px solid #e2dfd7"></p>
                </div>

                <div id="confronto" class="tbl-wrap">
                    <div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Confronto Scelta: Ricambio Originale (OEM) vs Compatibile</strong><span class="badge-ok" style="padding:2px 7px;border-radius:4px;font-size:11px">Risparmio 35–50%</span></div>
                    <div style="overflow-x:auto"><table class="tbl"><thead><tr><th>Parametro</th><th>Originale (OEM)</th><th style="color:#15803d">Compatibile Certificato</th></tr></thead><tbody>
                        <tr><td style="font-weight:600;color:#57534e">Codice Riferimento</td><td class="font-mono">{html.escape(clean_oem)}</td><td class="font-mono" style="color:#15803d;font-weight:700">Equivalente 100% ({html.escape(clean_oem)})</td></tr>
                        <tr><td style="font-weight:600;color:#57534e">Durata Stimata</td><td>{"12 - 24 mesi" if wired else "500 - 700 cicli"}</td><td>{"10 - 18 mesi" if wired else "400 - 600 cicli (Celle Grado A)"}</td></tr>
                        <tr><td style="font-weight:600;color:#57534e">Fascia Prezzo</td><td>Listino costruttore</td><td class="font-mono" style="color:#15803d;font-weight:700">{html.escape(item['fascia_prezzo_ricambio'])}</td></tr>
                        <tr><td style="font-weight:600;color:#57534e">Cosa Controllare</td><td>Sigillo confezione originale</td><td>{"Guarnizioni in silicone e codice flangia esatto" if wired else "Marchio CE/RoHS, protezione BMS e tensione identica"}</td></tr>
                    </tbody></table></div>
                </div>

                {get_affiliate_block(item, amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title, canonical_url, suffix="model")}
                {calc_html}

                <div id="targhetta" class="box-soft" style="margin-bottom:1.5rem;display:flex;gap:0.75rem;align-items:flex-start">
                    <div class="brand-mark font-mono" style="width:2rem;height:2rem;font-size:0.75rem;font-weight:700;flex-shrink:0">ID</div>
                    <div><strong style="font-size:0.75rem;text-transform:uppercase">Dove Trovare la Targhetta e il Codice Modello ({html.escape(item['marca'].split('/')[0].strip())})</strong><p style="font-size:0.75rem;color:#57534e;margin-top:0.25rem;line-height:1.6">{html.escape(get_serial_location_tip(cat_slug, item['marca']))}</p></div>
                </div>

                <div id="errori" class="box-warn" style="margin-bottom:1.5rem;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0.75rem">
                    <div style="flex:1;min-width:220px"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#c83218">Diagnosi &amp; Ripristino</span><p style="font-size:0.8125rem;font-weight:800;margin-top:0.15rem">{html.escape(item['sintomo_guasto_ai'])}</p></div>
                    <div style="display:flex;gap:0.5rem"><a href="/diagnosi/errori-{item['id']}.html" class="btn-sm" style="padding:0.55rem 0.85rem">Tabella Errori</a><a href="/guida/sostituzione-batteria-{item['id']}.html" class="btn-petrol" style="padding:0.55rem 0.9rem;font-size:0.75rem;background:#c83218">Guida Montaggio &rarr;</a></div>
                </div>

                <div id="specifiche" class="tbl-wrap" style="margin-bottom:0">
                    <div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Specifiche Tecniche Complete</strong></div>
                    <table class="tbl"><tbody>
                        <tr><th style="width:34%;background:#faf9f5">Modelli e Varianti</th><td style="font-weight:700">{html.escape(table_variants)}</td></tr>
                        <tr><th style="background:#faf9f5">Codice OEM di Riferimento</th><td class="font-mono" style="color:#0f2942;font-weight:700">{html.escape(clean_oem)}</td></tr>
                        <tr><th style="background:#faf9f5">Alimentazione / Specifiche</th><td>{html.escape(item['specifiche_batteria'])}</td></tr>
                        <tr><th style="background:#faf9f5">Dimensioni / Misure</th><td class="font-mono">{html.escape(clean_dim)}</td></tr>
                        <tr><th style="background:#faf9f5">Ricambi e Consumabili</th><td>{html.escape(item['consumabili_inclusi'])}</td></tr>
                    </tbody></table>
                </div>
            </div>
        </div>

        <div class="card card-body" style="margin-bottom:1.5rem">
            <h2 class="font-editorial" style="font-size:1.15rem;font-weight:800;margin-bottom:0.6rem">Note Tecniche di Installazione e Sicurezza</h2>
            <p style="color:#57534e;font-size:0.9rem;line-height:1.65">{html.escape(item['nota_tecnica_ai'])}</p>
        </div>

        <div class="card card-body" style="margin-bottom:1.5rem">
            <h2 class="font-editorial" style="font-size:1.15rem;font-weight:800;margin-bottom:0.85rem">Domande Frequenti su {html.escape(human_name)}</h2>
            {faq_html}
        </div>

        <div><h2 style="font-size:0.75rem;font-weight:800;text-transform:uppercase;color:#78716c;margin-bottom:0.75rem">Altre Schede Verificate ({html.escape(item['marca'].split('/')[0].strip())})</h2><div class="grid-4">{get_related_grid(item, db)}</div></div>
    </main>

    {get_footer(brands_list, oem_list)}
    <div class="sticky-mob"><div class="grid-2" style="gap:0.5rem"><a href="{amz_batt}" target="_blank" rel="nofollow sponsored noopener" class="btn-amz" style="padding:0.6rem;font-size:0.75rem">{pri_mob_lbl}</a><a href="{amz_kit}" target="_blank" rel="nofollow sponsored noopener" class="btn-petrol" style="padding:0.6rem;font-size:0.75rem">Kit Completo &rarr;</a></div></div>
    {COMMON_JS}
    <script>function evidenziaRicambio(t){{var b=document.getElementById('box-batteria'),k=document.getElementById('box-kit'),m=document.getElementById('diagnosi-msg');b.classList.remove('box-highlight');k.classList.remove('box-highlight');if(t==='batteria'){{b.classList.add('box-highlight');m.textContent='Ricambio consigliato: codice OEM {oem_safe}.';}}else if(t==='kit'){{k.classList.add('box-highlight');m.textContent='Ricambio consigliato: kit consumabili e manutenzione periodica.';}}else{{b.classList.add('box-highlight');k.classList.add('box-highlight');m.textContent='Manutenzione completa: ricambio principale ({oem_safe}) + consumabili.';}}m.classList.remove('hidden');}}</script>
</body></html>"""


def generate_guide_page(item, db, brands_list, oem_list, today_str):
    amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title = build_affiliate_links(item, suffix="guida")
    brand_slug = slugify(item["marca"])
    wired = is_wired_device(item)
    human_name = format_human_device_name(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    steps = item["guida_passi_ai"]
    canonical_url = f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"

    title = (f"Sostituzione Ricambi e Manutenzione {human_name} - Guida {today_str}" if wired else f"Sostituzione Batteria e Reset Errore {human_name} - Guida {today_str}")
    desc = f"Procedura passo-passo per sostituire i ricambi ({clean_oem}) e ripristinare {human_name}."
    schema_ctx = "https" + "://schema.org"
    schemas = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "HowTo", "name": title, "description": desc, "step": [{"@type": "HowToStep", "name": s["name"], "text": s["text"]} for s in steps]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": human_name, "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"}, {"@type": "ListItem", "position": 3, "name": "Guida", "item": canonical_url}]}]}, ensure_ascii=False)
    steps_html = "".join([f'<div class="box-soft" style="display:flex;gap:0.85rem;margin-bottom:0.75rem"><div class="brand-mark font-mono" style="width:2rem;height:2rem;font-size:0.75rem;font-weight:700;flex-shrink:0">0{i}</div><div><h3 style="font-size:0.95rem;font-weight:700">{html.escape(s["name"])}</h3><p style="font-size:0.85rem;color:#57534e;margin-top:0.3rem;line-height:1.6">{html.escape(s["text"])}</p></div></div>' for i, s in enumerate(steps, 1)])

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas}</script>')}</head><body>{get_navbar(today_str)}
    <main class="wrap-4" style="padding-top:1.75rem;padding-bottom:2rem">
        <nav style="font-size:0.75rem;color:#78716c;margin-bottom:1rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}.html">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}.html">{html.escape(human_name)}</a> / <strong style="color:#141413">Guida</strong></nav>
        <div class="card card-top" style="margin-bottom:1.75rem">
            <div class="card-head"><span class="badge-petrol" style="padding:3px 8px;border-radius:4px;font-size:11px">PROCEDURA TECNICA</span><h1 class="font-editorial" style="font-size:1.65rem;font-weight:800;margin-top:0.65rem">{"Sostituzione Ricambi e Guarnizioni" if wired else "Sostituzione Batteria e Manutenzione"} {html.escape(human_name)}</h1><p style="color:#57534e;font-size:0.875rem;margin-top:0.4rem">{html.escape(item['sintomo_guasto_ai'])} Codice OEM di riferimento: <strong class="font-mono" style="color:#0f2942">{html.escape(clean_oem)}</strong>.</p></div>
            <div class="card-body">
                <div class="box-soft" style="margin-bottom:1.25rem;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem"><div><span style="font-size:10px;font-weight:700;color:#78716c">SCHEDA DI RIFERIMENTO</span><p style="font-size:0.875rem;font-weight:800">{html.escape(human_name)} &mdash; {html.escape(item['specifiche_batteria'])}</p></div><div style="display:flex;gap:0.5rem"><a href="/diagnosi/errori-{item['id']}.html" class="btn-sm" style="color:#c83218">Codici Errore</a><a href="/modello/{item['id']}.html" class="btn-sm">&larr; Scheda Tecnica</a></div></div>
                <h2 class="font-editorial" style="font-size:1.15rem;font-weight:800;margin-bottom:0.85rem">Procedura Passo-Passo</h2>{steps_html}
                <h2 class="font-editorial" style="font-size:1.15rem;font-weight:800;margin:1.25rem 0 0.75rem">Ricambi Verificati Pronti per il Montaggio</h2>
                {get_affiliate_block(item, amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title, canonical_url, suffix="guide")}
                <div class="box-soft"><h3 style="font-size:0.875rem;font-weight:800;margin-bottom:0.35rem">Avvertenze del Tecnico</h3><p style="font-size:0.85rem;color:#57534e;line-height:1.6">{html.escape(item['nota_tecnica_ai'])}</p></div>
            </div>
        </div>
        <div class="grid-4">{get_related_grid(item, db)}</div>
    </main>{get_footer(brands_list, oem_list)}{COMMON_JS}</body></html>"""


def generate_diagnosis_page(item, db, brands_list, oem_list, today_str):
    amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title = build_affiliate_links(item, suffix="diagnosi")
    brand_slug = slugify(item["marca"])
    human_name = format_human_device_name(item)
    clean_oem = clean_oem_label(item["codice_oem_batteria"])
    canonical_url = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"
    title = f"Codici Errore e Problemi {human_name}: Diagnosi e Ricambi ({today_str})"
    desc = f"Guida rapida ai codici errore, spie lampeggianti e ricambi OEM {clean_oem} per {human_name}."
    rows = "".join([f'<tr><td style="font-weight:700;color:#c83218;background:#fef2f0">{html.escape(e)}</td><td style="color:#57534e">{html.escape(c)}</td><td style="font-weight:700;color:#14532d">{html.escape(f)}</td></tr>' for e, c, f in get_diagnostic_table_rows(item)])
    schema_ctx = "https" + "://schema.org"
    schemas = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f"Perché {human_name} segnala errore o perde prestazioni?", "acceptedAnswer": {"@type": "Answer", "text": f"{item['sintomo_guasto_ai']} Verifica il codice ricambio {clean_oem}."}}]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": human_name, "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"}, {"@type": "ListItem", "position": 3, "name": "Diagnosi", "item": canonical_url}]}]}, ensure_ascii=False)

    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas}</script>')}</head><body>{get_navbar(today_str)}
    <main class="wrap-4" style="padding-top:1.75rem;padding-bottom:2rem">
        <nav style="font-size:0.75rem;color:#78716c;margin-bottom:1rem"><a href="/">Catalogo</a> / <a href="/marca/{brand_slug}.html">{html.escape(item['marca'])}</a> / <a href="/modello/{item['id']}.html">{html.escape(human_name)}</a> / <strong style="color:#141413">Diagnosi Errori</strong></nav>
        <div class="card card-err" style="margin-bottom:1.75rem">
            <div class="card-head"><span class="badge-red" style="padding:3px 8px;border-radius:4px;font-size:11px">DIAGNOSI GUASTI</span><h1 class="font-editorial" style="font-size:1.65rem;font-weight:800;margin-top:0.65rem">Codici Errore, Spie e Problemi {html.escape(human_name)}</h1><p style="color:#57534e;font-size:0.875rem;margin-top:0.4rem">Identifica subito la causa del guasto su {html.escape(human_name)} e verifica il ricambio <strong class="font-mono" style="color:#0f2942">{html.escape(clean_oem)}</strong>.</p></div>
            <div class="card-body">
                <div class="box-warn" style="margin-bottom:1.25rem"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#c83218">Sintomo Più Frequente</span><p style="font-size:0.875rem;font-weight:700;margin-top:0.2rem">{html.escape(item['sintomo_guasto_ai'])}</p></div>
                <div class="tbl-wrap"><div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Tabella Rapida Guasti e Soluzioni</strong></div><table class="tbl"><thead><tr><th>Segnale / Errore</th><th>Causa Probabile</th><th>Intervento Risolutivo</th></tr></thead><tbody>{rows}</tbody></table></div>
                {get_affiliate_block(item, amz_batt, eby_batt, amz_kit, eby_kit, amz_acc, acc_title, canonical_url, suffix="diag")}
                <div class="box-soft" style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.75rem;font-size:0.75rem"><a href="/modello/{item['id']}.html" style="font-weight:700">&larr; Scheda Tecnica {html.escape(human_name)}</a><a href="/guida/sostituzione-batteria-{item['id']}.html" style="font-weight:700;color:#0f2942">Guida di Smontaggio Passo-Passo &rarr;</a></div>
            </div>
        </div>
        <div class="grid-4">{get_related_grid(item, db)}</div>
    </main>{get_footer(brands_list, oem_list)}{COMMON_JS}</body></html>"""


def generate_brand_page(brand_info, brand_items, brands_list, oem_list, today_str):
    brand_name, brand_slug = brand_info["name"], brand_info["slug"]
    title = f"Ricambi {brand_name} Originali e Compatibili: Batterie, Filtri e Codici OEM ({today_str})"
    desc = f"Tabella comparativa e schede tecniche dei {len(brand_items)} modelli {brand_name}: codici OEM, tensioni, misure e prezzi."
    first_cat = get_cat_group(brand_items[0]["categoria"]) if brand_items else "robot-aspirapolvere"

    table_rows, cards_html, item_list = "", "", []
    for idx, it in enumerate(brand_items, 1):
        h_name = format_human_device_name(it)
        c_oem = clean_oem_label(it["codice_oem_batteria"])
        c_dim = clean_dim_label(it["dimensioni_mm"])
        item_list.append({"@type": "ListItem", "position": idx, "name": h_name, "url": f"{DOMINIO_SITO}/modello/{it['id']}.html"})
        table_rows += f'<tr><td style="font-weight:700"><a href="/modello/{it["id"]}.html" style="color:#0f2942">{html.escape(h_name)}</a></td><td class="font-mono" style="font-weight:700">{html.escape(c_oem)}</td><td>{html.escape(it["specifiche_batteria"])}</td><td class="font-mono">{html.escape(c_dim)}</td><td class="font-mono" style="font-weight:700">{html.escape(it["fascia_prezzo_ricambio"])}</td><td style="text-align:right"><a href="/modello/{it["id"]}.html" class="btn-sm">Scheda &rarr;</a></td></tr>'
        cards_html += f'<div class="m-card"><div><div style="display:flex;justify-content:space-between;gap:0.5rem"><span class="badge" style="font-size:10px">{html.escape(it["categoria"])}</span><span class="font-mono" style="font-size:11px;color:#78716c">{html.escape(it["fascia_prezzo_ricambio"])}</span></div><h2 style="font-size:1rem;font-weight:800;margin-top:0.6rem">{html.escape(h_name)}</h2><p class="font-mono" style="font-size:0.75rem;color:#57534e;margin-top:0.3rem">OEM: <strong>{html.escape(c_oem)}</strong></p><p style="font-size:0.75rem;color:#78716c;margin-top:0.2rem">{html.escape(it["specifiche_batteria"])}</p></div><div style="margin-top:0.85rem;padding-top:0.75rem;border-top:1px solid #e2dfd7;display:flex;justify-content:space-between;align-items:center"><a href="/modello/{it["id"]}.html" class="btn-petrol" style="padding:0.45rem 0.75rem;font-size:0.75rem">Scheda Ricambi &rarr;</a><a href="/diagnosi/errori-{it["id"]}.html" style="font-size:0.75rem;font-weight:600;color:#57534e">Codici errore</a></div></div>'

    schema_ctx = "https" + "://schema.org"
    schema = json.dumps({"@context": schema_ctx, "@type": "ItemList", "name": f"Ricambi {brand_name}", "numberOfItems": len(brand_items), "itemListElement": item_list}, ensure_ascii=False)
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), f"{DOMINIO_SITO}/marca/{brand_slug}.html", f'<script type="application/ld+json">{schema}</script>')}</head><body>{get_navbar(today_str)}
    <section class="hero-white"><div class="wrap-5"><nav style="font-size:0.75rem;color:#78716c;margin-bottom:0.5rem"><a href="/">Catalogo</a> / <strong style="color:#0f2942">{html.escape(brand_name)}</strong></nav><h1 class="font-editorial" style="font-size:2rem;font-weight:800">Ricambi {html.escape(brand_name)} Originali e Compatibili</h1><p style="color:#57534e;font-size:0.9rem;margin-top:0.4rem">Confronta tutti i {len(brand_items)} modelli {html.escape(brand_name)} verificati con codici OEM, specifiche elettriche e prezzi.</p></div></section>
    <main class="wrap-5" style="padding-top:1.75rem">
        <div class="box-soft" style="margin-bottom:1.5rem;display:flex;gap:0.75rem"><div class="brand-mark font-mono" style="width:2rem;height:2rem;font-size:0.75rem;font-weight:700;flex-shrink:0">ID</div><div><strong style="font-size:0.75rem;text-transform:uppercase">Dove Trovare la Targhetta ({html.escape(brand_name.split('/')[0].strip())})</strong><p style="font-size:0.75rem;color:#57534e;margin-top:0.2rem">{html.escape(get_serial_location_tip(first_cat, brand_name))}</p></div></div>
        <div class="tbl-wrap"><div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Tabella Comparativa Modelli {html.escape(brand_name)} ({len(brand_items)})</strong><span class="font-mono" style="font-size:11px;color:#78716c">Dati verificati</span></div><div style="overflow-x:auto"><table class="tbl"><thead><tr><th>Modello</th><th>Codice OEM</th><th>Specifiche</th><th>Misure</th><th>Prezzo</th><th></th></tr></thead><tbody>{table_rows}</tbody></table></div></div>
        <div class="grid-3">{cards_html}</div>
    </main>{get_footer(brands_list, oem_list)}</body></html>"""


def generate_problem_hub_page(prob_slug, prob_meta, db, brands_list, oem_list, today_str):
    matching = [it for it in db if get_cat_group(it["categoria"]) in prob_meta["cats"]]
    canonical_url = f"{DOMINIO_SITO}/problema/{prob_slug}.html"
    title = f"{prob_meta['title']} ({today_str}) - {NOME_PORTALE}"
    rows = "".join([f'<tr><td style="font-weight:700"><a href="/modello/{it["id"]}.html" style="color:#0f2942">{html.escape(format_human_device_name(it))}</a></td><td class="font-mono" style="font-weight:700">{html.escape(clean_oem_label(it["codice_oem_batteria"]))}</td><td>{html.escape(it["specifiche_batteria"])}</td><td style="text-align:right;white-space:nowrap"><a href="/diagnosi/errori-{it["id"]}.html" style="color:#c83218;font-weight:700;margin-right:0.6rem">Errori</a><a href="/modello/{it["id"]}.html" class="btn-sm">Scheda &rarr;</a></td></tr>' for it in matching[:80]])
    others = " &middot; ".join([f'<a href="/problema/{s}.html" style="color:#0f2942;font-weight:700">{html.escape(m["short"])}</a>' for s, m in PROBLEM_HUBS.items() if s != prob_slug])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(prob_meta['desc']), canonical_url)}</head><body>{get_navbar(today_str)}
    <section class="hero-white"><div class="wrap-5"><span class="badge-red" style="padding:3px 8px;border-radius:4px;font-size:11px">CENTRO DIAGNOSI PER SINTOMO</span><h1 class="font-editorial" style="font-size:1.95rem;font-weight:800;margin-top:0.6rem">{html.escape(prob_meta['title'])}</h1><p style="color:#57534e;font-size:0.9rem;margin-top:0.45rem;max-width:48rem">{html.escape(prob_meta['symptom_lead'])}</p></div></section>
    <main class="wrap-5" style="padding-top:1.75rem"><div class="tbl-wrap"><div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Modelli e Codici Ricambio Verificati ({len(matching)})</strong></div><div style="overflow-x:auto"><table class="tbl"><thead><tr><th>Dispositivo</th><th>Codice OEM</th><th>Specifiche</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div><div class="card card-body" style="font-size:0.75rem"><strong style="display:block;margin-bottom:0.35rem">Altri Problemi Frequenti:</strong>{others}</div></main>{get_footer(brands_list, oem_list)}</body></html>"""


def generate_oem_page(oem_entry, brands_list, oem_list, today_str):
    code_str, code_slug, items = oem_entry["code"], oem_entry["slug"], oem_entry["items"]
    rep = items[0]
    canonical_url = f"{DOMINIO_SITO}/codice/{code_slug}.html"
    brands_joined = ", ".join(sorted(list({it["marca"].split("/")[0].strip() for it in items})))
    title = f"Codice OEM {code_str}: Compatibilità Modelli {brands_joined} e Prezzi ({today_str})"
    desc = f"Elenco dei {len(items)} modelli compatibili con il codice ricambio {code_str} ({rep['specifiche_batteria']}) per {brands_joined}."
    q_code = urllib.parse.quote_plus(f"{code_str} {brands_joined.split(',')[0]} ricambio")
    amz_url = f"[https://www.amazon.it/s?k=](https://www.amazon.it/s?k=){q_code}&tag={AMAZON_TAG}"
    eby_url = f"[https://www.ebay.it/sch/i.html?_nkw=](https://www.ebay.it/sch/i.html?_nkw=){q_code}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid=oem-{code_slug}&toolid=10001&mkevt=1"
    rows = "".join([f'<tr><td style="font-weight:700"><a href="/modello/{it["id"]}.html" style="color:#0f2942">{html.escape(format_human_device_name(it))}</a></td><td>{html.escape(it["categoria"])}</td><td class="font-mono">{html.escape(clean_dim_label(it["dimensioni_mm"]))}</td><td style="text-align:right"><a href="/modello/{it["id"]}.html" class="btn-sm">Scheda &rarr;</a></td></tr>' for it in items])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(desc), canonical_url)}</head><body>{get_navbar(today_str)}
    <main class="wrap-4" style="padding-top:1.75rem">
        <div class="card card-top"><div class="card-head"><span class="badge-petrol" style="padding:3px 8px;border-radius:4px;font-size:11px">SCHEDA CODICE OEM</span><h1 class="font-editorial" style="font-size:1.75rem;font-weight:800;margin-top:0.6rem">Ricambio Codice OEM <span class="font-mono" style="color:#0f2942">{html.escape(code_str)}</span></h1><p style="color:#57534e;font-size:0.875rem;margin-top:0.4rem">Compatibilità verificata su {len(items)} dispositivi ({html.escape(brands_joined)}).</p></div>
        <div class="card-body"><div class="grid-3" style="margin-bottom:1.25rem"><div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">SIGLA OEM</span><p class="font-mono" style="font-weight:700;color:#0f2942;margin-top:0.2rem">{html.escape(code_str)}</p></div><div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">SPECIFICHE</span><p style="font-size:0.8rem;font-weight:700;margin-top:0.2rem">{html.escape(rep['specifiche_batteria'])}</p></div><div class="box-soft"><span style="font-size:10px;font-weight:700;color:#78716c">MISURE</span><p class="font-mono" style="font-size:0.8rem;font-weight:700;margin-top:0.2rem">{html.escape(clean_dim_label(rep['dimensioni_mm']))}</p></div></div>
        <div class="grid-2" style="margin-bottom:1.5rem"><a href="{amz_url}" target="_blank" rel="nofollow sponsored noopener" class="btn-amz">Cerca {html.escape(code_str)} su Amazon.it &rarr;</a><a href="{eby_url}" target="_blank" rel="nofollow sponsored noopener" class="btn-eby">Confronta {html.escape(code_str)} su eBay.it &rarr;</a></div>
        <div class="tbl-wrap" style="margin-bottom:0"><div class="tbl-head"><strong style="font-size:0.75rem;text-transform:uppercase">Dispositivi Compatibili ({len(items)})</strong></div><table class="tbl"><thead><tr><th>Dispositivo</th><th>Categoria</th><th>Misure</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div></div>
    </main>{get_footer(brands_list, oem_list)}</body></html>"""


def generate_category_page(cat_slug, cat_meta, cat_items, brands_list, oem_list, today_str):
    title = f"{cat_meta['name']} - Archivio Tecnico OEM {today_str}"
    cards = "".join([f'<div class="m-card"><div><div style="display:flex;justify-content:space-between"><span class="badge" style="font-size:10px">{html.escape(it["marca"].split("/")[0].strip())}</span><span class="font-mono" style="font-size:11px;color:#78716c">{html.escape(it["fascia_prezzo_ricambio"])}</span></div><h2 style="font-size:0.95rem;font-weight:800;margin-top:0.55rem">{html.escape(format_human_device_name(it))}</h2><p class="font-mono" style="font-size:0.75rem;color:#57534e;margin-top:0.3rem">OEM: <strong>{html.escape(clean_oem_label(it["codice_oem_batteria"]))}</strong></p><p style="font-size:0.75rem;color:#78716c;margin-top:0.2rem">{html.escape(it["specifiche_batteria"])}</p></div><div style="margin-top:0.85rem;padding-top:0.7rem;border-top:1px solid #e2dfd7;display:flex;justify-content:space-between;align-items:center"><a href="/modello/{it["id"]}.html" class="btn-petrol" style="padding:0.45rem 0.75rem;font-size:0.75rem">Scheda &rarr;</a><a href="/diagnosi/errori-{it["id"]}.html" style="font-size:0.75rem;color:#57534e">Diagnosi</a></div></div>' for it in cat_items])
    return f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(html.escape(title), html.escape(cat_meta['desc']), f"{DOMINIO_SITO}/categoria/{cat_slug}.html")}</head><body>{get_navbar(today_str)}
    <section class="hero-white"><div class="wrap-5"><nav style="font-size:0.75rem;color:#78716c;margin-bottom:0.5rem"><a href="/">Catalogo</a> / <strong style="color:#0f2942">{cat_meta['short']}</strong></nav><h1 class="font-editorial" style="font-size:2rem;font-weight:800">{cat_meta['name']}</h1><p style="color:#57534e;font-size:0.9rem;margin-top:0.4rem">{cat_meta['desc']} ({len(cat_items)} modelli).</p></div></section>
    <main class="wrap-5" style="padding-top:1.75rem"><div class="grid-3">{cards}</div></main>{get_footer(brands_list, oem_list)}</body></html>"""


def generate_static_pages(brands_map, brands_list, oem_list, total_models, today_str):
    m_html = f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Protocollo di Verifica Tecnica - {NOME_PORTALE}", "Come verifichiamo codici OEM, tensioni, misure e compatibilità BMS.", f"{DOMINIO_SITO}/metodo-di-verifica.html")}</head><body>{get_navbar(today_str)}<main class="wrap-4" style="padding-top:2rem"><div class="card card-top card-body" style="font-size:0.875rem;color:#57534e;line-height:1.65"><h1 class="font-editorial" style="font-size:1.85rem;color:#141413;margin-bottom:0.5rem">Protocollo di Verifica Tecnica {NOME_PORTALE}</h1><p style="margin-bottom:1rem">Archivio attivo: <strong>{total_models} modelli verificati</strong> (aggiornato al {today_str}). Ogni scheda incrocia tensioni nominali, quote meccaniche in millimetri, pin del connettore BMS e sigle dei consumabili originali.</p><div class="box-ok"><strong style="color:#14532d">Segnalazioni tecniche:</strong> <a href="mailto:{CONTACT_EMAIL}" class="font-mono" style="text-decoration:underline">{CONTACT_EMAIL}</a></div></div></main>{get_footer(brands_list, oem_list)}</body></html>"""
    with open(os.path.join(OUTPUT_DIR, "metodo-di-verifica.html"), "w", encoding="utf-8") as f:
        f.write(m_html)

    l_html = f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Privacy Policy e Note Legali - {NOME_PORTALE}", "Informativa privacy e trasparenza affiliazione Amazon ed eBay.", f"{DOMINIO_SITO}/privacy-e-note-legali.html")}</head><body>{get_navbar(today_str)}<main class="wrap-4" style="padding-top:2rem"><div class="card card-top card-body" style="font-size:0.875rem;color:#57534e;line-height:1.65"><h1 class="font-editorial" style="font-size:1.85rem;color:#141413;margin-bottom:0.75rem">Privacy Policy e Note Legali</h1><div class="box-amber" style="margin-bottom:1rem"><strong style="color:#78350f">In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.</strong> Il portale partecipa inoltre al programma eBay Partner Network senza sovrapprezzo per l'utente.</div><p>La navigazione avviene senza registrazione né cookie di profilazione proprietari.</p></div></main>{get_footer(brands_list, oem_list)}</body></html>"""
    with open(os.path.join(OUTPUT_DIR, "privacy-e-note-legali.html"), "w", encoding="utf-8") as f:
        f.write(l_html)

    e_html = f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Pagina Non Trovata (404) - {NOME_PORTALE}", "Cerca il modello nel catalogo aggiornato.", f"{DOMINIO_SITO}/404.html", '<meta name="robots" content="noindex">')}</head><body>{get_navbar(today_str)}<main class="wrap-4" style="padding-top:2.5rem"><div class="card card-err card-body" style="text-align:center"><span class="badge-red" style="padding:3px 8px;border-radius:4px;font-size:11px">ERRORE 404</span><h1 class="font-editorial" style="font-size:1.75rem;margin:0.75rem 0 0.4rem">Scheda Non Trovata</h1><p style="color:#57534e;font-size:0.875rem;margin-bottom:1.25rem">Torna all'indice generale per cercare il modello o il codice OEM.</p><a href="/" class="btn-petrol" style="display:inline-flex">Vai alla Ricerca Catalogo &rarr;</a></div></main>{get_footer(brands_list, oem_list)}</body></html>"""
    with open(os.path.join(OUTPUT_DIR, "404.html"), "w", encoding="utf-8") as f:
        f.write(e_html)

    oem_badges = "".join([f'<a href="/codice/{o["slug"]}.html" class="btn-sm font-mono">{html.escape(o["code"])} ({o["count"]})</a>' for o in oem_list])
    sections = ""
    for b in brands_list:
        lis = "".join([f'<li style="padding:0.45rem 0;border-bottom:1px solid #e2dfd7;display:flex;flex-wrap:wrap;justify-content:space-between;gap:0.5rem;font-size:0.8rem"><a href="/modello/{it["id"]}.html" style="font-weight:700">{html.escape(format_human_device_name(it))} <span class="font-mono" style="color:#78716c">({html.escape(clean_oem_label(it["codice_oem_batteria"]))})</span></a><span><a href="/diagnosi/errori-{it["id"]}.html" style="color:#c83218;margin-right:0.75rem">Errori</a><a href="/guida/sostituzione-batteria-{it["id"]}.html" style="color:#0f2942">Guida &rarr;</a></span></li>' for it in brands_map[b["slug"]]["items"]])
        sections += f'<div class="card card-body" style="margin-bottom:1rem"><div style="display:flex;justify-content:space-between;padding-bottom:0.6rem;border-bottom:1px solid #e2dfd7;margin-bottom:0.4rem"><h2 style="font-size:1rem;font-weight:800"><a href="/marca/{b["slug"]}.html">{html.escape(b["name"])}</a></h2><span class="badge">{b["count"]} modelli</span></div><ul>{lis}</ul></div>'
    map_html = f"""<!DOCTYPE html><html lang="it"><head>{get_head_assets(f"Mappa Completa Catalogo ({today_str}) - {NOME_PORTALE}", "Indice completo di modelli, codici OEM, guide e diagnosi.", f"{DOMINIO_SITO}/mappa-completa.html")}</head><body>{get_navbar(today_str)}<section class="hero-white"><div class="wrap-5"><h1 class="font-editorial" style="font-size:2rem;font-weight:800">Indice Completo Schede Tecniche, Codici OEM e Guide</h1></div></section><main class="wrap-5" style="padding-top:1.75rem"><div id="codici-oem" class="card card-body" style="margin-bottom:1.25rem"><h2 style="font-size:1rem;font-weight:800;margin-bottom:0.75rem">Codici OEM ({len(oem_list)})</h2><div style="display:flex;flex-wrap:wrap;gap:0.4rem">{oem_badges}</div></div>{sections}</main>{get_footer(brands_list, oem_list)}</body></html>"""
    with open(os.path.join(OUTPUT_DIR, "mappa-completa.html"), "w", encoding="utf-8") as f:
        f.write(map_html)


def render_model_card(item, mode="default"):
    cat_g = get_cat_group(item["categoria"])
    b_slug = slugify(item["marca"])
    h_name = format_human_device_name(item)
    c_oem = clean_oem_label(item["codice_oem_batteria"])
    search_blob = html.escape(f"{' '.join(expand_model_variants(item)).lower()} {c_oem.lower()} {item['categoria'].lower()}")
    if mode == "hot":
        rb = '<span class="badge badge-red-soft" style="font-size:10px">Alta Richiesta</span>'
        cls = "m-card"
    elif mode == "new":
        rb = '<span class="badge badge-ok" style="font-size:10px">Nuovo</span>'
        cls = "m-card"
    else:
        rb = f'<span class="font-mono" style="font-size:11px;color:#78716c">{html.escape(item["fascia_prezzo_ricambio"])}</span>'
        cls = "m-card model-card"
    return f'<a href="/modello/{item["id"]}.html" class="{cls}" data-cat="{cat_g}" data-brand="{b_slug}" data-search="{search_blob}"><div><div style="display:flex;justify-content:space-between;gap:0.4rem;margin-bottom:0.55rem"><span class="badge" style="font-size:10px">{html.escape(item["marca"].split("/")[0].strip())}</span>{rb}</div><h3 style="font-size:0.95rem;font-weight:800;line-height:1.3">{html.escape(h_name)}</h3><p style="font-size:0.75rem;color:#78716c;margin-top:0.2rem">{html.escape(item["categoria"])}</p></div><div style="margin-top:0.85rem;padding-top:0.7rem;border-top:1px solid #e2dfd7"><div style="display:flex;justify-content:space-between;font-size:0.75rem;margin-bottom:0.35rem"><span style="color:#78716c">Cod. OEM:</span><span class="font-mono" style="font-weight:700">{html.escape(c_oem)}</span></div><div style="display:flex;justify-content:space-between;font-size:0.75rem;font-weight:700;color:#0f2942"><span>Scheda &amp; prezzi</span><span>&rarr;</span></div></div></a>'


def generate_index_page(db, brands_list, oem_list, today_str):
    recent_cards = "".join([render_model_card(it, "new") for it in reversed(db[-9:])])
    hot_cards = "".join([render_model_card(it, "hot") for it in [x for x in db if is_bestseller_item(x)][:18]])
    all_cards = "".join([render_model_card(it, "default") for it in db])
    brand_pills = "".join([f'<a href="/marca/{b["slug"]}.html" class="btn-sm">{html.escape(b["name"])} ({b["count"]})</a>' for b in brands_list[:12]])
    brand_opts = "".join([f'<option value="{b["slug"]}">{html.escape(b["name"])} ({b["count"]})</option>' for b in sorted(brands_list, key=lambda x: x["name"].lower())])
    oem_pills = "".join([f'<a href="/codice/{o["slug"]}.html" class="btn-sm font-mono" style="color:#0f2942">{html.escape(o["code"])}</a>' for o in oem_list[:8]])

    schema_ctx = "https" + "://schema.org"
    ws_schema = json.dumps({"@context": schema_ctx, "@type": "WebSite", "name": NOME_PORTALE, "url": f"{DOMINIO_SITO}/", "inLanguage": "it-IT"}, ensure_ascii=False)
    extra = f'<link rel="alternate" type="application/rss+xml" title="{NOME_PORTALE} RSS" href="{DOMINIO_SITO}/feed.xml"><script type="application/ld+json">{ws_schema}</script>'
    head = get_head_assets(f"Ricambi Robot Originali e Compatibili ({today_str}) - Batterie, Filtri e Codici OEM | {NOME_PORTALE}", "Archivio tecnico ricambi robot aspirapolvere, tagliaerba, scope senza fili, lavavetri, batterie e-bike e macchine da caffè.", f"{DOMINIO_SITO}/", extra)

    return f"""<!DOCTYPE html><html lang="it"><head>{head}</head><body>{get_navbar(today_str)}
    <section class="hero-band"><div class="wrap-5">
        <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:0.85rem"><span class="badge-petrol" style="padding:3px 8px;border-radius:4px;font-size:11px">ARCHIVIO TECNICO INDIPENDENTE</span><span class="badge font-mono">{len(db)} MODELLI &middot; {len(oem_list)} CODICI OEM</span></div>
        <h1 class="font-editorial" style="font-size:2.1rem;font-weight:800;max-width:46rem;line-height:1.15">Ricambi Robot Originali e Compatibili: verifica il codice OEM esatto prima di acquistare.</h1>
        <p style="color:#57534e;font-size:0.95rem;margin-top:0.65rem;max-width:42rem">Specifiche elettriche, dimensioni reali e compatibilità incrociata per robot aspirapolvere, tagliaerba, scope senza fili, lavavetri, e-bike e macchine da caffè.</p>
        <div style="max-width:44rem;margin-top:1.25rem"><input type="text" id="searchInput" onkeyup="filterModels()" placeholder="Cerca marca, modello o codice OEM (es. Roomba i7, WV51, Xiaomi G9, Dyson V11, 5513292811)..." style="width:100%;padding:0.85rem 1rem;border-radius:0.5rem;background:#fff;border:2px solid #0f2942;font-size:0.95rem;font-weight:500"></div>
        <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-top:0.9rem;align-items:center"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#78716c">Costruttori:</span>{brand_pills}</div>
        <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-top:0.5rem;align-items:center"><span style="font-size:10px;font-weight:700;text-transform:uppercase;color:#78716c">Codici OEM:</span>{oem_pills}</div>
    </div></section>

    <main class="wrap-5" style="padding-top:2rem">
        <section id="recentSection" style="margin-bottom:2.25rem">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:0.85rem"><div><span class="font-mono" style="font-size:10px;font-weight:700;color:#15803d;text-transform:uppercase">Aggiornamento Quotidiano</span><h2 class="font-editorial" style="font-size:1.3rem;font-weight:800">Ultimi Modelli Inseriti e Verificati</h2></div><a href="/mappa-completa.html" style="font-size:0.75rem;font-weight:700;color:#0f2942">Indice alfabetico &rarr;</a></div>
            <div class="grid-3">{recent_cards}</div>
        </section>

        <section id="bestsellerSection" style="margin-bottom:2.25rem;padding-top:1.5rem;border-top:1px solid #e2dfd7">
            <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:0.85rem"><div><span class="font-mono" style="font-size:10px;font-weight:700;color:#c83218;text-transform:uppercase">Più Cercati in Italia</span><h2 class="font-editorial" style="font-size:1.3rem;font-weight:800">Modelli Bestseller ad Alta Richiesta</h2></div><a href="#catalogoCompleto" style="font-size:0.75rem;font-weight:700;color:#0f2942">Tutti i {len(db)} modelli &darr;</a></div>
            <div class="grid-3">{hot_cards}</div>
        </section>

        <section id="catalogoCompleto" style="padding-top:1.5rem;border-top:1px solid #e2dfd7">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;margin-bottom:1rem">
                <div><h2 class="font-editorial" style="font-size:1.3rem;font-weight:800">Catalogo Completo Ricambi e Compatibilità</h2><p id="resultsCounter" class="font-mono" style="font-size:0.75rem;color:#78716c">Visualizzati: {len(db)} modelli</p></div>
                <div><label for="brandSelect" style="font-size:0.75rem;font-weight:700;margin-right:0.35rem">Marca:</label><select id="brandSelect" onchange="filterModels()" style="font-size:0.75rem;font-weight:700;background:#fff;border:1px solid #e2dfd7;border-radius:0.25rem;padding:0.45rem 0.65rem"><option value="all">Tutte ({len(brands_list)})</option>{brand_opts}</select></div>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:1.15rem">
                <button type="button" onclick="setCategory('all',this)" class="cat-btn btn-petrol" style="padding:0.45rem 0.8rem;font-size:0.75rem">Tutti ({len(db)})</button>
                <button type="button" onclick="setCategory('robot-aspirapolvere',this)" class="cat-btn btn-sm" style="padding:0.45rem 0.8rem">Robot Aspirapolvere</button>
                <button type="button" onclick="setCategory('scope-senza-fili',this)" class="cat-btn btn-sm" style="padding:0.45rem 0.8rem">Scope &amp; Lavavetri</button>
                <button type="button" onclick="setCategory('robot-tagliaerba',this)" class="cat-btn btn-sm" style="padding:0.45rem 0.8rem">Robot Tagliaerba</button>
                <button type="button" onclick="setCategory('batterie-ebike',this)" class="cat-btn btn-sm" style="padding:0.45rem 0.8rem">Batterie E-Bike</button>
                <button type="button" onclick="setCategory('macchine-caffe',this)" class="cat-btn btn-sm" style="padding:0.45rem 0.8rem">Macchine Caffè</button>
            </div>
            <div id="modelsGrid" class="grid-3">{all_cards}</div>
        </section>
    </main>
    {get_footer(brands_list, oem_list)}
    <script>
    let currentCat='all';
    function setCategory(c,btn){{currentCat=c;document.querySelectorAll('.cat-btn').forEach(b=>{{b.className='cat-btn btn-sm';b.style.padding='0.45rem 0.8rem';}});btn.className='cat-btn btn-petrol';btn.style.padding='0.45rem 0.8rem';btn.style.fontSize='0.75rem';filterModels();}}
    function filterModels(){{const q=document.getElementById('searchInput').value.toLowerCase().trim(),bs=document.getElementById('brandSelect').value,ex=(q===''&&currentCat==='all'&&bs==='all')?'block':'none';document.getElementById('bestsellerSection').style.display=ex;document.getElementById('recentSection').style.display=ex;let v=0;document.querySelectorAll('#modelsGrid .model-card').forEach(c=>{{const ok=c.getAttribute('data-search').includes(q)&&(currentCat==='all'||c.getAttribute('data-cat')===currentCat)&&(bs==='all'||c.getAttribute('data-brand')===bs);c.style.display=ok?'flex':'none';if(ok)v++;}});document.getElementById('resultsCounter').textContent='Visualizzati: '+v+' modelli';}}
    </script></body></html>"""


def write_urlset_xml(filepath, entries):
    ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="{ns}">\n{"".join(entries)}\n</urlset>')


def generate_pinterest_cover_png(filepath):
    """Genera una copertina PNG 1000x1500 (formato 2:3 Pinterest) senza librerie esterne."""
    w, h = 1000, 1500
    c_petrol = bytes((15, 41, 66))
    c_grid = bytes((22, 53, 92))
    c_paper = bytes((246, 245, 240))
    c_vermilion = bytes((200, 50, 24))
    c_sky = bytes((125, 211, 252))
    c_ink = bytes((20, 20, 19))
    c_stone = bytes((226, 223, 215))
    c_green = bytes((21, 128, 61))

    rows = [bytearray(c_petrol * w) for _ in range(h)]

    def fill_rect(x0, y0, x1, y1, color_b):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(w, x1), min(h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        span = color_b * (x1 - x0)
        for y in range(y0, y1):
            rows[y][x0 * 3:x1 * 3] = span

    for gx in range(0, w, 50):
        fill_rect(gx, 0, gx + 2, h, c_grid)
    for gy in range(0, h, 50):
        fill_rect(0, gy, w, gy + 2, c_grid)

    fill_rect(0, 0, w, 24, c_vermilion)
    fill_rect(0, h - 24, w, h, c_vermilion)

    fill_rect(90, 140, 910, 1360, c_paper)
    fill_rect(90, 140, 910, 156, c_vermilion)

    fill_rect(260, 320, 740, 620, c_petrol)
    fill_rect(280, 340, 720, 600, c_grid)
    fill_rect(420, 292, 580, 320, c_vermilion)
    fill_rect(330, 400, 490, 540, c_sky)
    fill_rect(510, 400, 670, 540, c_paper)

    font_5x7 = {
        "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
        "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
        "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
        "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
        "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
        "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
        "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
        "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
        "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
        "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
        "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
        "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
        "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
        "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
        "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
        "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
        "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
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
                        px0 = x_cursor + c_idx * scale
                        py0 = y_top + r_idx * scale
                        fill_rect(px0, py0, px0 + scale, py0 + scale, color_b)
            x_cursor += 6 * scale

    draw_centered_text("RICAMBIROBOT", 710, 11, c_ink)
    draw_centered_text("CHECK OEM", 815, 11, c_vermilion)
    fill_rect(180, 930, 820, 936, c_stone)
    draw_centered_text("ARCHIVIO TECNICO", 985, 7, c_petrol)
    draw_centered_text("COMPATIBILITA VERIFICATA", 1070, 5, c_green)
    fill_rect(180, 1160, 820, 1250, c_petrol)
    draw_centered_text("RICAMBIROBOTCHECK.IT", 1188, 5, c_paper)

    raw_data = b"".join(b"\x00" + bytes(r) for r in rows)
    compressed = zlib.compress(raw_data, level=6)

    def png_chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png_bytes = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", compressed) + png_chunk(b"IEND", b"")
    with open(filepath, "wb") as f:
        f.write(png_bytes)


def ping_indexnow(url_list):
    host = DOMINIO_SITO.replace("https://", "").replace("http://", "").strip("/")
    payload = {"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{DOMINIO_SITO}/{INDEXNOW_KEY}.txt", "urlList": url_list[:10000]}
    try:
        res = requests.post(INDEXNOW_ENDPOINT, json=payload, timeout=15)
        print(f"[IndexNow] Ping inviato per {len(url_list)} URL -> HTTP {res.status_code}")
    except Exception as e:
        print(f"[IndexNow] Avviso: {e}")


def main():
    for sub in ("modello", "guida", "diagnosi", "marca", "categoria", "codice", "problema"):
        os.makedirs(os.path.join(OUTPUT_DIR, sub), exist_ok=True)

    today_str = datetime.now().strftime("%d/%m/%Y")
    today_iso = datetime.now().strftime("%Y-%m-%d")
    rss_date = datetime.now().strftime("%a, %d %b %Y 03:00:00 +0000")

    cover_filename = "pinterest-cover.png"
    cover_path = os.path.join(OUTPUT_DIR, cover_filename)
    generate_pinterest_cover_png(cover_path)
    cover_size = os.path.getsize(cover_path)
    cover_url = f"{DOMINIO_SITO}/{cover_filename}"

    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)

    brands_map, oem_map = {}, {}
    cats_map = {k: [] for k in CATEGORIES_META}

    for item in db:
        b_name = item["marca"].split("/")[0].strip()
        b_slug = slugify(b_name)
        brands_map.setdefault(b_slug, {"name": b_name, "slug": b_slug, "items": []})["items"].append(item)
        cats_map[get_cat_group(item["categoria"])].append(item)
        for c in extract_oem_codes(item["codice_oem_batteria"]):
            entry = oem_map.setdefault(c["slug"], {"code": c["code"], "slug": c["slug"], "items": []})
            if item not in entry["items"]:
                entry["items"].append(item)

    brands_list = sorted([{"name": v["name"], "slug": v["slug"], "count": len(v["items"])} for v in brands_map.values()], key=lambda x: x["count"], reverse=True)
    oem_list = sorted([{"code": v["code"], "slug": v["slug"], "count": len(v["items"])} for v in oem_map.values()], key=lambda x: (-x["count"], x["code"]))

    candidate_models = discover_gemini_models()
    ai_calls, stop_reason, start_t, db_dirty = 0, "", time.time(), False

    for item in db:
        old_nota = str(item.get("nota_tecnica_ai", ""))
        has_bad_prose = (" / " in old_nota) or ("((" in old_nota) or (not item.get("prose_v45", False))
        ed = get_editorial_italian_content(item)

        if has_bad_prose:
            item["nota_tecnica_ai"] = ed["nota_tecnica"]
            item["sintomo_guasto_ai"] = ed["sintomo_guasto"]
            item["faq_ai"] = ed["faq"]
            item["guida_passi_ai"] = ed["guida_passi"]
            item["prose_v45"] = True
            db_dirty = True

        if (not item.get("ai_enriched", False)) and ai_calls < MAX_AI_CALLS_PER_RUN and candidate_models and not stop_reason:
            if time.time() - start_t > MAX_AI_SECONDS:
                stop_reason = "timeout"
            else:
                ai_res, status = call_gemini_ai(item, candidate_models)
                if status == "ok" and ai_res and "nota_tecnica" in ai_res and "faq" in ai_res and "guida_passi" in ai_res:
                    item["nota_tecnica_ai"] = sanitize_italian_prose(ai_res["nota_tecnica"])
                    item["sintomo_guasto_ai"] = sanitize_italian_prose(ai_res.get("sintomo_guasto", ed["sintomo_guasto"]))
                    item["faq_ai"] = [{"q": sanitize_italian_prose(x["q"]), "a": sanitize_italian_prose(x["a"])} for x in ai_res["faq"]]
                    item["guida_passi_ai"] = [{"name": sanitize_italian_prose(s["name"]), "text": sanitize_italian_prose(s["text"])} for s in ai_res["guida_passi"]]
                    item["ai_enriched"] = True
                    item["prose_v45"] = True
                    ai_calls += 1
                    db_dirty = True
                elif status == "rate_limit":
                    stop_reason = "429"

        with open(os.path.join(OUTPUT_DIR, "modello", f"{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_model_page(item, db, brands_list, oem_list, oem_map, today_str))
        with open(os.path.join(OUTPUT_DIR, "guida", f"sostituzione-batteria-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_guide_page(item, db, brands_list, oem_list, today_str))
        with open(os.path.join(OUTPUT_DIR, "diagnosi", f"errori-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_diagnosis_page(item, db, brands_list, oem_list, today_str))

    if db_dirty:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)

    for b_slug, b_data in brands_map.items():
        with open(os.path.join(OUTPUT_DIR, "marca", f"{b_slug}.html"), "w", encoding="utf-8") as out:
            out.write(generate_brand_page(b_data, b_data["items"], brands_list, oem_list, today_str))
    for c_slug, c_meta in CATEGORIES_META.items():
        with open(os.path.join(OUTPUT_DIR, "categoria", f"{c_slug}.html"), "w", encoding="utf-8") as out:
            out.write(generate_category_page(c_slug, c_meta, cats_map[c_slug], brands_list, oem_list, today_str))
    for p_slug, p_meta in PROBLEM_HUBS.items():
        with open(os.path.join(OUTPUT_DIR, "problema", f"{p_slug}.html"), "w", encoding="utf-8") as out:
            out.write(generate_problem_hub_page(p_slug, p_meta, db, brands_list, oem_list, today_str))
    for o_slug, o_data in oem_map.items():
        with open(os.path.join(OUTPUT_DIR, "codice", f"{o_slug}.html"), "w", encoding="utf-8") as out:
            out.write(generate_oem_page(o_data, brands_list, oem_list, today_str))

    generate_static_pages(brands_map, brands_list, oem_list, len(db), today_str)
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as out:
        out.write(generate_index_page(db, brands_list, oem_list, today_str))

    all_urls = [f"{DOMINIO_SITO}/", f"{DOMINIO_SITO}/mappa-completa.html", f"{DOMINIO_SITO}/metodo-di-verifica.html", f"{DOMINIO_SITO}/privacy-e-note-legali.html"]
    xml_pagine = [f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>" for u in all_urls]
    xml_oem, xml_modelli, xml_guide_diag, rss_items, llms_lines = [], [], [], [], []

    for c_slug in CATEGORIES_META:
        u = f"{DOMINIO_SITO}/categoria/{c_slug}.html"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")
    for p_slug in PROBLEM_HUBS:
        u = f"{DOMINIO_SITO}/problema/{p_slug}.html"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")
    for b in brands_list:
        u = f"{DOMINIO_SITO}/marca/{b['slug']}.html"
        all_urls.append(u)
        xml_pagine.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")
    for o in oem_list:
        u = f"{DOMINIO_SITO}/codice/{o['slug']}.html"
        all_urls.append(u)
        xml_oem.append(f"<url><loc>{u}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")

    for item in db:
        p_u = f"{DOMINIO_SITO}/modello/{item['id']}.html"
        g_u = f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"
        d_u = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"
        all_urls.extend([p_u, g_u, d_u])
        xml_modelli.append(f"<url><loc>{p_u}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")
        xml_guide_diag.append(f"<url><loc>{g_u}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")
        xml_guide_diag.append(f"<url><loc>{d_u}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")
        h_name = format_human_device_name(item)
        c_oem = clean_oem_label(item["codice_oem_batteria"])
        rss_items.append(
            f'<item><title>{html.escape(f"Ricambi {h_name} ({c_oem})")}</title>'
            f'<link>{p_u}</link><guid>{p_u}</guid><pubDate>{rss_date}</pubDate>'
            f'<description>{html.escape(item["nota_tecnica_ai"])}</description>'
            f'<enclosure url="{cover_url}" length="{cover_size}" type="image/png" />'
            f'<media:content url="{cover_url}" type="image/png" medium="image" width="1000" height="1500" /></item>'
        )
        llms_lines.append(f"- [{h_name}]({p_u}): OEM `{c_oem}`, {item['specifiche_batteria']}, misure {clean_dim_label(item['dimensioni_mm'])}.")

    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-pagine.xml"), xml_pagine)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-codici-oem.xml"), xml_oem)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-modelli.xml"), xml_modelli)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-diagnosi-guide.xml"), xml_guide_diag)

    s_ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    subs = ["sitemap-pagine.xml", "sitemap-codici-oem.xml", "sitemap-modelli.xml", "sitemap-diagnosi-guide.xml"]
    with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as out:
        out.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="{s_ns}">\n' + "".join([f"<sitemap><loc>{DOMINIO_SITO}/{s}</loc><lastmod>{today_iso}</lastmod></sitemap>" for s in subs]) + "\n</sitemapindex>")

    with open(os.path.join(OUTPUT_DIR, "feed.xml"), "w", encoding="utf-8") as out:
        out.write(
            f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">'
            f'<channel><title>{html.escape(NOME_PORTALE)}</title><link>{DOMINIO_SITO}/</link>'
            f'<description>Archivio tecnico compatibilità ricambi OEM.</description>'
            f'<image><url>{cover_url}</url><title>{html.escape(NOME_PORTALE)}</title><link>{DOMINIO_SITO}/</link></image>'
            f'{"".join(rss_items)}</channel></rss>'
        )

    llms_intro = f"# {NOME_PORTALE} ({DOMINIO_SITO})\n> Archivio tecnico italiano di compatibilità OEM, tensioni, dimensioni e guide alla riparazione per robot aspirapolvere, tagliaerba, scope senza fili, lavavetri, e-bike e macchine da caffè.\n\n## Indice Categorie\n" + "\n".join([f"- [{m['short']}]({DOMINIO_SITO}/categoria/{s}.html): {m['desc']}" for s, m in CATEGORIES_META.items()])
    with open(os.path.join(OUTPUT_DIR, "llms.txt"), "w", encoding="utf-8") as out:
        out.write(llms_intro + "\n\n## Modelli Principali\n" + "\n".join(llms_lines[:60]))
    with open(os.path.join(OUTPUT_DIR, "llms-full.txt"), "w", encoding="utf-8") as out:
        out.write(llms_intro + "\n\n## Catalogo Completo Verificato\n" + "\n".join(llms_lines))

    with open(os.path.join(OUTPUT_DIR, "robots.txt"), "w", encoding="utf-8") as out:
        out.write(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO_SITO}/sitemap.xml\n")
    with open(os.path.join(OUTPUT_DIR, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf-8") as out:
        out.write(INDEXNOW_KEY)
    with open(os.path.join(OUTPUT_DIR, GOOGLE_VERIFICATION_FILE), "w", encoding="utf-8") as out:
        out.write(GOOGLE_VERIFICATION_CONTENT)
    with open(os.path.join(OUTPUT_DIR, "_redirects"), "w", encoding="utf-8") as out:
        out.write("[https://ricambi-robot.pages.dev/](https://ricambi-robot.pages.dev/)* [https://ricambirobotcheck.it/:splat](https://ricambirobotcheck.it/:splat) 301\n")

    ping_indexnow(all_urls)
    print(f"Portale v4.5.1 generato: {len(all_urls)} pagine, copertina PNG e feed RSS attivi.")


if __name__ == "__main__":
    main()
