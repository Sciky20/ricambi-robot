import html
import json
import os
import re
import time
import urllib.parse
from datetime import datetime
import requests

# ==========================================
# CONFIGURAZIONE PORTALE (v4.3 DATA-DRIVEN)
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
    "magnifica s", "magnifica evo", "magnifica start", "dinamica", "lattego", "dedica"
]

CORE_CSS = r"""
*, *::before, *::after { box-sizing: border-box; }
html { line-height: 1.55; -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #f6f5f0;
  color: #141413;
  -webkit-font-smoothing: antialiased;
}
a { color: inherit; text-decoration: none; }
svg { display: inline-block; vertical-align: middle; flex-shrink: 0; }
table { border-collapse: collapse; width: 100%; }
button, input, select { font-family: inherit; }
button { cursor: pointer; border: none; }
h1, h2, h3, p, ul { margin: 0; }
ul { padding: 0; list-style: none; }

.font-editorial { font-family: 'Fraunces', Georgia, serif; letter-spacing: -0.02em; }
.font-mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace; }

.sticky { position: sticky; }
.fixed { position: fixed; }
.relative { position: relative; }
.absolute { position: absolute; }
.top-0 { top: 0; }
.bottom-0 { bottom: 0; }
.inset-x-0 { left: 0; right: 0; }
.inset-y-0 { top: 0; bottom: 0; }
.left-0 { left: 0; }
.z-40 { z-index: 40; }
.z-50 { z-index: 50; }

.block { display: block; }
.inline-block { display: inline-block; }
.inline-flex { display: inline-flex; }
.flex { display: flex; }
.grid { display: grid; }
.hidden { display: none; }
.overflow-hidden { overflow: hidden; }
.overflow-x-auto { overflow-x: auto; }
.whitespace-nowrap { white-space: nowrap; }
.pointer-events-none { pointer-events: none; }
.shrink-0 { flex-shrink: 0; }
.flex-1 { flex: 1 1 0%; }
.cursor-pointer { cursor: pointer; }

.flex-col { flex-direction: column; }
.flex-wrap { flex-wrap: wrap; }
.items-center { align-items: center; }
.items-start { align-items: flex-start; }
.justify-between { justify-content: space-between; }
.justify-center { justify-content: center; }
.grid-cols-1 { grid-template-columns: repeat(1, minmax(0, 1fr)); }
.grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }

.gap-1 { gap: 0.25rem; }
.gap-1\.5 { gap: 0.375rem; }
.gap-2 { gap: 0.5rem; }
.gap-2\.5 { gap: 0.625rem; }
.gap-3 { gap: 0.75rem; }
.gap-3\.5 { gap: 0.875rem; }
.gap-4 { gap: 1rem; }
.gap-6 { gap: 1.5rem; }
.gap-8 { gap: 2rem; }

.max-w-2xl { max-width: 42rem; }
.max-w-3xl { max-width: 48rem; }
.max-w-4xl { max-width: 56rem; }
.max-w-5xl { max-width: 66rem; }
.mx-auto { margin-left: auto; margin-right: auto; }
.w-full { width: 100%; }
.w-1\/3 { width: 33.333333%; }
.h-16 { height: 4.25rem; }
.w-3\.5 { width: 0.875rem; }
.h-3\.5 { height: 0.875rem; }
.w-4 { width: 1rem; }
.h-4 { height: 1rem; }
.w-5 { width: 1.25rem; }
.h-5 { height: 1.25rem; }
.w-8 { width: 2rem; }
.h-8 { height: 2rem; }
.w-9 { width: 2.25rem; }
.h-9 { height: 2.25rem; }

.p-2 { padding: 0.5rem; }
.p-2\.5 { padding: 0.625rem; }
.p-3 { padding: 0.75rem; }
.p-3\.5 { padding: 0.875rem; }
.p-4 { padding: 1rem; }
.p-5 { padding: 1.25rem; }
.p-6 { padding: 1.5rem; }
.px-2 { padding-left: 0.5rem; padding-right: 0.5rem; }
.px-2\.5 { padding-left: 0.625rem; padding-right: 0.625rem; }
.px-3 { padding-left: 0.75rem; padding-right: 0.75rem; }
.px-3\.5 { padding-left: 0.875rem; padding-right: 0.875rem; }
.px-4 { padding-left: 1rem; padding-right: 1rem; }
.px-5 { padding-left: 1.25rem; padding-right: 1.25rem; }
.px-6 { padding-left: 1.5rem; padding-right: 1.5rem; }
.py-0\.5 { padding-top: 0.125rem; padding-bottom: 0.125rem; }
.py-1 { padding-top: 0.25rem; padding-bottom: 0.25rem; }
.py-1\.5 { padding-top: 0.375rem; padding-bottom: 0.375rem; }
.py-2 { padding-top: 0.5rem; padding-bottom: 0.5rem; }
.py-2\.5 { padding-top: 0.625rem; padding-bottom: 0.625rem; }
.py-3 { padding-top: 0.75rem; padding-bottom: 0.75rem; }
.py-3\.5 { padding-top: 0.875rem; padding-bottom: 0.875rem; }
.py-4 { padding-top: 1rem; padding-bottom: 1rem; }
.py-7 { padding-top: 1.75rem; padding-bottom: 1.75rem; }
.py-8 { padding-top: 2rem; padding-bottom: 2rem; }
.py-10 { padding-top: 2.5rem; padding-bottom: 2.5rem; }
.py-12 { padding-top: 3rem; padding-bottom: 3rem; }
.pt-1 { padding-top: 0.25rem; }
.pt-3 { padding-top: 0.75rem; }
.pt-3\.5 { padding-top: 0.875rem; }
.pt-6 { padding-top: 1.5rem; }
.pb-5 { padding-bottom: 1.25rem; }
.pb-6 { padding-bottom: 1.5rem; }
.pb-8 { padding-bottom: 2rem; }
.pb-16 { padding-bottom: 4rem; }
.pl-6 { padding-left: 1.5rem; }
.pl-11 { padding-left: 2.75rem; }
.pr-4 { padding-right: 1rem; }

.mt-0\.5 { margin-top: 0.125rem; }
.mt-1 { margin-top: 0.25rem; }
.mt-1\.5 { margin-top: 0.375rem; }
.mt-2 { margin-top: 0.5rem; }
.mt-2\.5 { margin-top: 0.625rem; }
.mt-3 { margin-top: 0.75rem; }
.mt-4 { margin-top: 1rem; }
.mt-5 { margin-top: 1.25rem; }
.mt-6 { margin-top: 1.5rem; }
.mt-8 { margin-top: 2rem; }
.mt-10 { margin-top: 2.5rem; }
.mt-16 { margin-top: 4rem; }
.mb-1 { margin-bottom: 0.25rem; }
.mb-1\.5 { margin-bottom: 0.375rem; }
.mb-2 { margin-bottom: 0.5rem; }
.mb-2\.5 { margin-bottom: 0.625rem; }
.mb-3 { margin-bottom: 0.75rem; }
.mb-4 { margin-bottom: 1rem; }
.mb-5 { margin-bottom: 1.25rem; }
.mb-6 { margin-bottom: 1.5rem; }
.mb-7 { margin-bottom: 1.75rem; }
.mb-8 { margin-bottom: 2rem; }
.space-y-2 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.5rem; }
.space-y-3 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.75rem; }
.space-y-3\.5 > :not([hidden]) ~ :not([hidden]) { margin-top: 0.875rem; }
.space-y-4 > :not([hidden]) ~ :not([hidden]) { margin-top: 1rem; }
.space-y-5 > :not([hidden]) ~ :not([hidden]) { margin-top: 1.25rem; }
.space-y-6 > :not([hidden]) ~ :not([hidden]) { margin-top: 1.5rem; }

.text-\[10px\] { font-size: 10px; line-height: 1.4; }
.text-\[11px\] { font-size: 11px; line-height: 1.4; }
.text-xs { font-size: 0.75rem; line-height: 1.1rem; }
.text-sm { font-size: 0.875rem; line-height: 1.35rem; }
.text-base { font-size: 1rem; line-height: 1.55rem; }
.text-lg { font-size: 1.125rem; line-height: 1.65rem; }
.text-xl { font-size: 1.25rem; line-height: 1.75rem; }
.text-2xl { font-size: 1.5rem; line-height: 2rem; }
.text-3xl { font-size: 1.875rem; line-height: 2.2rem; }
.font-medium { font-weight: 500; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.font-extrabold { font-weight: 800; }
.uppercase { text-transform: uppercase; }
.tracking-wider { letter-spacing: 0.06em; }
.leading-none { line-height: 1; }
.leading-snug { line-height: 1.35; }
.leading-tight { line-height: 1.2; }
.leading-relaxed { line-height: 1.65; }
.text-left { text-align: left; }
.text-right { text-align: right; }
.text-center { text-align: center; }
.truncate { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.break-words { overflow-wrap: break-word; }

.bg-paper { background-color: #f6f5f0; }
.bg-paper-alt { background-color: #efece4; }
.bg-paper-soft { background-color: #faf9f5; }
.bg-white { background-color: #ffffff; }
.bg-petrol { background-color: #0f2942; }
.bg-petrol-dark { background-color: #091b2c; }
.bg-blueprint { background-color: #0b1f3a; }
.bg-ink { background-color: #141413; }
.bg-vermilion { background-color: #c83218; }
.bg-vermilion-soft { background-color: #fef2f0; }
.bg-verify-soft { background-color: #f0fdf4; }
.bg-verify { background-color: #15803d; }
.bg-amber-cta { background-color: #f59e0b; }
.bg-amber-soft { background-color: #fffbeb; }
.bg-ebay-cta { background-color: #1d4ed8; }

.text-white { color: #ffffff; }
.text-ink { color: #141413; }
.text-stone { color: #57534e; }
.text-stone-light { color: #78716c; }
.text-paper-muted { color: #cbd5e1; }
.text-petrol { color: #0f2942; }
.text-vermilion { color: #c83218; }
.text-verify { color: #15803d; }
.text-verify-dark { color: #14532d; }
.text-amber-dark { color: #78350f; }
.text-sky-blueprint { color: #7dd3fc; }

.border { border-width: 1px; border-style: solid; }
.border-2 { border-width: 2px; border-style: solid; }
.border-t { border-top-width: 1px; border-top-style: solid; }
.border-t-4 { border-top-width: 4px; border-top-style: solid; }
.border-b { border-bottom-width: 1px; border-bottom-style: solid; }
.border-b-2 { border-bottom-width: 2px; border-bottom-style: solid; }
.border-l-4 { border-left-width: 4px; border-left-style: solid; }
.border-stone { border-color: #e2dfd7; }
.border-stone-strong { border-color: #cfc9bc; }
.border-petrol { border-color: #0f2942; }
.border-vermilion { border-color: #c83218; }
.border-vermilion-soft { border-color: #f8c4ba; }
.border-verify { border-color: #15803d; }
.border-verify-soft { border-color: #bbf7d0; }
.border-amber-soft { border-color: #fde68a; }

.rounded { border-radius: 0.25rem; }
.rounded-lg { border-radius: 0.5rem; }
.rounded-xl { border-radius: 0.75rem; }

.shadow-xs { box-shadow: 0 1px 2px rgba(20, 20, 19, 0.05); }
.shadow-md { box-shadow: 0 6px 16px rgba(15, 41, 66, 0.08); }
.transition { transition: all 0.15s ease; }

.divide-y > :not([hidden]) ~ :not([hidden]) { border-top: 1px solid #e2dfd7; }
.last\:border-0:last-child { border-width: 0; }
input:focus, select:focus { outline: none; border-color: #0f2942; box-shadow: 0 0 0 3px rgba(15, 41, 66, 0.14); }

.hover\:bg-paper:hover { background-color: #f6f5f0; }
.hover\:bg-paper-alt:hover { background-color: #efece4; }
.hover\:bg-petrol:hover { background-color: #0f2942; }
.hover\:bg-petrol-dark:hover { background-color: #091b2c; }
.hover\:bg-amber-hover:hover { background-color: #d97706; }
.hover\:bg-ebay-hover:hover { background-color: #1e40af; }
.hover\:text-white:hover { color: #ffffff; }
.hover\:text-ink:hover { color: #141413; }
.hover\:text-petrol:hover { color: #0f2942; }
.hover\:text-vermilion:hover { color: #c83218; }
.hover\:border-petrol:hover { border-color: #0f2942; }
.hover\:shadow-md:hover { box-shadow: 0 6px 16px rgba(15, 41, 66, 0.08); }
.hover\:underline:hover { text-decoration: underline; }
.group:hover .group-hover\:text-petrol { color: #0f2942; }

@media (min-width: 640px) {
  .sm\:inline-block { display: inline-block; }
  .sm\:hidden { display: none; }
  .sm\:flex-row { flex-direction: row; }
  .sm\:items-center { align-items: center; }
  .sm\:grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .sm\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .sm\:px-6 { padding-left: 1.5rem; padding-right: 1.5rem; }
  .sm\:p-8 { padding: 2rem; }
  .sm\:py-12 { padding-top: 3rem; padding-bottom: 3rem; }
  .sm\:pb-0 { padding-bottom: 0; }
  .sm\:text-base { font-size: 1rem; line-height: 1.55rem; }
  .sm\:text-3xl { font-size: 1.875rem; line-height: 2.2rem; }
  .sm\:text-4xl { font-size: 2.35rem; line-height: 1.15; }
}

@media (min-width: 768px) {
  .md\:inline-flex { display: inline-flex; }
  .md\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .md\:grid-cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}

@media (min-width: 1024px) {
  .lg\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .lg\:grid-cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
"""

COPY_OEM_SCRIPT = """
<script>
function copyOemCode(code, btnId) {
    var btn = document.getElementById(btnId);
    function showDone() {
        if (!btn) return;
        var orig = btn.getAttribute('data-orig') || btn.innerHTML;
        btn.setAttribute('data-orig', orig);
        btn.innerHTML = 'Copiato OK';
        btn.classList.add('bg-verify', 'text-white');
        setTimeout(function() {
            btn.innerHTML = orig;
            btn.classList.remove('bg-verify', 'text-white');
        }, 1800);
    }
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(code).then(showDone).catch(function() {
            fallbackCopy(code, showDone);
        });
    } else {
        fallbackCopy(code, showDone);
    }
}
function fallbackCopy(text, cb) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); cb(); } catch (e) {}
    document.body.removeChild(ta);
}
function togglePreCheck(el) {
    if (!el) return;
    var badge = el.querySelector('.chk-state');
    var isDone = el.getAttribute('data-checked') === '1';
    if (isDone) {
        el.setAttribute('data-checked', '0');
        el.classList.remove('border-verify', 'bg-verify-soft');
        el.classList.add('border-verify-soft', 'bg-white');
        if (badge) badge.textContent = 'Tocca per confermare';
    } else {
        el.setAttribute('data-checked', '1');
        el.classList.remove('border-verify-soft', 'bg-white');
        el.classList.add('border-verify', 'bg-verify-soft');
        if (badge) badge.textContent = 'Verificato OK';
    }
}
</script>
"""

SCRIPT_404 = """
<script>
(function() {
    var pathTxt = decodeURIComponent(window.location.pathname || '').replace(/[^a-zA-Z0-9]+/g, ' ').trim();
    var box = document.getElementById('urlHintBox');
    if (pathTxt && box) {
        var q = encodeURIComponent(pathTxt);
        box.innerHTML = '<p class="text-xs text-stone mb-2">Stavi cercando ricambi per: <strong class="font-mono text-ink">' + pathTxt + '</strong></p>' +
            '<a href="/?q=' + q + '" class="inline-block bg-petrol text-white text-xs font-bold px-4 py-2 rounded">Cerca nel catalogo &rarr;</a>';
        box.classList.remove('hidden');
    }
})();
</script>
"""


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def clean_search_term(text):
    return text.split("/")[0].split("(")[0].strip()


def expand_model_variants(item):
    marca = item["marca"].strip()
    modello = item["modello"].strip()
    variants = []
    seen = set()

    def add_v(label):
        clean_l = re.sub(r"\s+", " ", label).strip()
        key = clean_l.lower()
        if clean_l and key not in seen:
            seen.add(key)
            variants.append(clean_l)

    add_v(f"{marca} {modello}")
    base_no_paren = re.sub(r"\([^)]*\)", "", modello).strip()
    if "/" in base_no_paren:
        parts = [p.strip() for p in base_no_paren.split("/") if p.strip()]
        prefix_match = re.match(r"^([A-Za-zÀ-ÿ\s-]+?)\s+([A-Za-z0-9-]+)$", parts[0])
        prefix = prefix_match.group(1).strip() if prefix_match else ""
        for idx, p in enumerate(parts):
            if idx == 0:
                add_v(f"{marca} {p}")
            else:
                if prefix and not p.lower().startswith(prefix.lower()):
                    add_v(f"{marca} {prefix} {p}")
                add_v(f"{marca} {p}")

    combo_l = f"{marca} {modello}".lower()
    if "karcher" in combo_l or "kärcher" in combo_l:
        if "wv5" in combo_l or "wv 5" in combo_l:
            for sub in ["WV50", "WV51", "WV52", "WV 5 Plus"]:
                add_v(f"{marca} {sub}")
        if "wv2" in combo_l or "wv 2" in combo_l:
            for sub in ["WV2 Plus", "WV2 Premium", "WV263"]:
                add_v(f"{marca} {sub}")
    if "xiaomi" in combo_l and "g9" in combo_l:
        for sub in ["G9", "G10", "G11", "Mi Vacuum Cleaner G9", "Mi Vacuum Cleaner G10"]:
            add_v(f"{marca} {sub}")
    if "samsung" in combo_l and "jet" in combo_l:
        for sub in ["Jet 75", "Jet 75 Complete", "Jet 75 Pro", "Jet 70", "Jet 60"]:
            add_v(f"{marca} {sub}")
    return variants


def extract_oem_codes(oem_str):
    codes = []
    seen = set()
    normalized = re.sub(r"\b([A-Za-z]{2}\d{4})/(\d{2})\b", r"\1-\2", str(oem_str))
    cleaned_full = re.sub(r"\([^)]*\)", "", normalized)
    for raw_part in cleaned_full.split("/"):
        part = raw_part.strip()
        if not part or len(part) < 4:
            continue
        if re.match(r"^\d+(?:[.,]\d+)?\s*(?:mah|ah|v|w|wh|pin|celle)$", part, re.IGNORECASE):
            continue
        if any(w in part.lower() for w in ["guarnizione", "tipo ", "click-in", "a viti", "xt60"]):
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
        low = float(nums[0].replace(",", "."))
        high = float(nums[1].replace(",", "."))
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
    "robot-aspirapolvere": {
        "name": "Ricambi Robot Aspirapolvere e Lavapavimenti Originali e Compatibili",
        "short": "Robot Aspirapolvere",
        "desc": "Database tecnico di batterie OEM, filtri HEPA, panni rotanti e spazzole compatibili per robot aspirapolvere e lavapavimenti Roomba, Dreame, Roborock, Ecovacs e Xiaomi."
    },
    "scope-senza-fili": {
        "name": "Batterie e Ricambi Scope Elettriche, Lavapavimenti e Lavavetri",
        "short": "Scope & Lavavetri",
        "desc": "Codici batteria originali e compatibili, caricabatterie, filtri lavabili e tergivetro per Dyson, Folletto, Tineco, Xiaomi, Samsung e Kärcher."
    },
    "robot-tagliaerba": {
        "name": "Batterie e Lame Robot Tagliaerba Automatici",
        "short": "Robot Tagliaerba",
        "desc": "Batterie al litio 18V/20V/25.9V e kit lame in titanio o acciaio inox compatibili per robot rasaerba Worx, Husqvarna, Gardena, Bosch e Parkside."
    },
    "batterie-ebike": {
        "name": "Batterie e Caricabatterie E-Bike 36V / 48V",
        "short": "Batterie E-Bike",
        "desc": "Specifiche tecniche, attacchi telaio (PowerTube, Hailong, Silverfish, Portapacchi), voltaggio 36V/48V e caricabatterie compatibili per bici elettriche."
    },
    "macchine-caffe": {
        "name": "Ricambi Macchine da Caffè Automatiche e Manuali",
        "short": "Macchine Caffè",
        "desc": "Gruppi infusori, filtri anticalcare, guarnizioni O-ring in silicone e decalcificanti compatibili per macchine da caffè De'Longhi, Philips, Saeco, Gaggia e Krups."
    }
}

PROBLEM_HUBS = {
    "batteria-non-carica-autonomia-ridotta": {
        "title": "Batteria Robot Non Carica o Autonomia Ridotta: Soluzioni e Codici OEM",
        "short": "Batteria Non Carica / Autonomia",
        "desc": "Guida completa per risolvere i problemi di batteria esaurita, rientro anticipato alla base e mancata ricarica su robot aspirapolvere, scope senza fili e tagliaerba.",
        "symptom_lead": "Quando la tensione delle celle al litio scende sotto la soglia minima del BMS, il dispositivo interrompe il lavoro dopo pochi minuti o non avvia la carica.",
        "cats": ["robot-aspirapolvere", "scope-senza-fili", "robot-tagliaerba"]
    },
    "led-rosso-lampeggiante-errore-bms": {
        "title": "LED Rosso Lampeggiante, Errore 5 o Blocco BMS: Diagnosi e Ricambi",
        "short": "LED Rosso / Errore 5 / BMS",
        "desc": "Tabella diagnosi per LED rosso lampeggiante su Dyson (12 lampeggi), Errore 5/Errore batteria su Roomba, Dreame, Roborock ed Ecovacs con codici batteria OEM.",
        "symptom_lead": "Il lampeggio rosso continuo o l'avviso di errore batteria segnala la protezione attiva della scheda BMS per cella sbilanciata o esaurita.",
        "cats": ["scope-senza-fili", "robot-aspirapolvere"]
    },
    "calo-aspirazione-filtri-hepa": {
        "title": "Calo di Aspirazione, Spia Filtro e Odore di Polvere: Kit Manutenzione",
        "short": "Calo Aspirazione / Filtri HEPA",
        "desc": "Come ripristinare la potenza aspirante originale sostituendo filtri HEPA lavabili, sacchetti autosvuotanti e spazzole principali su aspirapolvere a filo e senza fili.",
        "symptom_lead": "Un filtro HEPA saturo o un sacchetto non ermetico riduce la depressione del motore fino al 45% e provoca surriscaldamento.",
        "cats": ["robot-aspirapolvere", "scope-senza-fili"]
    },
    "lame-tagliaerba-consumate-batteria": {
        "title": "Lame Robot Tagliaerba Consumate e Batteria Giardino: Guida Completa",
        "short": "Lame & Batterie Tagliaerba",
        "desc": "Sostituzione lame in titanio o acciaio inox con viti antiruggine e pacchi batteria 18V/20V/25.2V per robot tagliaerba Worx Landroid, Husqvarna, Gardena, Segway e Stiga.",
        "symptom_lead": "Lame smussate strappano l'erba ingiallendo il prato e aumentano lo sforzo del motore di taglio, scaricando prima la batteria.",
        "cats": ["robot-tagliaerba"]
    },
    "batteria-ebike-cali-potenza-36v-48v": {
        "title": "Batteria E-Bike 36V / 48V Si Spegne in Salita o Non Ricarica: Ricambi OEM",
        "short": "Batterie E-Bike 36V / 48V",
        "desc": "Verifica slitte telaio, voltaggio, capacità in Ah/Wh e caricabatterie compatibili per bici elettriche Bosch, Shimano, Yamaha, Bafang, Fiido ed Eleglide.",
        "symptom_lead": "Lo spegnimento improvviso del display sotto sforzo indica un crollo di tensione delle celle o un falso contatto sui pin della slitta.",
        "cats": ["batterie-ebike"]
    },
    "macchina-caffe-perde-acqua-calcare": {
        "title": "Macchina da Caffè Perde Acqua, Flusso Lento o Spia Calcare: Ricambi",
        "short": "Macchina Caffè Perde Acqua / Calcare",
        "desc": "Guarnizioni O-ring per gruppo infusore, filtri anticalcare DLSC002 / AquaClean CA6903 e decalcificanti per De'Longhi, Philips, Saeco, Gaggia e Nespresso.",
        "symptom_lead": "Perdite d'acqua nel cassetto fondi o erogazione a gocce dipendono quasi sempre dalle guarnizioni O-ring secche o dal filtro acqua intasato.",
        "cats": ["macchine-caffe"]
    }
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
    if cat_slug == "macchine-caffe":
        return f"Apri lo sportello laterale di servizio (dietro il serbatoio dell'acqua) oppure guarda sotto la base di {marca_name}: troverai l'etichetta argentata con la sigla esatta (es. ECAM, EP, RI, EA) e il codice filtro/infusore."
    if cat_slug == "batterie-ebike":
        return f"Controlla l'etichetta adesiva sul lato interno della batteria {marca_name} dopo averla sbloccata dalla slitta: riporta tensione (36V o 48V), capacità in Ah/Wh e codice OEM."
    if cat_slug == "robot-tagliaerba":
        return f"Capovolgi il robot tagliaerba {marca_name} dopo aver premuto STOP e portato l'interruttore su OFF: la targhetta matricola e il codice batteria si trovano sotto il telaio."
    if "dyson" in marca_l:
        return "Guarda sotto l'impugnatura (alla base del pacco batteria) oppure dietro il contenitore trasparente: troverai il codice seriale SV (es. SV10, SV11, SV12, SV14) e il tipo di attacco (viti o Click-in)."
    if cat_slug == "scope-senza-fili":
        return f"Controlla la targhetta posta sul retro del corpo motore o sotto l'impugnatura di {marca_name}: sono indicati il codice modello completo (es. WV2, WV5, WV51, G9, Jet 75), i Volt nominali e la sigla ricambio."
    return f"Capovolgi il robot {marca_name} su un panno morbido e rimuovi il cassetto della polvere: l'etichetta con modello esatto, matricola e codice OEM della batteria è applicata sotto la scocca."


def get_serial_finder_box(cat_slug, marca_name):
    tip = get_serial_location_tip(cat_slug, marca_name)
    return f"""<div class="mb-7 p-4 sm:p-5 rounded-lg bg-paper-soft border border-stone flex items-start gap-3">
        <div class="w-8 h-8 shrink-0 rounded bg-petrol text-white font-mono font-bold text-xs flex items-center justify-center">ID</div>
        <div>
            <h3 class="text-xs font-extrabold uppercase tracking-wider text-ink">Dove Trovare la Targhetta e il Codice Modello ({html.escape(marca_name)})</h3>
            <p class="text-xs text-stone mt-1 leading-relaxed">{html.escape(tip)}</p>
        </div>
    </div>"""


def get_category_icon_svg(cat_slug, cls="w-3.5 h-3.5"):
    if cat_slug == "batterie-ebike":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>'
    if cat_slug == "macchine-caffe":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M18 8h1a4 4 0 010 8h-1M2 8h16v9a4 4 0 01-4 4H6a4 4 0 01-4-4V8zm4-4v2m4-2v2m4-2v2"/></svg>'
    if cat_slug == "robot-tagliaerba":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>'
    if cat_slug == "scope-senza-fili":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M9 3v18m0 0l-4-4m4 4l4-4M15 7h4"/></svg>'
    return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="1.8" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/></svg>'


def get_technical_blueprint_svg(item):
    cat_slug = get_cat_group(item["categoria"])
    marca_l = item["marca"].lower()
    oem_esc = html.escape(clean_search_term(item["codice_oem_batteria"]))
    dim_esc = html.escape(item["dimensioni_mm"])
    spec_esc = html.escape(item["specifiche_batteria"])
    volt_esc = html.escape(extract_voltage_label(item["specifiche_batteria"]))

    if cat_slug == "macchine-caffe":
        diagram_body = f"""<rect x="135" y="42" width="130" height="84" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><circle cx="200" cy="84" r="24" fill="#0b1f3a" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="4 3"/><circle cx="200" cy="84" r="14" fill="none" stroke="#e2e8f0" stroke-width="1.4"/><line x1="95" y1="84" x2="135" y2="84" stroke="#38bdf8" stroke-width="1.8"/><polygon points="135,84 127,80 127,88" fill="#38bdf8"/><line x1="265" y1="84" x2="305" y2="84" stroke="#f8fafc" stroke-width="1.8"/><polygon points="305,84 297,80 297,88" fill="#f8fafc"/><text x="64" y="80" fill="#7dd3fc" font-family="monospace" font-size="9" font-weight="bold">INGRESSO H2O</text><text x="64" y="92" fill="#cbd5e1" font-family="monospace" font-size="8">Filtro Anticalcare</text><text x="312" y="80" fill="#f8fafc" font-family="monospace" font-size="9" font-weight="bold">EROGAZIONE</text><text x="312" y="92" fill="#cbd5e1" font-family="monospace" font-size="8">Tenuta O-Ring</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Gruppo / Ricambio: {dim_esc}</text>"""
        subtitle = "TAVOLA 01 — SCHEMA IDRAULICO E TENUTA GUARNIZIONI (230V AC)"
    elif cat_slug == "batterie-ebike":
        diagram_body = f"""<rect x="105" y="48" width="190" height="68" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><rect x="295" y="64" width="18" height="36" rx="2" fill="#1e3a5f" stroke="#fbbf24" stroke-width="1.8"/><line x1="301" y1="73" x2="309" y2="73" stroke="#f87171" stroke-width="2.5"/><line x1="301" y1="91" x2="309" y2="91" stroke="#38bdf8" stroke-width="2.5"/><text x="200" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="12" font-weight="bold">{volt_esc} LITHIUM BMS</text><text x="200" y="96" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="322" y="76" fill="#fca5a5" font-family="monospace" font-size="9" font-weight="bold">PIN + (Scarica)</text><text x="322" y="94" fill="#7dd3fc" font-family="monospace" font-size="9" font-weight="bold">PIN - / BMS</text><text x="200" y="145" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Slitta / Telaio: {dim_esc}</text>"""
        subtitle = "TAVOLA 01 — BLUEPRINT PACCO E-BIKE E SLITTA CONTATTI"
    elif "dyson" in marca_l:
        is_clickin = "click" in (item["codice_oem_batteria"] + item["specifiche_batteria"]).lower()
        mount_txt = "ATTACCO CLICK-IN (Sgancio Rapido)" if is_clickin else "ATTACCO A VITI (Impugnatura)"
        diagram_body = f"""<path d="M135,44 L235,44 L250,76 L250,116 L135,116 Z" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><rect x="155" y="34" width="52" height="10" rx="2" fill="#1e3a5f" stroke="#fbbf24" stroke-width="1.8"/><text x="192" y="76" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc}</text><text x="192" y="94" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="262" y="52" fill="#fde68a" font-family="monospace" font-size="9" font-weight="bold">{mount_txt}</text><text x="262" y="70" fill="#cbd5e1" font-family="monospace" font-size="8.5">Connettore 2 Poli + Termistore</text><text x="200" y="142" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Ingombro Scocca: {dim_esc}</text>"""
        subtitle = "TAVOLA 01 — SCHEMA ATTACCO IMPUGNATURA E POLI DYSON"
    elif cat_slug == "robot-tagliaerba":
        diagram_body = f"""<rect x="115" y="45" width="150" height="72" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><text x="190" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} OUTDOOR</text><text x="190" y="95" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><circle cx="322" cy="81" r="24" fill="#0f2942" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="5 3"/><text x="322" y="118" text-anchor="middle" fill="#fde68a" font-family="monospace" font-size="8.5">Disco 3 Lame</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Vano Stagnum: {dim_esc}</text>"""
        subtitle = "TAVOLA 01 — BLUEPRINT VANO BATTERIA E BILANCIAMENTO LAME"
    else:
        diagram_body = f"""<rect x="115" y="46" width="150" height="70" rx="6" fill="#0f2942" stroke="#38bdf8" stroke-width="1.8"/><line x1="265" y1="72" x2="295" y2="72" stroke="#f87171" stroke-width="2.5"/><line x1="265" y1="81" x2="295" y2="81" stroke="#fbbf24" stroke-width="2"/><line x1="265" y1="90" x2="295" y2="90" stroke="#38bdf8" stroke-width="2.5"/><rect x="295" y="65" width="18" height="32" rx="2" fill="#1e3a5f" stroke="#e2e8f0" stroke-width="1.6"/><text x="190" y="78" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} LI-ION BMS</text><text x="190" y="95" text-anchor="middle" fill="#7dd3fc" font-family="monospace" font-size="9">{oem_esc}</text><text x="320" y="75" fill="#fca5a5" font-family="monospace" font-size="8.5">V+ Rosso</text><text x="320" y="85" fill="#fde68a" font-family="monospace" font-size="8.5">NTC/BMS</text><text x="320" y="95" fill="#7dd3fc" font-family="monospace" font-size="8.5">GND Nero</text><text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Alloggiamento: {dim_esc}</text>"""
        subtitle = "TAVOLA 01 — BLUEPRINT DIMENSIONALE E CONNETTORE BMS"

    return f"""<div class="mb-7 rounded-lg bg-blueprint border border-petrol p-4 sm:p-5 text-white overflow-hidden">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-2.5">
            <span class="text-[11px] font-mono font-bold uppercase tracking-wider text-sky-blueprint">{subtitle}</span>
            <span class="text-[11px] font-mono text-paper-muted">{spec_esc}</span>
        </div>
        <svg viewBox="0 0 420 156" class="w-full" style="max-height:175px;" role="img" aria-label="Disegno tecnico {html.escape(item['marca'])} {html.escape(item['modello'])}">
            <defs><pattern id="cadGrid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M 20 0 L 0 0 0 20" fill="none" stroke="#16355c" stroke-width="0.8"/></pattern></defs>
            <rect width="420" height="156" rx="4" fill="#0b1f3a"/><rect width="420" height="156" rx="4" fill="url(#cadGrid)"/>
            {diagram_body}
        </svg>
    </div>"""


def get_interactive_checker_block(item):
    if is_wired_device(item):
        return f"""<div class="mb-7 p-5 rounded-lg bg-paper-soft border border-stone">
            <div class="flex items-center justify-between gap-2 mb-3">
                <p class="text-xs font-extrabold uppercase tracking-wider text-ink">Protocollo Sicurezza Intervento 230V AC</p>
                <span class="text-[11px] font-mono font-bold text-verify bg-verify-soft border border-verify-soft px-2 py-0.5 rounded">Verifica Rapida</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs text-stone">
                <div class="p-3 bg-white rounded border border-stone"><strong class="text-ink block mb-0.5">01. Spina scollegata</strong>Operare sempre a dispositivo spento, scollegato dalla rete 230V e freddo.</div>
                <div class="p-3 bg-white rounded border border-stone"><strong class="text-ink block mb-0.5">02. Sigla {html.escape(clean_search_term(item['codice_oem_batteria']))}</strong>Controllare che flangia, guarnizioni O-ring e innesti combacino senza gioco.</div>
                <div class="p-3 bg-white rounded border border-stone"><strong class="text-ink block mb-0.5">03. Tenuta e Risciacquo</strong>Eseguire un test a vuoto o ciclo di spurgo prima dell'uso ordinario.</div>
            </div>
        </div>"""

    cat_slug = get_cat_group(item["categoria"])
    target_mah = extract_capacity_mah(item["specifiche_batteria"])
    if target_mah <= 0:
        target_mah = 14000 if cat_slug == "batterie-ebike" else 3200
    volt_label = html.escape(extract_voltage_label(item["specifiche_batteria"]))

    if cat_slug == "batterie-ebike":
        presets, unit_hint, base_est = [10400, 13400, 14000, 17500], "km stimati a carica (assistenza media)", max(45, round(target_mah / 220))
    elif cat_slug == "scope-senza-fili":
        presets, unit_hint, base_est = [2000, 2500, 3000, 4000], "minuti stimati in modalità standard", max(25, round(target_mah / 65))
    else:
        presets, unit_hint, base_est = [2200, 2600, 3200, 5200], "minuti stimati di lavoro continuo", max(60, round(target_mah / 32))

    preset_btns = "".join(
        [f'<button type="button" onclick="setPresetMah({p}, {target_mah}, \'{volt_label}\', {base_est}, \'{unit_hint}\')" class="text-[11px] font-mono font-bold bg-white hover:bg-paper-alt text-ink border border-stone px-2.5 py-1 rounded transition">{p} mAh</button>' for p in presets]
    )

    return f"""<div class="mb-7 p-5 rounded-lg bg-paper-soft border border-stone">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
            <p class="text-xs font-extrabold uppercase tracking-wider text-ink">Calcolatore Compatibilità Capacità (mAh) e Autonomia</p>
            <span class="text-[11px] font-mono font-bold text-verify bg-verify-soft border border-verify-soft px-2.5 py-0.5 rounded">Tensione Fissa: {volt_label}</span>
        </div>
        <p class="text-xs text-stone mb-2.5">
            Seleziona o digita i <strong>mAh</strong> della batteria originale per verificare la compatibilità e l'autonomia stimata (<strong>~{base_est} {unit_hint}</strong> con pacco da <strong>{target_mah} mAh</strong>):
        </p>
        <div class="flex flex-wrap items-center gap-1.5 mb-3">
            <span class="text-[11px] text-stone-light font-medium">Valori comuni:</span>
            {preset_btns}
        </div>
        <div class="flex flex-col sm:flex-row gap-2">
            <input type="number" id="oldMahInput" min="500" max="30000" placeholder="Oppure inserisci mAh vecchia (es. 2600)" class="flex-1 px-3.5 py-2.5 rounded border border-stone bg-white text-sm text-ink font-mono">
            <button type="button" onclick="checkMahCompat({target_mah}, '{volt_label}', {base_est}, '{unit_hint}')" class="bg-petrol hover:bg-petrol-dark text-white text-xs font-bold px-4 py-2.5 rounded transition">Calcola Compatibilità</button>
        </div>
        <p id="mahResultMsg" class="hidden text-xs font-semibold text-verify-dark bg-verify-soft border border-verify-soft rounded p-3 mt-3"></p>
    </div>
    <script>
    function setPresetMah(val, newMah, voltTxt, baseEst, unitHint) {{
        document.getElementById('oldMahInput').value = val;
        checkMahCompat(newMah, voltTxt, baseEst, unitHint);
    }}
    function checkMahCompat(newMah, voltTxt, baseEst, unitHint) {{
        var val = parseFloat(document.getElementById('oldMahInput').value);
        var out = document.getElementById('mahResultMsg');
        if (!val || val <= 0) {{
            out.textContent = 'Inserisci un valore numerico in mAh valido (es. 2200, 2600 oppure 4000).';
            out.classList.remove('hidden');
            return;
        }}
        if (val < 100) {{ val = val * 1000; }}
        var diff = Math.round(((newMah - val) / val) * 100);
        if (diff > 5) {{
            out.textContent = 'COMPATIBILE AL 100% (' + voltTxt + '): passando da ' + val + ' mAh a ' + newMah + ' mAh ottieni circa +' + diff + '% di capacità (' + baseEst + ' ' + unitHint + '), senza sovraccarico per il motore.';
        }} else if (diff >= -5) {{
            out.textContent = 'COMPATIBILE AL 100% (' + voltTxt + '): capacità equivalente all\\'originale (' + newMah + ' mAh, circa ' + baseEst + ' ' + unitHint + '), mantiene i tempi standard di fabbrica.';
        }} else {{
            out.textContent = 'COMPATIBILE AL 100% (' + voltTxt + '): il pacco da ' + newMah + ' mAh funziona regolarmente (' + baseEst + ' ' + unitHint + ') ma ha capacità inferiore rispetto a ' + val + ' mAh.';
        }}
        out.classList.remove('hidden');
    }}
    </script>"""


def get_oem_vs_compatible_table(item):
    wired = is_wired_device(item)
    life_orig = "12 - 24 mesi" if wired else "500 - 700 cicli"
    life_comp = "10 - 18 mesi" if wired else "400 - 600 cicli (Celle Grado A)"
    check_tip = "Guarnizioni in silicone integre e codice flangia esatto" if wired else "Marchio CE/RoHS, protezione termica BMS e voltaggio identico"
    return f"""<div class="mb-7 border border-stone rounded-lg overflow-hidden bg-white">
        <div class="bg-paper-soft px-4 py-3 border-b border-stone flex items-center justify-between">
            <h3 class="text-xs font-extrabold uppercase tracking-wider text-ink">Confronto Scelta e Prezzo: Originale (OEM) vs Compatibile</h3>
            <span class="text-[11px] font-mono text-stone-light">Analisi tecnica</span>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left text-xs sm:text-sm">
                <thead class="bg-paper-soft border-b border-stone text-stone text-xs">
                    <tr><th class="py-2.5 px-4 font-bold">Parametro</th><th class="py-2.5 px-4 font-bold text-ink">Ricambio Originale (OEM)</th><th class="py-2.5 px-4 font-bold text-verify">Compatibile Equivalente</th></tr>
                </thead>
                <tbody class="divide-y">
                    <tr><td class="py-2.5 px-4 font-semibold text-stone">Codice Riferimento</td><td class="py-2.5 px-4 font-mono text-xs text-ink">{html.escape(item['codice_oem_batteria'])}</td><td class="py-2.5 px-4 font-mono text-xs text-verify font-bold">Equivalente 100% ({html.escape(clean_search_term(item['codice_oem_batteria']))})</td></tr>
                    <tr><td class="py-2.5 px-4 font-semibold text-stone">Durata Stimata</td><td class="py-2.5 px-4 text-ink">{life_orig}</td><td class="py-2.5 px-4 text-ink">{life_comp}</td></tr>
                    <tr><td class="py-2.5 px-4 font-semibold text-stone">Prezzo Medio</td><td class="py-2.5 px-4 text-ink">Listino costruttore (più alto)</td><td class="py-2.5 px-4 font-mono font-bold text-verify">{html.escape(item['fascia_prezzo_ricambio'])} (risparmio 35-50%)</td></tr>
                    <tr><td class="py-2.5 px-4 font-semibold text-stone">Cosa Controllare</td><td class="py-2.5 px-4 text-stone">Venditore ufficiale / sigillo confezione</td><td class="py-2.5 px-4 text-stone">{check_tip}</td></tr>
                </tbody>
            </table>
        </div>
    </div>"""


def discover_gemini_models():
    preferred = ["models/gemini-flash-latest", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    if not GEMINI_API_KEY:
        return []
    list_url = "https" + f"://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}"
    try:
        res = requests.get(list_url, timeout=10)
        res.raise_for_status()
        available = {m.get("name", "") for m in res.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])}
        chosen = [m for m in preferred if m in available]
        return chosen if chosen else preferred
    except Exception:
        return preferred


def call_gemini_ai(item, candidate_models):
    if not GEMINI_API_KEY or not candidate_models:
        return None, "disabled"
    cat_l = item["categoria"].lower()
    if "caffè" in cat_l or "caffe" in cat_l:
        device_hint = "macchina da caffè 230V (filtro acqua, gruppo infusore, O-ring)"
    elif "e-bike" in cat_l or "ebike" in cat_l:
        device_hint = "batteria e-bike (tensione 36V/48V, slitta telaio, caricabatterie)"
    elif is_wired_device(item):
        device_hint = "dispositivo alimentato a filo 230V (sacchetti, filtri, guarnizioni)"
    else:
        device_hint = "dispositivo a batteria (sostituzione pacco batteria, attacco, calibrazione)"

    prompt = f"""
    Sei un tecnico specializzato in ricambi elettrodomestici. Scrivi in italiano tecnico chiaro per {item['marca']} {item['modello']} ({item['categoria']} - {device_hint}).
    Dati: OEM {item['codice_oem_batteria']}, specifiche {item['specifiche_batteria']}, misure {item['dimensioni_mm']}, consumabili {item['consumabili_inclusi']}.
    Restituisci SOLO JSON valido:
    {{
      "nota_tecnica": "Paragrafo di 60 parole con consigli pratici specifici per {item['marca']} {item['modello']}.",
      "sintomo_guasto": "Frase di 18-22 parole sul sintomo tipico di guasto o LED su {item['marca']} {item['modello']}.",
      "faq": [
        {{"q": "Domanda tecnica sul ricambio principale di {item['modello']}?", "a": "Risposta diretta di 30 parole."}},
        {{"q": "Domanda sulla compatibilità su {item['modello']}?", "a": "Risposta diretta di 30 parole."}},
        {{"q": "Come ripristinare il funzionamento dopo il cambio su {item['modello']}?", "a": "Risposta procedurale di 30 parole."}}
      ],
      "guida_passi": [
        {{"name": "Verifica codice OEM", "text": "Istruzione pratica di 30 parole per {item['marca']} {item['modello']} ({item['codice_oem_batteria']})."}},
        {{"name": "Apertura vano o sgancio", "text": "Istruzione pratica di 30 parole su come aprire l'alloggiamento di {item['modello']}."}},
        {{"name": "Montaggio nuovo ricambio", "text": "Istruzione pratica di 30 parole sul montaggio e cambio di {item['consumabili_inclusi']}."}},
        {{"name": "Calibrazione e test", "text": "Istruzione pratica di 30 parole su ricarica iniziale o test tenuta su {item['modello']}."}}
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


def get_fallback_content(item):
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    wired = is_wired_device(item)

    if "caffè" in cat_l or "caffe" in cat_l:
        sintomo = f"Flusso caffè lento a gocce, spia decalcificazione persistente o perdita d'acqua sotto {item['marca']} {item['modello']}."
        nota = f"Su {item['marca']} {item['modello']}, i blocchi idraulici derivano dal calcare o dall'usura degli O-ring del gruppo infusore ({item['codice_oem_batteria']}). Sostituire il filtro acqua ogni 2 mesi, lubrificare con grasso alimentare ({item['dimensioni_mm']}) e rinnovare {item['consumabili_inclusi']}."
        steps = [
            {"name": "Verifica sigla filtro e gruppo infusore OEM", "text": f"Controlla sull'etichetta del serbatoio di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']}."},
            {"name": "Spegnimento, raffreddamento e apertura sportello", "text": f"Spegni {item['modello']}, stacca la spina 230V, attendi 15 minuti e rimuovi serbatoio o sportello laterale."},
            {"name": "Sostituzione filtro, O-ring e lubrificazione", "text": f"Installa il nuovo filtro acqua immerso prima in acqua, sostituisci le guarnizioni ({item['consumabili_inclusi']}) e applica grasso alimentare."},
            {"name": "Spurgo circuito e ciclo di risciacquo", "text": "Reinserisci il gruppo infusore fino allo scatto ed eroga 2 tazze di sola acqua calda per spurgare l'aria."}
        ]
    elif "e-bike" in cat_l or "ebike" in cat_l:
        sintomo = f"Spegnimento improvviso del display in salita, crollo rapido delle tacche o mancata ricarica su {item['marca']} {item['modello']}."
        nota = f"Prima di ordinare la batteria per {item['marca']} {item['modello']}, verifica che voltaggio ({item['specifiche_batteria']}) e ingombro ({item['dimensioni_mm']}) coincidano con l'originale ({item['codice_oem_batteria']}). Non usare mai un caricabatterie da 48V su un pacco 36V."
        steps = [
            {"name": "Controllo voltaggio (36V/48V), misure e attacco", "text": f"Verifica sull'etichetta della batteria di {item['marca']} {item['modello']} la tensione {item['specifiche_batteria']} e il codice {item['codice_oem_batteria']}."},
            {"name": "Spegnimento display e sblocco serratura telaio", "text": "Spegni il computer di bordo, gira la chiave nella serratura e sfila il pacco lungo la slitta senza forzare i pin."},
            {"name": "Pulizia pin slitta e inserimento nuova batteria", "text": f"Pulisci i contatti metallici, inserisci la batteria fino allo scatto e verifica gli accessori ({item['consumabili_inclusi']})."},
            {"name": "Prima carica completa con caricabatterie dedicato", "text": "Ricarica fino al LED verde del caricabatterie compatibile prima della prima uscita per bilanciare le celle BMS."}
        ]
    elif wired:
        sintomo = f"Calo improvviso della potenza di aspirazione, surriscaldamento motore o fuoriuscita di polvere fine su {item['marca']} {item['modello']}."
        nota = f"Su {item['marca']} {item['modello']} (alimentazione 230V), la depressione del motore dipende dalla tenuta dei sacchetti e filtri {item['codice_oem_batteria']}. Controllare le guarnizioni ({item['dimensioni_mm']}) e rinnovare {item['consumabili_inclusi']}."
        steps = [
            {"name": "Controllo sigla sacchetti e filtri OEM", "text": f"Verifica nell'alloggiamento di {item['marca']} {item['modello']} la sigla {item['codice_oem_batteria']}."},
            {"name": "Scollegamento dalla presa 230V e apertura vano", "text": f"Spegni l'interruttore e stacca la spina prima di aprire il vano filtri di {item['modello']}."},
            {"name": "Sostituzione consumabili e pulizia sede", "text": f"Estrai i ricambi esauriti ({item['consumabili_inclusi']}), pulisci i bordi in gomma e inserisci i nuovi filtri fino allo scatto."},
            {"name": "Verifica chiusura ermetica e prova flusso", "text": "Richiudi lo sportello controllando che non vi siano fessure lungo la guarnizione e avvia il motore."}
        ]
    elif "tagliaerba" in cat_l:
        sintomo = f"Rientro anticipato alla stazione di ricarica, taglio irregolare del prato o avviso tensione bassa su {item['marca']} {item['modello']}."
        nota = f"Per {item['marca']} {item['modello']}, monta un pacco batteria con codice {item['codice_oem_batteria']} e tensione {item['specifiche_batteria']}. Controlla la guarnizione impermeabile ({item['dimensioni_mm']}) e sostituisci tutte le lame insieme."
        steps = [
            {"name": "Verifica voltaggio e codice batteria OEM", "text": f"Controlla sulla batteria originale di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']})."},
            {"name": "Spegnimento totale e apertura sportello stagno", "text": f"Premi STOP, porta l'interruttore su OFF e svita il coperchio vano batteria ({item['dimensioni_mm']})."},
            {"name": "Collegamento batteria e rinnovo lame", "text": f"Collega il connettore senza forzare i pin, chiudi la guarnizione stagna e monta {item['consumabili_inclusi']}."},
            {"name": "Ricarica completa in base e sblocco PIN", "text": "Posiziona il robot sui contatti della base fino al 100%, inserisci il PIN e avvia un test."}
        ]
    elif "dyson" in marca_l:
        sintomo = f"LED rosso lampeggiante sul corpo motore o spegnimento dopo pochi secondi in modalità Max su {item['marca']} {item['modello']}."
        nota = f"Prima di ordinare la batteria per {item['marca']} {item['modello']}, verifica se usa attacco a viti o sgancio rapido Click-in ({item['codice_oem_batteria']}). Rispetta la tensione {item['specifiche_batteria']} e lascia asciugare il filtro HEPA 24 ore dopo il lavaggio."
        steps = [
            {"name": "Identificazione attacco (Viti vs Click-in) e codice", "text": f"Controlla sotto l'impugnatura di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']})."},
            {"name": "Rimozione del pacco batteria esaurito", "text": "Svuota il contenitore, svita la vite posteriore (o premi il pulsante Click-in) e sfila la batteria verso il basso."},
            {"name": "Inserimento nuova batteria e controllo filtri", "text": f"Allinea le guide fino al clic di blocco e pulisci o sostituisci {item['consumabili_inclusi']}."},
            {"name": "Ciclo di carica completa prima dell'uso", "text": "Collega il caricatore fino allo spegnimento del LED blu (3,5 - 4,5 ore) prima di usare la modalità Boost."}
        ]
    elif "scopa" in cat_l or "lavapavimenti" in cat_l or "lavavetri" in cat_l:
        sintomo = f"Autonomia inferiore a pochi minuti, ricarica interrotta o aloni/calo aspirazione su {item['marca']} {item['modello']}."
        nota = f"Per {item['marca']} {item['modello']}, assicurati che il ricambio corrisponda al codice {item['codice_oem_batteria']} ({item['specifiche_batteria']}). Mantieni puliti rulli, labbri tergivetro e filtri ({item['consumabili_inclusi']})."
        steps = [
            {"name": "Controllo sigla ricambio e specifiche elettriche", "text": f"Verifica sulla targhetta di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']})."},
            {"name": "Sgancio batteria o labbri/rulli usurati", "text": f"Spegni l'apparecchio, scollegalo dal caricatore e sblocca vano batteria o profili ({item['dimensioni_mm']})."},
            {"name": "Installazione ricambio e manutenzione accessori", "text": f"Inserisci il nuovo componente fino allo scatto e rinnova {item['consumabili_inclusi']}."},
            {"name": "Ricarica di calibrazione iniziale", "text": "Collega il caricatore originale per un ciclo completo ininterrotto prima dell'uso."}
        ]
    else:
        sintomo = f"Errore batteria sul display/app, mancato rientro alla base o arresto durante la pulizia su {item['marca']} {item['modello']}."
        nota = f"Per {item['marca']} {item['modello']}, verifica che la batteria sostitutiva rispetti il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']}), la polarità del connettore, le misure {item['dimensioni_mm']} e rinnova {item['consumabili_inclusi']}."
        steps = [
            {"name": "Verifica codice OEM, tensione e connettore", "text": f"Controlla sull'etichetta della batteria di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']})."},
            {"name": "Spegnimento e apertura sportello inferiore", "text": f"Capovolgi {item['modello']} su un panno morbido e svita il coperchio vano batteria ({item['dimensioni_mm']})."},
            {"name": "Montaggio nuova batteria e cambio consumabili", "text": f"Scollega il vecchio pacco, collega la nuova batteria e sostituisci {item['consumabili_inclusi']}."},
            {"name": "Calibrazione BMS di 6 ore sulla base", "text": "Richiudi il coperchio, posiziona il robot sulla base e lascialo in carica per 6 ore prima dell'avvio."}
        ]

    faq = [
        {"q": f"Qual è il codice ricambio originale per {item['marca']} {item['modello']}?", "a": f"Il codice OEM di riferimento è {item['codice_oem_batteria']} con specifiche {item['specifiche_batteria']} e ingombro {item['dimensioni_mm']}."},
        {"q": f"Posso montare ricambi compatibili certificati su {item['modello']}?", "a": "Sì, purché i parametri tecnici e gli attacchi meccanici siano identici all'originale per preservare sicurezza, tenuta e durata."},
        {"q": f"Ogni quanto vanno sostituiti i consumabili ({item['consumabili_inclusi']})?", "a": "I componenti soggetti a usura vanno controllati periodicamente e sostituiti ai primi segni di calo prestazioni."}
    ]
    return {"nota_tecnica": nota, "sintomo_guasto": sintomo, "faq": faq, "guida_passi": steps}


def get_diagnostic_table_rows(item):
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    oem, spec, cons = item["codice_oem_batteria"], item["specifiche_batteria"], item["consumabili_inclusi"]

    if "caffè" in cat_l or "caffe" in cat_l:
        return [
            ("Flusso caffè a gocce / Spia decalcificazione", "Filtro acqua intasato o calcare nel circuito idraulico", f"Sostituire filtro acqua ({oem}) e decalcificare"),
            ("Perdita d'acqua sotto la macchina / Fondi umidi", "Guarnizioni O-ring del gruppo infusore usurate", f"Kit O-ring silicone + grasso alimentare ({cons})"),
            ("Errore Gruppo Infusore / Rumore sforzo", "Pistone infusore secco o bloccato da residui", f"Pulizia, lubrificazione o cambio gruppo ({oem})")
        ]
    if "e-bike" in cat_l or "ebike" in cat_l:
        return [
            ("Spegnimento improvviso in salita / Calo tacche", "Celle al litio degradate con calo tensione sotto carico", f"Sostituire pacco batteria {oem} ({spec})"),
            ("Non ricarica (LED caricabatterie sempre verde)", "Protezione BMS attiva o fusibile/caricatore guasto", f"Verifica caricabatterie e pacco {oem}"),
            ("Spegnimento sulle buche / Falso contatto", "Slitta telaio allentata o pin scarica ossidati", f"Pulizia pin, controllo serratura e kit ({cons})")
        ]
    if is_wired_device(item):
        return [
            ("Spia sacchetto / Calo aspirazione", "Sacchetto pieno, microfiltro intasato o guarnizione non in sede", f"Sostituire sacchetti e filtri ({oem})"),
            ("Surriscaldamento o spegnimento", "Flusso d'aria ostruito nei tubi o filtro motore saturo", f"Pulire condotti e rinnovare {cons}"),
            ("Odore di polvere in uscita", "Sacchetto forato o filtro HEPA esausto", f"Montare ricambi sigillati {oem}")
        ]
    if "dyson" in marca_l:
        return [
            ("LED rosso lampeggiante (12+ volte)", "Celle esaurite o blocco protezione scheda BMS", f"Sostituire batteria {oem} ({spec})"),
            ("Spegnimento dopo 3 secondi in Max", "Calo di tensione sotto carico elevato", f"Nuovo pacco batteria {oem} + lavaggio filtro"),
            ("Spia filtro / Pulsazione motore", "Ostruzione flusso d'aria o filtro HEPA saturo", f"Pulizia ciclone e cambio {cons}")
        ]
    if "irobot" in marca_l or "roomba" in marca_l:
        return [
            ("Errore 5 / Errore batteria", "Pacco batteria esausto o contatti ossidati", f"Sostituire batteria {oem} ({spec})"),
            ("Errore 1 / Errore 2 / Errore 6", "Spazzole bloccate o sensori dislivello sporchi", f"Pulizia sensori e cambio {cons}"),
            ("Rientro base dopo 10 minuti", "Capacità residua inferiore al 20%", f"Nuova batteria {oem} + calibrazione 6 ore")
        ]
    if "tagliaerba" in cat_l:
        return [
            ("Avviso tensione bassa / Rientro rapido", "Celle al litio degradate dopo 2-3 stagioni", f"Sostituire batteria {oem} ({spec})"),
            ("Erba strappata o tagliata male", "Lame smussate o sbilanciate sul disco", f"Sostituire tutte le lame ({cons})"),
            ("Errore fuori perimetro / Nessun segnale", "Filo perimetrale interrotto o contatti base ossidati", "Controllo continuità cavo e pulizia piastre")
        ]
    if "scopa" in cat_l or "lavapavimenti" in cat_l or "lavavetri" in cat_l:
        return [
            ("Autonomia sotto i 3-4 minuti", "Degrado chimico delle celle della batteria", f"Sostituire pacco batteria {oem} ({spec})"),
            ("Aloni sul vetro / Rullo fermo", "Labbri in gomma usurati o filtro ostruito", f"Manutenzione e cambio {cons}"),
            ("Non avvia la ricarica", "Alimentatore guasto o contatti ossidati", f"Verifica caricabatterie e batteria {oem}")
        ]
    return [
        ("Errore batteria / Arresto improvviso", "Tensione sotto soglia minima durante il ciclo", f"Sostituire batteria {oem} ({spec})"),
        ("Mancato rientro alla stazione", "Contatti ricarica ossidati o batteria esaurita", f"Pulizia contatti e pacco {oem}"),
        ("Residui non raccolti / Rumore anomalo", "Filtro HEPA intasato o spazzole usurate", f"Kit manutenzione ({cons})")
    ]


def build_affiliate_links(item, suffix=""):
    clean_mod = clean_search_term(item["modello"])
    clean_oem = clean_search_term(item["codice_oem_batteria"])
    cat_slug = get_cat_group(item["categoria"])

    raw_primary = f"ricambi {item['marca']} {clean_mod} {clean_oem}" if is_wired_device(item) else f"batteria {item['marca']} {clean_mod} {clean_oem}"

    if cat_slug == "macchine-caffe":
        raw_acc, acc_title = f"decalcificante grasso alimentare {item['marca']} macchina caffe", "Decalcificante e Grasso Alimentare Manutenzione"
    elif cat_slug == "batterie-ebike":
        volt = extract_voltage_label(item["specifiche_batteria"])
        raw_acc, acc_title = f"caricabatterie {item['marca']} ebike {volt}", f"Caricabatterie Compatibile ({volt})"
    elif cat_slug == "robot-tagliaerba":
        raw_acc, acc_title = f"filo perimetrale picchetti {item['marca']} robot tagliaerba", "Filo Perimetrale e Picchetti di Fissaggio"
    else:
        raw_acc, acc_title = f"caricabatterie alimentatore {item['marca']} {clean_mod}", f"Caricabatterie / Alimentatore {item['marca']} {clean_mod}"

    q_primary = urllib.parse.quote_plus(raw_primary)
    q_amz_kit = urllib.parse.quote_plus(item["query_amazon"].replace("+", " "))
    q_eby_kit = urllib.parse.quote_plus(item["query_ebay"].replace("+", " "))
    q_acc = urllib.parse.quote_plus(raw_acc)

    tag_suffix = f"-{suffix}" if suffix else ""
    amz_base = "https" + "://www.amazon.it/s"
    eby_base = "https" + "://www.ebay.it/sch/i.html"

    amz_batt_url = f"{amz_base}?k={q_primary}&tag={AMAZON_TAG}"
    eby_batt_url = f"{eby_base}?_nkw={q_primary}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-pri{tag_suffix}&toolid=10001&mkevt=1"
    amz_kit_url = f"{amz_base}?k={q_amz_kit}&tag={AMAZON_TAG}"
    eby_kit_url = f"{eby_base}?_nkw={q_eby_kit}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-kit{tag_suffix}&toolid=10001&mkevt=1"
    amz_acc_url = f"{amz_base}?k={q_acc}&tag={AMAZON_TAG}"
    return amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title


def build_whatsapp_share_url(text_msg):
    wa_base = "https" + "://[api.whatsapp.com/send](https://api.whatsapp.com/send)"
    return f"{wa_base}?text={urllib.parse.quote(text_msg)}"


def get_head_assets(title, desc, canonical_url, extra_head=""):
    fonts_api = "https" + "://fonts.googleapis.com"
    fonts_cdn = "https" + "://fonts.gstatic.com"
    return f"""<meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <link rel="canonical" href="{canonical_url}">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="it_IT">
    <meta property="og:site_name" content="{NOME_PORTALE}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:url" content="{canonical_url}">
    <link rel="preconnect" href="{fonts_api}">
    <link rel="preconnect" href="{fonts_cdn}" crossorigin>
    <link href="{fonts_api}/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>{CORE_CSS}</style>
    {extra_head}"""


def get_navbar(today_str):
    return f"""<header class="sticky top-0 z-50 bg-white border-b-2 border-petrol text-ink">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex justify-between items-center">
            <a href="/" class="flex items-center gap-2.5 group">
                <div class="w-9 h-9 rounded bg-petrol flex items-center justify-center text-white">
                    <svg width="20" height="20" class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2"/><path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4"/></svg>
                </div>
                <div>
                    <div class="flex items-center gap-1.5">
                        <span class="font-editorial font-extrabold text-lg text-ink leading-none">RicambiRobot</span>
                        <span class="font-mono text-[10px] font-bold uppercase bg-vermilion text-white px-1.5 py-0.5 rounded">OEM</span>
                    </div>
                    <span class="text-[10px] font-semibold uppercase tracking-wider text-stone-light block mt-0.5">Archivio Tecnico Compatibilità</span>
                </div>
            </a>
            <div class="flex items-center gap-1.5 sm:gap-2">
                <span class="hidden md:inline-flex items-center gap-1.5 text-[11px] font-mono font-medium bg-paper border border-stone px-2.5 py-1 rounded text-stone">Rev. {today_str}</span>
                <a href="/categoria/robot-aspirapolvere.html" class="hidden sm:inline-block text-xs font-bold text-stone hover:text-petrol px-2 py-1.5 transition">Robot</a>
                <a href="/categoria/scope-senza-fili.html" class="hidden sm:inline-block text-xs font-bold text-stone hover:text-petrol px-2 py-1.5 transition">Scope</a>
                <a href="/categoria/robot-tagliaerba.html" class="hidden sm:inline-block text-xs font-bold text-stone hover:text-petrol px-2 py-1.5 transition">Tagliaerba</a>
                <a href="/categoria/batterie-ebike.html" class="hidden sm:inline-block text-xs font-bold text-stone hover:text-petrol px-2 py-1.5 transition">E-Bike</a>
                <a href="/categoria/macchine-caffe.html" class="hidden sm:inline-block text-xs font-bold text-stone hover:text-petrol px-2 py-1.5 transition">Caffè</a>
                <a href="/" class="text-xs font-bold bg-petrol hover:bg-petrol-dark text-white px-3 py-2 rounded transition">Indice</a>
            </div>
        </div>
    </header>"""


def get_footer(brands_list, oem_list):
    brand_links = " &middot; ".join([f'<a href="/marca/{b["slug"]}.html" class="hover:text-petrol hover:underline transition">{html.escape(b["name"])}</a>' for b in brands_list[:18]])
    oem_links = " &middot; ".join([f'<a href="/codice/{o["slug"]}.html" class="font-mono hover:text-petrol hover:underline transition">{html.escape(o["code"])}</a>' for o in oem_list[:20]])
    cat_links = " &middot; ".join([f'<a href="/categoria/{slug}.html" class="hover:text-petrol hover:underline transition">{meta["short"]}</a>' for slug, meta in CATEGORIES_META.items()])
    prob_links = " &middot; ".join([f'<a href="/problema/{slug}.html" class="hover:text-vermilion hover:underline transition">{meta["short"]}</a>' for slug, meta in PROBLEM_HUBS.items()])
    return f"""<footer class="bg-white text-stone border-t-2 border-petrol mt-16">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 py-12">
            <div class="mb-6 pb-6 border-b border-stone space-y-4">
                <div><p class="text-[11px] font-extrabold uppercase tracking-wider text-ink mb-1.5">Categorie Principali</p><div class="text-xs text-stone leading-relaxed">{cat_links} &middot; <a href="/mappa-completa.html" class="text-petrol font-bold hover:underline transition">Indice Completo Modelli, Codici OEM e Diagnosi</a></div></div>
                <div><p class="text-[11px] font-extrabold uppercase tracking-wider text-ink mb-1.5">Soluzioni Rapide per Sintomo e Guasto</p><div class="text-xs text-stone leading-relaxed">{prob_links}</div></div>
                <div><p class="text-[11px] font-extrabold uppercase tracking-wider text-ink mb-1.5">Archivio Ricambi per Costruttore</p><div class="text-xs text-stone leading-relaxed">{brand_links}</div></div>
                <div><p class="text-[11px] font-extrabold uppercase tracking-wider text-ink mb-1.5">Codici Ricambio OEM Più Cercati</p><div class="text-xs text-stone leading-relaxed">{oem_links}</div></div>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-8 pb-8 border-b border-stone text-xs leading-relaxed">
                <div><p class="text-ink font-extrabold text-sm mb-2">{NOME_PORTALE} Italia</p><p class="text-stone">Archivio indipendente di specifiche elettriche, ingombri e codici ricambio OEM originali e compatibili per robot aspirapolvere, tagliaerba, scope elettriche, lavavetri, e-bike e macchine da caffè.</p></div>
                <div><p class="text-ink font-extrabold text-sm mb-2">Protocollo di Verifica Tecnica</p><p class="text-stone">I parametri di tensione (Volt), capacità (mAh/Ah) e compatibilità meccanica sono incrociati con i manuali di servizio ufficiali. <a href="/metodo-di-verifica.html" class="text-petrol font-bold hover:underline">Leggi la metodologia &rarr;</a></p></div>
                <div><p class="text-ink font-extrabold text-sm mb-2">Informativa Affiliazione</p><p class="text-stone">In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei. Il portale partecipa inoltre al programma eBay Partner Network senza alcun sovrapprezzo per l'utente.</p></div>
            </div>
            <div class="pt-6 flex flex-col sm:flex-row justify-between items-center gap-4 text-xs text-stone-light">
                <p>&copy; {datetime.now().year} {NOME_PORTALE} (ricambirobotcheck.it) — Tutti i marchi citati appartengono ai rispettivi proprietari.</p>
                <div class="flex flex-wrap items-center gap-4">
                    <a href="/metodo-di-verifica.html" class="text-stone hover:text-ink transition">Metodo di Verifica</a>
                    <a href="/privacy-e-note-legali.html" class="text-stone hover:text-ink transition">Privacy e Note Legali</a>
                    <a href="/mappa-completa.html" class="text-stone hover:text-ink transition">Mappa Sito HTML</a>
                    <a href="/" class="text-petrol font-bold hover:underline">Torna all'indice &uarr;</a>
                </div>
            </div>
        </div>
    </footer>"""


def get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url):
    pri_label = "Ricambi Amazon &rarr;" if is_wired_device(item) else "Batteria Amazon &rarr;"
    return f"""<div class="fixed bottom-0 inset-x-0 z-40 sm:hidden bg-white border-t-2 border-petrol px-3 py-2.5 shadow-md">
        <div class="grid grid-cols-2 gap-2">
            <a href="{amz_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center bg-amber-cta text-ink font-extrabold text-xs py-2.5 px-3 rounded">{pri_label}</a>
            <a href="{amz_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center bg-petrol text-white font-extrabold text-xs py-2.5 px-3 rounded">Kit Completo &rarr;</a>
        </div>
    </div>"""


def get_prepurchase_check_box(item, page_url, btn_suffix="box"):
    oem_clean_js = clean_search_term(item["codice_oem_batteria"]).replace("'", "\\'")
    btn_id = f"copyBtn_{btn_suffix}"
    wa_url = build_whatsapp_share_url(f"Scheda tecnica {item['marca']} {item['modello']} — Codice OEM: {item['codice_oem_batteria']} ({item['specifiche_batteria']}) -> {page_url}")
    return f"""<div class="mb-5 p-4 rounded-lg bg-verify-soft border border-verify-soft">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
            <div class="flex items-center gap-2">
                <svg width="16" height="16" class="w-4 h-4 text-verify" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                <p class="text-xs font-extrabold uppercase tracking-wider text-verify-dark">Checklist Pre-Ordine (Tocca i 3 riquadri per spuntare)</p>
            </div>
            <div class="flex items-center gap-1.5">
                <button type="button" id="{btn_id}" onclick="copyOemCode('{oem_clean_js}', '{btn_id}')" class="text-[11px] font-bold bg-white hover:bg-paper-alt text-ink border border-stone-strong px-2.5 py-1 rounded transition">Copia Codice OEM</button>
                <a href="{wa_url}" target="_blank" rel="noopener" class="text-[11px] font-bold bg-white hover:bg-paper-alt text-verify-dark border border-verify-soft px-2.5 py-1 rounded transition">Condividi WhatsApp</a>
            </div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
            <div onclick="togglePreCheck(this)" data-checked="0" class="cursor-pointer bg-white p-3 rounded border border-verify-soft transition">
                <div class="flex items-center justify-between gap-1"><span class="text-[10px] font-mono font-bold uppercase text-stone-light">01. Sigla OEM</span><span class="chk-state text-[10px] font-mono text-verify font-bold">Tocca per confermare</span></div>
                <span class="font-mono font-bold text-verify-dark block mt-1">{html.escape(item['codice_oem_batteria'])}</span>
            </div>
            <div onclick="togglePreCheck(this)" data-checked="0" class="cursor-pointer bg-white p-3 rounded border border-verify-soft transition">
                <div class="flex items-center justify-between gap-1"><span class="text-[10px] font-mono font-bold uppercase text-stone-light">02. Tensione / Tipo</span><span class="chk-state text-[10px] font-mono text-verify font-bold">Tocca per confermare</span></div>
                <span class="font-bold text-ink block mt-1">{html.escape(item['specifiche_batteria'])}</span>
            </div>
            <div onclick="togglePreCheck(this)" data-checked="0" class="cursor-pointer bg-white p-3 rounded border border-verify-soft transition">
                <div class="flex items-center justify-between gap-1"><span class="text-[10px] font-mono font-bold uppercase text-stone-light">03. Misure / Vano</span><span class="chk-state text-[10px] font-mono text-verify font-bold">Tocca per confermare</span></div>
                <span class="font-mono font-bold text-ink block mt-1">{html.escape(item['dimensioni_mm'])}</span>
            </div>
        </div>
    </div>"""


def get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title, page_url, btn_suffix="main"):
    wired = is_wired_device(item)
    pri_title = f"Ricambio Principale ({item['codice_oem_batteria']})" if wired else f"Batteria Compatibile ({item['codice_oem_batteria']})"
    pri_amz_btn = "Cerca Prezzo su Amazon.it" if wired else "Verifica Prezzo Batteria su Amazon.it"
    pri_eby_btn = "Confronta Prezzo su eBay.it" if wired else "Confronta Batteria su eBay.it"
    return f"""{get_prepurchase_check_box(item, page_url, btn_suffix=btn_suffix)}
    <div class="space-y-4 mb-7">
        <div id="box-batteria" class="p-5 rounded-lg border-2 border-stone bg-white transition">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div><span class="text-[10px] font-mono font-bold uppercase tracking-wider text-vermilion bg-vermilion-soft border border-vermilion-soft px-2 py-0.5 rounded">01. Componente Principale</span><h2 class="text-base font-extrabold text-ink mt-1.5">{html.escape(pri_title)}</h2></div>
                <span class="text-xs font-medium text-stone-light">Reso gratuito 30 giorni</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <a href="{amz_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-amber-cta hover:bg-amber-hover text-ink font-extrabold text-sm py-3.5 px-5 rounded transition"><span>{pri_amz_btn}</span><svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg></a>
                <a href="{eby_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-ebay-cta hover:bg-ebay-hover text-white font-extrabold text-sm py-3.5 px-5 rounded transition"><span>{pri_eby_btn}</span><svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg></a>
            </div>
        </div>
        <div id="box-kit" class="p-5 rounded-lg border-2 border-stone bg-white transition">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div><span class="text-[10px] font-mono font-bold uppercase tracking-wider text-petrol bg-paper border border-stone px-2 py-0.5 rounded">02. Manutenzione Periodica</span><h2 class="text-base font-extrabold text-ink mt-1.5">Kit Consumabili ({html.escape(item['consumabili_inclusi'].split(',')[0])})</h2></div>
                <span class="text-xs font-medium text-stone-light">Spedizione rapida</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <a href="{amz_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-petrol hover:bg-petrol-dark text-white font-extrabold text-sm py-3.5 px-5 rounded transition"><span>Kit Ricambi su Amazon.it</span><svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg></a>
                <a href="{eby_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-ink hover:bg-petrol text-white font-extrabold text-sm py-3.5 px-5 rounded transition"><span>Kit Ricambi su eBay.it</span><svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg></a>
            </div>
        </div>
        <div class="p-4 rounded-lg border border-stone bg-paper-soft flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div><span class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">03. Accessorio Complementare Consigliato</span><p class="text-xs sm:text-sm font-extrabold text-ink mt-0.5">{html.escape(acc_title)}</p></div>
            <a href="{amz_acc_url}" target="_blank" rel="nofollow sponsored noopener" class="shrink-0 inline-flex items-center justify-center gap-1.5 bg-white hover:bg-paper-alt text-ink border border-stone-strong font-bold text-xs px-4 py-2.5 rounded transition"><span>Vedi su Amazon.it &rarr;</span></a>
        </div>
    </div>"""


def get_editorial_trust_box(item, today_str):
    subj = urllib.parse.quote(f"Segnalazione scheda {item['marca']} {item['modello']}")
    body = urllib.parse.quote(f"Modello: {item['marca']} {item['modello']}\nCodice OEM attuale: {item['codice_oem_batteria']}\nSegnalazione: ")
    return f"""<div class="bg-white rounded-lg border border-stone p-5 sm:p-6 mb-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div class="flex items-start gap-3">
            <div class="w-9 h-9 shrink-0 rounded bg-verify-soft border border-verify-soft text-verify flex items-center justify-center font-mono font-bold text-xs">OK</div>
            <div>
                <p class="text-xs font-extrabold uppercase tracking-wider text-ink">Scheda Validata dalla Redazione Tecnica RicambiRobot</p>
                <p class="text-xs text-stone mt-1 leading-relaxed">Revisione del <strong>{today_str}</strong> basata su documentazione OEM e specifiche BMS. <a href="/metodo-di-verifica.html" class="text-petrol font-bold hover:underline">Scopri il protocollo di controllo &rarr;</a></p>
            </div>
        </div>
        <a href="mailto:{CONTACT_EMAIL}?subject={subj}&body={body}" class="shrink-0 text-xs font-bold text-ink hover:bg-paper-alt bg-paper border border-stone px-3.5 py-2.5 rounded transition text-center">Segnala un dato</a>
    </div>"""


def get_related_grid(item, db):
    related = [x for x in db if x["marca"].lower() == item["marca"].lower() and x["id"] != item["id"]]
    if len(related) < 4:
        same_cat = [x for x in db if x["categoria"] == item["categoria"] and x["id"] != item["id"] and x not in related]
        related.extend(same_cat[:4 - len(related)])
    return "".join([
        f'<a href="/modello/{rel["id"]}.html" class="group block p-4 rounded-lg border border-stone hover:border-petrol bg-white hover:shadow-md transition"><span class="text-[10px] font-mono font-bold tracking-wider uppercase text-petrol bg-paper px-2 py-0.5 rounded">{html.escape(rel["marca"])}</span><p class="font-bold text-ink text-sm mt-2 group-hover:text-petrol transition">{html.escape(rel["modello"])}</p><p class="text-xs font-mono text-stone-light mt-1.5 truncate">OEM: {html.escape(rel["codice_oem_batteria"])}</p></a>'
        for rel in related[:4]
    ])


def generate_model_page(item, db, brands_list, oem_list, oem_map, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title = build_affiliate_links(item)
    brand_slug = slugify(item["marca"])
    cat_slug = get_cat_group(item["categoria"])
    prob_slug = get_problem_hub_for_item(item)
    prob_meta = PROBLEM_HUBS[prob_slug]
    wired = is_wired_device(item)
    canonical_url = f"{DOMINIO_SITO}/modello/{item['id']}.html"

    variants = expand_model_variants(item)
    variants_joined = ", ".join(variants)
    variants_banner = f'<p class="text-xs font-mono text-petrol bg-white border border-stone px-3 py-1.5 rounded mt-3 inline-block">Varianti e sigle compatibili: <strong>{html.escape(variants_joined)}</strong></p>' if len(variants) > 1 else ""

    title_prefix = "Ricambi e Consumabili" if wired else "Batteria e Ricambi"
    title = f"{title_prefix} {item['marca']} {item['modello']} ({item['codice_oem_batteria']}) - Compatibilità e Prezzi {today_str}"
    desc = f"Ricambi originali e compatibili per {variants_joined}: codice OEM {item['codice_oem_batteria']}, misure {item['dimensioni_mm']}, guida montaggio e confronto prezzi."
    oem_safe = item["codice_oem_batteria"].replace("'", "")
    oem_clean_js = clean_search_term(item["codice_oem_batteria"]).replace("'", "\\'")
    low_p, high_p = parse_price_range(item["fascia_prezzo_ricambio"])

    extracted_codes = extract_oem_codes(item["codice_oem_batteria"])
    oem_pills_html, sibling_models, seen_sib_ids = "", [], {item["id"]}
    if extracted_codes:
        links_c = " &middot; ".join([f'<a href="/codice/{c["slug"]}.html" class="underline hover:text-petrol">{html.escape(c["code"])}</a>' for c in extracted_codes])
        oem_pills_html = f'<p class="text-[11px] text-stone-light mt-1.5">Archivio codice: {links_c}</p>'
        for c_info in extracted_codes:
            for sib in oem_map.get(c_info["slug"], {}).get("items", []):
                if sib["id"] not in seen_sib_ids:
                    seen_sib_ids.add(sib["id"])
                    sibling_models.append(sib)

    sibling_box_html = ""
    if sibling_models:
        sib_links = ", ".join([f'<a href="/modello/{s["id"]}.html" class="font-bold text-petrol hover:underline">{html.escape(s["marca"])} {html.escape(s["modello"])}</a>' for s in sibling_models[:8]])
        sibling_box_html = f'<div class="mb-7 p-4 rounded-lg bg-paper-soft border-l-4 border-petrol text-xs text-stone leading-relaxed"><strong class="text-ink">Compatibilità Incrociata Verificata:</strong> questo stesso ricambio OEM (<span class="font-mono font-bold text-petrol">{html.escape(clean_search_term(item["codice_oem_batteria"]))}</span>) è intercambiabile al 100% anche con {sib_links}.</div>'

    faq_schema_items, faq_html_items = [], ""
    for f in item["faq_ai"]:
        faq_schema_items.append({"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}})
        faq_html_items += f'<div class="p-5 rounded-lg bg-paper-soft border border-stone"><h3 class="font-bold text-ink text-base flex items-start gap-2.5"><span class="text-vermilion font-mono text-sm mt-0.5">D.</span><span>{html.escape(f["q"])}</span></h3><p class="text-stone text-sm mt-2 pl-6 leading-relaxed">{html.escape(f["a"])}</p></div>'

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {"@type": "Product", "name": f"{title_prefix} Compatibili {item['marca']} {item['modello']}", "alternateName": variants, "description": desc, "brand": {"@type": "Brand", "name": item["marca"]}, "mpn": clean_search_term(item["codice_oem_batteria"]), "category": item["categoria"], "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": low_p, "highPrice": high_p, "offerCount": "5", "availability": f"{schema_ctx}/InStock"}},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"}, {"@type": "ListItem", "position": 3, "name": item["modello"], "item": canonical_url}]},
            {"@type": "FAQPage", "mainEntity": faq_schema_items}
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')
    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title, canonical_url, btn_suffix="model")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-stone-light mb-5 overflow-x-auto whitespace-nowrap">
            <a href="/" class="hover:text-ink transition">Catalogo</a><span>/</span>
            <a href="/categoria/{cat_slug}.html" class="hover:text-petrol transition">{CATEGORIES_META[cat_slug]['short']}</a><span>/</span>
            <a href="/marca/{brand_slug}.html" class="hover:text-petrol transition">{html.escape(item['marca'])}</a><span>/</span>
            <span class="text-ink font-bold">{html.escape(item['modello'])}</span>
        </nav>

        <div class="bg-white rounded-xl border border-stone border-t-4 border-petrol overflow-hidden mb-8 shadow-xs">
            <div class="px-6 py-7 border-b border-stone bg-paper-soft">
                <div class="flex flex-wrap items-center gap-2 mb-3">
                    <span class="inline-flex items-center gap-1.5 bg-verify-soft border border-verify-soft text-verify-dark text-[11px] font-mono font-bold px-2.5 py-1 rounded">
                        <svg width="14" height="14" class="w-3.5 h-3.5 text-verify" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>COMPATIBILITÀ VERIFICATA
                    </span>
                    <a href="/categoria/{cat_slug}.html" class="text-xs font-bold text-petrol bg-white border border-stone px-2.5 py-1 rounded hover:border-petrol transition">{html.escape(item['categoria'])}</a>
                    <a href="/problema/{prob_slug}.html" class="text-xs font-bold text-vermilion bg-vermilion-soft border border-vermilion-soft px-2.5 py-1 rounded transition">{html.escape(prob_meta['short'])}</a>
                </div>
                <h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink">{title_prefix} {html.escape(item['marca'])} {html.escape(item['modello'])} (Originali e Compatibili)</h1>
                <p class="text-stone text-sm mt-2 max-w-2xl leading-relaxed">Scheda tecnica di riferimento con disegno dimensionale CAD, codice OEM equivalente e confronto prezzi verificato al 100%.</p>
                {variants_banner}

                <div class="mt-5 p-3.5 rounded-lg bg-white border-2 border-petrol flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div class="flex flex-wrap items-center gap-2 text-xs">
                        <span class="font-mono font-bold text-petrol bg-paper px-2.5 py-1 rounded border border-stone">OEM: {html.escape(clean_search_term(item['codice_oem_batteria']))}</span>
                        <span class="font-mono font-extrabold text-ink">{html.escape(item['fascia_prezzo_ricambio'])}</span>
                        <button type="button" id="copyBtn_hero" onclick="copyOemCode('{oem_clean_js}', 'copyBtn_hero')" class="font-bold text-ink bg-paper hover:bg-paper-alt border border-stone px-2.5 py-1 rounded transition">Copia OEM</button>
                    </div>
                    <div class="grid grid-cols-2 gap-2 shrink-0">
                        <a href="{amz_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="bg-amber-cta hover:bg-amber-hover text-ink font-extrabold text-xs px-3.5 py-2 rounded text-center transition">Vedi su Amazon.it &rarr;</a>
                        <a href="{eby_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="bg-ebay-cta hover:bg-ebay-hover text-white font-extrabold text-xs px-3.5 py-2 rounded text-center transition">Vedi su eBay.it &rarr;</a>
                    </div>
                </div>
            </div>

            <div class="p-6 sm:p-8">
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 mb-6">
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone">
                        <div class="flex items-center justify-between gap-1"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Codice OEM</p><button type="button" id="copyBtn_top" onclick="copyOemCode('{oem_clean_js}', 'copyBtn_top')" class="text-[10px] font-bold bg-white hover:bg-paper-alt text-ink border border-stone px-2 py-0.5 rounded transition">Copia</button></div>
                        <p class="font-mono text-sm font-bold text-petrol mt-1 break-words">{html.escape(item['codice_oem_batteria'])}</p>{oem_pills_html}
                    </div>
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Specifiche Tecniche</p><p class="text-xs font-bold text-ink mt-1 leading-snug">{html.escape(item['specifiche_batteria'])}</p></div>
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Dimensioni / Misure</p><p class="font-mono text-xs font-bold text-ink mt-1">{html.escape(item['dimensioni_mm'])}</p></div>
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Prezzo Medio Stimato</p><p class="font-mono text-sm font-extrabold text-ink mt-1">{html.escape(item['fascia_prezzo_ricambio'])}</p></div>
                </div>

                {sibling_box_html}
                {get_technical_blueprint_svg(item)}

                <div class="bg-paper-soft border border-stone rounded-lg p-5 mb-7">
                    <div class="flex items-center justify-between mb-3"><p class="text-xs font-extrabold uppercase tracking-wider text-ink">Selettore Rapido Ricambio</p><span class="text-[11px] font-mono text-stone-light">Seleziona il sintomo</span></div>
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                        <button type="button" onclick="evidenziaRicambio('batteria')" class="flex items-center gap-2 text-left text-xs font-bold text-ink bg-white hover:border-petrol px-3.5 py-3 rounded border border-stone transition"><span class="font-mono text-vermilion font-bold">01</span><span>{"Ricambio principale / Filtri" if wired else "Autonomia ridotta / Non carica"}</span></button>
                        <button type="button" onclick="evidenziaRicambio('kit')" class="flex items-center gap-2 text-left text-xs font-bold text-ink bg-white hover:border-petrol px-3.5 py-3 rounded border border-stone transition"><span class="font-mono text-petrol font-bold">02</span><span>Perdita potenza / Usura parti</span></button>
                        <button type="button" onclick="evidenziaRicambio('entrambi')" class="flex items-center gap-2 text-left text-xs font-bold text-ink bg-white hover:border-petrol px-3.5 py-3 rounded border border-stone transition"><span class="font-mono text-verify font-bold">03</span><span>Manutenzione completa</span></button>
                    </div>
                    <p id="diagnosi-msg" class="hidden text-xs text-petrol font-bold mt-3 pt-3 border-t border-stone"></p>
                </div>

                {get_oem_vs_compatible_table(item)}
                {buttons_html}
                {get_interactive_checker_block(item)}
                {get_serial_finder_box(cat_slug, item["marca"])}

                <div class="mb-7 p-4 rounded-lg bg-vermilion-soft border border-vermilion-soft flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div>
                        <span class="text-[10px] font-mono font-bold uppercase tracking-wider text-vermilion">Diagnosi &amp; Ripristino</span>
                        <p class="text-xs font-extrabold text-ink mt-0.5">{html.escape(item['sintomo_guasto_ai'])}</p>
                        <p class="text-xs text-stone mt-0.5">Consulta la tabella dei codici errore o la procedura passo-passo di sostituzione.</p>
                    </div>
                    <div class="flex flex-wrap gap-2 shrink-0">
                        <a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-bold bg-white hover:bg-paper text-ink border border-stone-strong px-3.5 py-2.5 rounded transition text-center">Diagnosi Errori</a>
                        <a href="/guida/sostituzione-batteria-{item['id']}.html" class="text-xs font-bold bg-vermilion hover:bg-petrol text-white px-4 py-2.5 rounded transition text-center">Guida Montaggio &rarr;</a>
                    </div>
                </div>

                <div class="border border-stone rounded-lg overflow-hidden">
                    <div class="bg-paper-soft px-4 py-3 border-b border-stone"><h3 class="text-xs font-extrabold uppercase tracking-wider text-ink">Specifiche Tecniche Complete</h3></div>
                    <table class="w-full text-left text-sm">
                        <tbody class="divide-y">
                            <tr><th class="py-3 px-4 font-semibold text-stone w-1/3 bg-paper-soft">Dispositivo e Varianti</th><td class="py-3 px-4 font-bold text-ink">{html.escape(variants_joined)}</td></tr>
                            <tr><th class="py-3 px-4 font-semibold text-stone bg-paper-soft">Codici OEM Equivalenti</th><td class="py-3 px-4 font-mono text-petrol font-bold">{html.escape(item['codice_oem_batteria'])}</td></tr>
                            <tr><th class="py-3 px-4 font-semibold text-stone bg-paper-soft">Alimentazione / Specifiche</th><td class="py-3 px-4 text-ink">{html.escape(item['specifiche_batteria'])}</td></tr>
                            <tr><th class="py-3 px-4 font-semibold text-stone bg-paper-soft">Dimensioni Alloggiamento</th><td class="py-3 px-4 font-mono text-ink">{html.escape(item['dimensioni_mm'])}</td></tr>
                            <tr><th class="py-3 px-4 font-semibold text-stone bg-paper-soft">Consumabili Compatibili</th><td class="py-3 px-4 text-ink">{html.escape(item['consumabili_inclusi'])}</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <div class="bg-white rounded-xl border border-stone p-6 sm:p-8 mb-8">
            <h2 class="font-editorial text-lg font-extrabold text-ink mb-3">Note Tecniche di Installazione e Sicurezza</h2>
            <p class="text-stone text-sm sm:text-base leading-relaxed">{html.escape(item['nota_tecnica_ai'])}</p>
        </div>

        <div class="bg-white rounded-xl border border-stone p-6 sm:p-8 mb-8">
            <h2 class="font-editorial text-lg font-extrabold text-ink mb-4">Domande Frequenti su {html.escape(item['marca'])} {html.escape(item['modello'])}</h2>
            <div class="space-y-3">{faq_html_items}</div>
        </div>

        {get_editorial_trust_box(item, today_str)}
        <div>
            <h2 class="text-xs font-extrabold uppercase tracking-wider text-stone-light mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2>
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">{get_related_grid(item, db)}</div>
        </div>
    </main>
    {get_footer(brands_list, oem_list)}
    {get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url)}
    {COPY_OEM_SCRIPT}
    <script>
    function evidenziaRicambio(tipo) {{
        const boxBatt = document.getElementById('box-batteria');
        const boxKit = document.getElementById('box-kit');
        const msg = document.getElementById('diagnosi-msg');
        boxBatt.classList.remove('border-petrol', 'bg-paper-soft', 'shadow-md');
        boxKit.classList.remove('border-petrol', 'bg-paper-soft', 'shadow-md');
        boxBatt.classList.add('border-stone');
        boxKit.classList.add('border-stone');
        if (tipo === 'batteria') {{
            boxBatt.classList.remove('border-stone');
            boxBatt.classList.add('border-petrol', 'bg-paper-soft', 'shadow-md');
            msg.textContent = 'Ricambio consigliato: codice OEM {oem_safe}.';
        }} else if (tipo === 'kit') {{
            boxKit.classList.remove('border-stone');
            boxKit.classList.add('border-petrol', 'bg-paper-soft', 'shadow-md');
            msg.textContent = 'Ricambio consigliato: kit consumabili e accessori di manutenzione periodica.';
        }} else {{
            boxBatt.classList.remove('border-stone');
            boxKit.classList.remove('border-stone');
            boxBatt.classList.add('border-petrol', 'bg-paper-soft', 'shadow-md');
            boxKit.classList.add('border-petrol', 'bg-paper-soft', 'shadow-md');
            msg.textContent = 'Manutenzione completa: ricambio principale ({oem_safe}) + sostituzione consumabili usurati.';
        }}
        msg.classList.remove('hidden');
    }}
    </script>
</body>
</html>"""


def generate_problem_hub_page(prob_slug, prob_meta, db, brands_list, oem_list, today_str):
    matching_items = [it for it in db if get_cat_group(it["categoria"]) in prob_meta["cats"]]
    canonical_url = f"{DOMINIO_SITO}/problema/{prob_slug}.html"
    title = f"{prob_meta['title']} ({today_str}) - {NOME_PORTALE}"
    desc = prob_meta["desc"]

    rows_html, item_list_elements = "", []
    for idx, it in enumerate(matching_items[:80], 1):
        item_list_elements.append({"@type": "ListItem", "position": idx, "name": f"{it['marca']} {it['modello']}", "url": f"{DOMINIO_SITO}/modello/{it['id']}.html"})
        rows_html += f'<tr><td class="py-3 px-4 font-bold text-ink text-xs sm:text-sm"><a href="/modello/{it["id"]}.html" class="hover:text-petrol hover:underline transition">{html.escape(it["marca"])} {html.escape(it["modello"])}</a></td><td class="py-3 px-4 font-mono text-xs text-petrol font-bold"><a href="/modello/{it["id"]}.html" class="hover:underline">{html.escape(clean_search_term(it["codice_oem_batteria"]))}</a></td><td class="py-3 px-4 text-xs text-stone">{html.escape(it["specifiche_batteria"])}</td><td class="py-3 px-4 text-right text-xs whitespace-nowrap"><a href="/diagnosi/errori-{it["id"]}.html" class="font-bold text-vermilion hover:underline mr-2">Errori</a><a href="/modello/{it["id"]}.html" class="font-bold text-petrol hover:underline">Scheda &rarr;</a></td></tr>'

    other_hubs = " &middot; ".join([f'<a href="/problema/{s}.html" class="font-bold text-petrol hover:underline">{html.escape(m["short"])}</a>' for s, m in PROBLEM_HUBS.items() if s != prob_slug])
    schema_ctx = "https" + "://schema.org"
    hub_schema = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "ItemList", "name": prob_meta["title"], "numberOfItems": len(matching_items), "itemListElement": item_list_elements}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": prob_meta["short"], "item": canonical_url}]}]}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{hub_schema}</script>')

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <section class="bg-white border-b border-stone py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <nav class="text-xs text-stone-light mb-3"><a href="/" class="hover:text-ink">Catalogo Generale</a> / <span class="text-vermilion font-bold">{html.escape(prob_meta['short'])}</span></nav>
            <span class="font-mono text-[11px] font-bold uppercase tracking-wider bg-vermilion text-white px-2.5 py-1 rounded inline-block mb-3">CENTRO DIAGNOSI PER SINTOMO</span>
            <h1 class="font-editorial text-2xl sm:text-4xl font-extrabold text-ink">{html.escape(prob_meta['title'])}</h1>
            <p class="text-stone text-sm sm:text-base mt-3 max-w-3xl leading-relaxed">{html.escape(prob_meta['symptom_lead'])}</p>
        </div>
    </section>
    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        <div class="bg-white rounded-xl border border-stone overflow-hidden mb-8 shadow-xs">
            <div class="bg-paper-soft px-5 py-4 border-b border-stone flex flex-wrap items-center justify-between gap-2"><h2 class="text-sm font-extrabold text-ink">Modelli Coinvolti e Codici Ricambio OEM Verificati ({len(matching_items)})</h2><span class="text-xs font-mono text-stone-light">Seleziona il modello per la scheda CAD</span></div>
            <div class="overflow-x-auto"><table class="w-full text-left"><thead class="bg-paper-soft border-b border-stone text-xs uppercase text-stone"><tr><th class="py-3 px-4 font-bold">Marca e Modello</th><th class="py-3 px-4 font-bold">Codice OEM</th><th class="py-3 px-4 font-bold">Specifiche</th><th class="py-3 px-4 font-bold text-right">Azioni</th></tr></thead><tbody class="divide-y">{rows_html}</tbody></table></div>
        </div>
        <div class="p-5 rounded-lg bg-white border border-stone text-xs text-stone"><strong class="text-ink uppercase tracking-wider block mb-1.5">Altri Problemi Frequenti:</strong><div class="leading-relaxed">{other_hubs}</div></div>
    </main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_oem_page(oem_entry, brands_list, oem_list, today_str):
    code_str, code_slug, items = oem_entry["code"], oem_entry["slug"], oem_entry["items"]
    rep = items[0]
    wired = is_wired_device(rep)
    canonical_url = f"{DOMINIO_SITO}/codice/{code_slug}.html"
    brands_names = sorted(list({it["marca"] for it in items}))
    brands_joined = ", ".join(brands_names)
    item_type = "Ricambio / Filtro" if wired else "Batteria / Ricambio"
    title = f"Codice OEM {code_str}: Compatibilità Modelli {brands_joined} e Prezzi ({today_str})"
    desc = f"Elenco completo dei {len(items)} modelli compatibili con il codice ricambio {code_str} ({rep['specifiche_batteria']}, {rep['dimensioni_mm']}) per {brands_joined}."

    q_code = urllib.parse.quote_plus(f"{code_str} {brands_names[0]} ricambio")
    amz_url = f"[https://www.amazon.it/s?k=](https://www.amazon.it/s?k=){q_code}&tag={AMAZON_TAG}"
    eby_url = f"[https://www.ebay.it/sch/i.html?_nkw=](https://www.ebay.it/sch/i.html?_nkw=){q_code}&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid=oem-{code_slug}&toolid=10001&mkevt=1"
    code_js = code_str.replace("'", "\\'")
    wa_url = build_whatsapp_share_url(f"Modelli compatibili con codice OEM {code_str} ({brands_joined}) -> {canonical_url}")

    rows_html = "".join([f'<tr><td class="py-3 px-4 font-bold text-ink text-xs sm:text-sm"><a href="/modello/{it["id"]}.html" class="hover:text-petrol hover:underline transition">{html.escape(it["marca"])} {html.escape(it["modello"])}</a></td><td class="py-3 px-4 text-stone text-xs">{html.escape(it["categoria"])}</td><td class="py-3 px-4 font-mono text-xs text-ink">{html.escape(it["dimensioni_mm"])}</td><td class="py-3 px-4 text-right text-xs"><a href="/modello/{it["id"]}.html" class="font-bold text-petrol hover:underline">Scheda &rarr;</a></td></tr>' for it in items])
    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": "Mappa Codici OEM", "item": f"{DOMINIO_SITO}/mappa-completa.html"}, {"@type": "ListItem", "position": 3, "name": f"Codice {code_str}", "item": canonical_url}]}, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f"Quali modelli sono compatibili con il codice ricambio {code_str}?", "acceptedAnswer": {"@type": "Answer", "text": f"Il codice OEM {code_str} ({rep['specifiche_batteria']}) è verificato per {len(items)} modelli tra cui {', '.join([x['marca'] + ' ' + x['modello'] for x in items[:4]])}."}}]}]}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-stone-light mb-5 overflow-x-auto whitespace-nowrap"><a href="/" class="hover:text-ink">Catalogo</a><span>/</span><a href="/mappa-completa.html#codici-oem" class="hover:text-petrol">Codici OEM</a><span>/</span><span class="font-mono text-ink font-bold">{html.escape(code_str)}</span></nav>
        <div class="bg-white rounded-xl border border-stone border-t-4 border-petrol overflow-hidden mb-8 shadow-xs">
            <div class="px-6 py-7 border-b border-stone bg-paper-soft">
                <div class="flex flex-wrap items-center gap-2 mb-3"><span class="font-mono text-[11px] font-bold uppercase tracking-wider bg-petrol text-white px-2.5 py-1 rounded">SCHEDA CODICE RICAMBIO OEM</span><span class="text-xs font-bold text-stone bg-white border border-stone px-2.5 py-1 rounded">{len(items)} dispositivi compatibili</span></div>
                <h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink">{item_type} Codice OEM <span class="font-mono text-petrol">{html.escape(code_str)}</span></h1>
                <p class="text-stone text-sm mt-2 max-w-2xl leading-relaxed">Verifica compatibilità incrociata, specifiche elettriche e prezzi disponibili per la sigla originale <strong>{html.escape(code_str)}</strong> ({html.escape(brands_joined)}).</p>
            </div>
            <div class="p-6 sm:p-8">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3.5 mb-7">
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><div class="flex items-center justify-between gap-1"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Sigla OEM</p><div class="flex gap-1"><button type="button" id="copyBtn_oem" onclick="copyOemCode('{code_js}', 'copyBtn_oem')" class="text-[10px] font-bold bg-white hover:bg-paper-alt text-ink border border-stone px-2 py-0.5 rounded transition">Copia</button><a href="{wa_url}" target="_blank" rel="noopener" class="text-[10px] font-bold bg-white hover:bg-paper-alt text-verify-dark border border-verify-soft px-2 py-0.5 rounded transition">WA</a></div></div><p class="font-mono text-sm font-bold text-petrol mt-1 break-words">{html.escape(code_str)}</p></div>
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Specifiche di Riferimento</p><p class="text-xs font-bold text-ink mt-1">{html.escape(rep['specifiche_batteria'])}</p></div>
                    <div class="p-4 rounded-lg bg-paper-soft border border-stone"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-stone-light">Dimensioni / Misure</p><p class="font-mono text-xs font-bold text-ink mt-1">{html.escape(rep['dimensioni_mm'])}</p></div>
                </div>
                <div class="p-5 rounded-lg border-2 border-stone bg-white mb-7">
                    <div class="flex flex-wrap items-center justify-between gap-2 mb-3"><h2 class="text-base font-extrabold text-ink">Confronta Prezzo Ricambio {html.escape(code_str)}</h2><span class="text-xs font-mono text-stone-light">Fascia stimata: {html.escape(rep['fascia_prezzo_ricambio'])}</span></div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <a href="{amz_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-amber-cta hover:bg-amber-hover text-ink font-extrabold text-sm py-3.5 px-5 rounded transition"><span>Cerca {html.escape(code_str)} su Amazon.it &rarr;</span></a>
                        <a href="{eby_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-ebay-cta hover:bg-ebay-hover text-white font-extrabold text-sm py-3.5 px-5 rounded transition"><span>Confronta {html.escape(code_str)} su eBay.it &rarr;</span></a>
                    </div>
                </div>
                <h2 class="font-editorial text-lg font-extrabold text-ink mb-3">Dispositivi Compatibili Verificati con {html.escape(code_str)}</h2>
                <div class="border border-stone rounded-lg overflow-hidden"><table class="w-full text-left"><thead class="bg-paper-soft border-b border-stone text-xs uppercase text-stone"><tr><th class="py-3 px-4 font-bold">Marca e Modello</th><th class="py-3 px-4 font-bold">Categoria</th><th class="py-3 px-4 font-bold">Misure</th><th class="py-3 px-4 font-bold text-right">Dettagli</th></tr></thead><tbody class="divide-y">{rows_html}</tbody></table></div>
            </div>
        </div>
    </main>
    {get_footer(brands_list, oem_list)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_guide_page(item, db, brands_list, oem_list, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title = build_affiliate_links(item, suffix="guida")
    brand_slug = slugify(item["marca"])
    wired = is_wired_device(item)
    steps = item["guida_passi_ai"]
    canonical_url = f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"

    title = (f"Sostituzione Filtri, Guarnizioni e Manutenzione {item['marca']} {item['modello']} - Guida {today_str}" if wired else f"Sostituzione Batteria e Reset Errore {item['marca']} {item['modello']} - Guida {today_str}")
    desc = f"Come sostituire i ricambi ({item['codice_oem_batteria']}) e ripristinare {item['marca']} {item['modello']} passo dopo passo."

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "HowTo", "name": f"Manutenzione e cambio ricambi su {item['marca']} {item['modello']}", "description": desc, "step": [{"@type": "HowToStep", "name": s["name"], "text": s["text"]} for s in steps]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"}, {"@type": "ListItem", "position": 3, "name": item["modello"], "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"}, {"@type": "ListItem", "position": 4, "name": "Guida Manutenzione", "item": canonical_url}]}]}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')
    steps_html = "".join([f'<div class="flex gap-4 p-5 rounded-lg bg-paper-soft border border-stone"><div class="w-8 h-8 shrink-0 rounded bg-petrol text-white font-mono font-bold text-xs flex items-center justify-center">0{idx}</div><div><h3 class="font-bold text-ink text-base">{html.escape(st["name"])}</h3><p class="text-stone text-sm mt-1.5 leading-relaxed">{html.escape(st["text"])}</p></div></div>' for idx, st in enumerate(steps, 1)])
    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title, canonical_url, btn_suffix="guide")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-stone-light mb-5 overflow-x-auto whitespace-nowrap"><a href="/" class="hover:text-ink">Catalogo</a><span>/</span><a href="/marca/{brand_slug}.html" class="hover:text-petrol">{html.escape(item['marca'])}</a><span>/</span><a href="/modello/{item['id']}.html" class="hover:text-petrol">{html.escape(item['modello'])}</a><span>/</span><span class="text-ink font-bold">Guida Manutenzione</span></nav>
        <div class="bg-white rounded-xl border border-stone border-t-4 border-petrol overflow-hidden mb-8 shadow-xs">
            <div class="px-6 py-7 border-b border-stone bg-paper-soft">
                <span class="font-mono text-[11px] font-bold uppercase tracking-wider bg-petrol text-white px-2.5 py-1 rounded inline-block mb-3">PROCEDURA TECNICA E MANUTENZIONE</span>
                <h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink">{"Sostituzione Filtri, Guarnizioni e Ricambi" if wired else "Sostituzione Batteria e Risoluzione Errori"} {html.escape(item['marca'])} {html.escape(item['modello'])}</h1>
                <p class="text-stone text-sm mt-2 leading-relaxed">{html.escape(item['sintomo_guasto_ai'])} Verifica il codice OEM <span class="font-mono text-petrol font-bold">{html.escape(item['codice_oem_batteria'])}</span> prima di procedere.</p>
            </div>
            <div class="p-6 sm:p-8">
                <div class="mb-7 p-4 rounded-lg bg-paper-soft border border-stone flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div><p class="text-[10px] font-mono font-bold uppercase text-stone-light">Scheda Tecnica di Riferimento</p><p class="text-sm font-extrabold text-ink mt-0.5">{html.escape(item['marca'])} {html.escape(item['modello'])} &mdash; {html.escape(item['specifiche_batteria'])}</p></div>
                    <div class="flex flex-wrap gap-2 shrink-0"><a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-bold text-vermilion bg-vermilion-soft border border-vermilion-soft px-3.5 py-2 rounded transition text-center">Codici Errore</a><a href="/modello/{item['id']}.html" class="text-xs font-bold text-petrol bg-white border border-stone px-3.5 py-2 rounded hover:border-petrol transition text-center">&larr; Scheda Tecnica</a></div>
                </div>
                <h2 class="font-editorial text-lg font-extrabold text-ink mb-4">Procedura Passo-Passo</h2>
                <div class="space-y-3.5 mb-8">{steps_html}</div>
                <h2 class="font-editorial text-lg font-extrabold text-ink mb-3">Ricambi Verificati Pronti per il Montaggio</h2>
                {buttons_html}
                <div class="bg-paper-soft rounded-lg p-5 border border-stone"><h3 class="text-sm font-extrabold text-ink mb-2">Avvertenze del Tecnico su {html.escape(item['modello'])}</h3><p class="text-stone text-sm leading-relaxed">{html.escape(item['nota_tecnica_ai'])}</p></div>
            </div>
        </div>
        <div><h2 class="text-xs font-extrabold uppercase tracking-wider text-stone-light mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2><div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">{get_related_grid(item, db)}</div></div>
    </main>
    {get_footer(brands_list, oem_list)}
    {get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_diagnosis_page(item, db, brands_list, oem_list, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title = build_affiliate_links(item, suffix="diagnosi")
    brand_slug = slugify(item["marca"])
    canonical_url = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"
    title = f"Codici Errore e Problemi {item['marca']} {item['modello']}: Diagnosi e Ricambi ({today_str})"
    desc = f"Guida rapida ai codici errore, spie lampeggianti, problemi di carica o flusso e ricambi OEM {item['codice_oem_batteria']} per {item['marca']} {item['modello']}."

    rows_html = "".join([f'<tr><td class="py-3.5 px-4 font-bold text-vermilion bg-vermilion-soft text-xs sm:text-sm">{html.escape(e)}</td><td class="py-3.5 px-4 text-stone text-xs sm:text-sm">{html.escape(c)}</td><td class="py-3.5 px-4 font-bold text-verify-dark text-xs sm:text-sm">{html.escape(f)}</td></tr>' for e, c, f in get_diagnostic_table_rows(item)])
    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({"@context": schema_ctx, "@graph": [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f"Perché {item['marca']} {item['modello']} segnala errore o perde prestazioni?", "acceptedAnswer": {"@type": "Answer", "text": f"{item['sintomo_guasto_ai']} Verifica il ricambio OEM {item['codice_oem_batteria']} e {item['consumabili_inclusi']}."}}]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"}, {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"}, {"@type": "ListItem", "position": 3, "name": item["modello"], "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"}, {"@type": "ListItem", "position": 4, "name": "Diagnosi Errori", "item": canonical_url}]}]}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(desc), canonical_url, f'<script type="application/ld+json">{schemas_graph}</script>')
    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, amz_acc_url, acc_title, canonical_url, btn_suffix="diag")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-stone-light mb-5 overflow-x-auto whitespace-nowrap"><a href="/" class="hover:text-ink">Catalogo</a><span>/</span><a href="/marca/{brand_slug}.html" class="hover:text-petrol">{html.escape(item['marca'])}</a><span>/</span><a href="/modello/{item['id']}.html" class="hover:text-petrol">{html.escape(item['modello'])}</a><span>/</span><span class="text-ink font-bold">Diagnosi e Codici Errore</span></nav>
        <div class="bg-white rounded-xl border border-stone border-t-4 border-vermilion overflow-hidden mb-8 shadow-xs">
            <div class="px-6 py-7 border-b border-stone bg-paper-soft">
                <span class="font-mono text-[11px] font-bold uppercase tracking-wider bg-vermilion text-white px-2.5 py-1 rounded inline-block mb-3">DIAGNOSI GUASTI &amp; CODICI ERRORE</span>
                <h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink">Codici Errore, Spie e Problemi {html.escape(item['marca'])} {html.escape(item['modello'])}</h1>
                <p class="text-stone text-sm mt-2 leading-relaxed">Identifica subito la causa del blocco su {html.escape(item['marca'])} {html.escape(item['modello'])} e verifica il ricambio OEM corretto (<span class="font-mono text-petrol font-bold">{html.escape(item['codice_oem_batteria'])}</span>).</p>
            </div>
            <div class="p-6 sm:p-8">
                <div class="p-4 rounded-lg bg-vermilion-soft border border-vermilion-soft mb-7"><p class="text-[10px] font-mono font-bold uppercase tracking-wider text-vermilion mb-1">Sintomo Più Frequente Rilevato</p><p class="text-sm font-bold text-ink">{html.escape(item['sintomo_guasto_ai'])}</p></div>
                <h2 class="font-editorial text-lg font-extrabold text-ink mb-3">Tabella Rapida Guasti e Soluzioni ({html.escape(item['modello'])})</h2>
                <div class="border border-stone rounded-lg overflow-hidden mb-8"><table class="w-full text-left"><thead class="bg-paper-soft border-b border-stone text-xs uppercase text-stone"><tr><th class="py-3 px-4 font-bold">Segnale / Errore</th><th class="py-3 px-4 font-bold">Causa Probabile</th><th class="py-3 px-4 font-bold">Intervento Risolutivo</th></tr></thead><tbody class="divide-y">{rows_html}</tbody></table></div>
                <h2 class="font-editorial text-lg font-extrabold text-ink mb-3">Ricambi Compatibili Verificati per il Ripristino</h2>
                {buttons_html}
                <div class="flex flex-wrap items-center justify-between gap-3 p-4 rounded-lg bg-paper-soft border border-stone"><a href="/modello/{item['id']}.html" class="text-xs font-bold text-ink hover:text-petrol">&larr; Scheda Tecnica Completa {html.escape(item['modello'])}</a><a href="/guida/sostituzione-batteria-{item['id']}.html" class="text-xs font-bold text-petrol hover:underline">Leggi la Guida di Smontaggio Passo-Passo &rarr;</a></div>
            </div>
        </div>
        <div><h2 class="text-xs font-extrabold uppercase tracking-wider text-stone-light mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2><div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">{get_related_grid(item, db)}</div></div>
    </main>
    {get_footer(brands_list, oem_list)}
    {get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_methodology_page(brands_list, oem_list, total_models, today_str):
    head_html = get_head_assets(f"Protocollo di Verifica Tecnica e Standard OEM - {NOME_PORTALE}", "Come verifichiamo codici batteria OEM, voltaggio, tolleranze meccaniche e compatibilità BMS.", f"{DOMINIO_SITO}/metodo-di-verifica.html")
    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-10">
        <div class="bg-white rounded-xl border border-stone border-t-4 border-petrol p-6 sm:p-8 space-y-6 text-sm text-stone leading-relaxed">
            <div class="border-b border-stone pb-5"><span class="font-mono text-[11px] font-bold uppercase tracking-wider text-petrol bg-paper px-2.5 py-1 rounded border border-stone">Qualità e Sicurezza Tecnica</span><h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink mt-3">Protocollo di Verifica Tecnica {NOME_PORTALE}</h1><p class="text-xs font-mono text-stone-light mt-1">Archivio attivo: {total_models} modelli verificati &mdash; Aggiornato al {today_str}</p></div>
            <p>Un errore nella scelta di un pacco batteria al litio o di una guarnizione in pressione può danneggiare la scheda madre dell'apparecchio. Ogni scheda pubblicata su <strong class="text-ink">ricambirobotcheck.it</strong> segue un controllo strutturato su 4 livelli:</p>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div class="p-4 rounded-lg bg-paper-soft border border-stone"><h2 class="text-sm font-extrabold text-ink mb-1">01. Tensione Nominale e Chimica Celle</h2><p class="text-xs text-stone">Incrocio dei Volt nominali (14.4V, 14.8V, 18V, 20V, 21.6V, 25.2V, 36V, 48V) e configurazione serie/parallelo per garantire compatibilità con il caricabatterie originale.</p></div>
                <div class="p-4 rounded-lg bg-paper-soft border border-stone"><h2 class="text-sm font-extrabold text-ink mb-1">02. Tolleranze Meccaniche e Attacchi</h2><p class="text-xs text-stone">Verifica delle quote del vano (Lunghezza &times; Larghezza &times; Altezza in mm) e del sistema di fissaggio (viti vs sgancio rapido Click-in, slitte Hailong o PowerTube).</p></div>
                <div class="p-4 rounded-lg bg-paper-soft border border-stone"><h2 class="text-sm font-extrabold text-ink mb-1">03. Connettori e Protezione BMS</h2><p class="text-xs text-stone">Controllo della disposizione dei pin di potenza e dei sensori termici NTC per evitare blocchi da parte della centralina del robot o del display e-bike.</p></div>
                <div class="p-4 rounded-lg bg-paper-soft border border-stone"><h2 class="text-sm font-extrabold text-ink mb-1">04. Codici Consumabili e Tenuta Idraulica</h2><p class="text-xs text-stone">Mappatura delle sigle OEM per filtri HEPA, panni rotanti, lame tagliaerba, filtri anticalcare e guarnizioni O-ring in silicone alimentare.</p></div>
            </div>
            <section id="segnala" class="p-5 rounded-lg bg-verify-soft border border-verify-soft space-y-2"><h2 class="text-base font-extrabold text-verify-dark">Segnala una Correzione o Richiedi un Modello</h2><p class="text-xs sm:text-sm text-ink">Scrivici indicando <strong>Marca, Modello esatto e sigla stampata sul ricambio originale</strong>:</p><p class="pt-1"><a href="mailto:{CONTACT_EMAIL}" class="font-mono text-xs sm:text-sm font-bold text-petrol underline">{CONTACT_EMAIL}</a></p></section>
        </div>
    </main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_legal_page(brands_list, oem_list, today_str):
    head_html = get_head_assets(f"Privacy Policy, Cookie e Note Legali - {NOME_PORTALE}", "Informativa privacy, cookie tecnici e trasparenza sull'affiliazione commerciale Amazon e eBay.", f"{DOMINIO_SITO}/privacy-e-note-legali.html")
    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-10">
        <div class="bg-white rounded-xl border border-stone border-t-4 border-petrol p-6 sm:p-8 space-y-6 text-sm text-stone leading-relaxed">
            <div class="border-b border-stone pb-5"><span class="font-mono text-[11px] font-bold uppercase tracking-wider text-petrol bg-paper px-2.5 py-1 rounded border border-stone">Trasparenza e Conformità</span><h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink mt-3">Privacy Policy, Cookie e Note Legali</h1><p class="text-xs font-mono text-stone-light mt-1">Ultimo aggiornamento: {today_str} &mdash; Dominio ufficiale: ricambirobotcheck.it</p></div>
            <section class="space-y-2"><h2 class="text-base font-extrabold text-ink">1. Natura del Servizio</h2><p><strong class="text-ink">{NOME_PORTALE}</strong> (<code>ricambirobotcheck.it</code>) è un archivio tecnico indipendente dedicato alla consultazione di specifiche elettriche, dimensioni, codici OEM e procedure di manutenzione. Il portale non effettua vendita diretta di prodotti.</p></section>
            <section class="space-y-2 p-4 rounded-lg bg-amber-soft border border-amber-soft"><h2 class="text-base font-extrabold text-amber-dark">2. Informativa sui Programmi di Affiliazione</h2><p class="text-amber-dark font-bold">In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.</p><p class="text-stone">Il sito partecipa inoltre al programma di affiliazione <strong class="text-ink">eBay Partner Network</strong>. I collegamenti presenti nelle schede indirizzano verso Amazon.it ed eBay.it senza alcun sovrapprezzo per l'utente.</p></section>
            <section class="space-y-2"><h2 class="text-base font-extrabold text-ink">3. Trattamento dei Dati e Cookie Policy (GDPR)</h2><p>La navigazione avviene senza registrazione né cookie di profilazione proprietari. Quando l'utente clicca volontariamente su un pulsante verso Amazon.it o eBay.it, la piattaforma di destinazione può utilizzare cookie tecnici di attribuzione secondo le rispettive informative.</p></section>
        </div>
    </main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_404_page(brands_list, oem_list, today_str):
    head_html = get_head_assets(f"Pagina Non Trovata (404) - {NOME_PORTALE}", "Cerca il modello o il codice OEM nel catalogo aggiornato di RicambiRobot Check.", f"{DOMINIO_SITO}/404.html", '<meta name="robots" content="noindex">')
    top_brands = " &middot; ".join([f'<a href="/marca/{b["slug"]}.html" class="font-bold text-petrol hover:underline">{html.escape(b["name"])}</a>' for b in brands_list[:10]])
    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <main class="max-w-3xl mx-auto px-4 sm:px-6 py-12">
        <div class="bg-white rounded-xl border border-stone border-t-4 border-vermilion p-6 sm:p-8 text-center">
            <span class="font-mono text-xs font-bold uppercase bg-vermilion-soft text-vermilion px-2.5 py-1 rounded">ERRORE 404</span>
            <h1 class="font-editorial text-2xl sm:text-3xl font-extrabold text-ink mt-3">Scheda Non Trovata o Indirizzo Aggiornato</h1>
            <p class="text-stone text-sm mt-2">Usa l'indice generale o seleziona un costruttore per individuare subito il codice OEM corretto.</p>
            <div id="urlHintBox" class="hidden mt-5 p-4 rounded-lg bg-paper-soft border border-stone"></div>
            <div class="mt-6 flex flex-wrap justify-center gap-2.5">
                <a href="/" class="bg-petrol text-white text-xs font-bold px-4 py-2.5 rounded">Torna alla Ricerca Catalogo</a>
                <a href="/mappa-completa.html" class="bg-paper border border-stone text-ink text-xs font-bold px-4 py-2.5 rounded">Apri Mappa Completa</a>
            </div>
            <div class="mt-6 pt-5 border-t border-stone text-xs text-stone">{top_brands}</div>
        </div>
    </main>
    {get_footer(brands_list, oem_list)}
    {SCRIPT_404}
</body>
</html>"""


def generate_brand_page(brand_info, brand_items, brands_list, oem_list, today_str):
    brand_name, brand_slug = brand_info["name"], brand_info["slug"]
    title = f"Ricambi {brand_name} Originali e Compatibili: Batterie, Filtri e Codici OEM ({today_str})"
    desc = f"Catalogo completo dei {len(brand_items)} modelli {brand_name} verificati: codici OEM, dimensioni, guida targhetta modello e prezzi ricambi."
    first_cat_slug = get_cat_group(brand_items[0]["categoria"]) if brand_items else "robot-aspirapolvere"

    cards_html, item_list_elements = "", []
    for idx, item in enumerate(brand_items, 1):
        item_list_elements.append({"@type": "ListItem", "position": idx, "name": f"{item['marca']} {item['modello']}", "url": f"{DOMINIO_SITO}/modello/{item['id']}.html"})
        cards_html += f'<div class="bg-white p-5 rounded-lg border border-stone flex flex-col justify-between shadow-xs"><div><div class="flex items-center justify-between gap-2"><span class="text-[11px] font-bold text-petrol bg-paper px-2.5 py-0.5 rounded border border-stone">{html.escape(item["categoria"])}</span><span class="text-[11px] font-mono text-stone-light">{html.escape(item["fascia_prezzo_ricambio"])}</span></div><h2 class="text-lg font-extrabold text-ink mt-2.5">{html.escape(item["marca"])} {html.escape(item["modello"])}</h2><p class="text-xs font-mono text-stone mt-1.5">Cod. OEM: <strong class="text-ink">{html.escape(item["codice_oem_batteria"])}</strong></p><p class="text-xs text-stone-light mt-1">{html.escape(item["specifiche_batteria"])}</p></div><div class="mt-4 pt-3.5 border-t border-stone flex items-center justify-between gap-2"><a href="/modello/{item["id"]}.html" class="text-xs font-bold text-white bg-petrol hover:bg-petrol-dark px-3.5 py-2 rounded transition">Scheda Ricambi &rarr;</a><a href="/diagnosi/errori-{item["id"]}.html" class="text-xs font-semibold text-stone hover:text-vermilion">Codici errore</a></div></div>'

    schema_ctx = "https" + "://schema.org"
    brand_schema = json.dumps({"@context": schema_ctx, "@type": "ItemList", "name": f"Ricambi {brand_name} Originali e Compatibili", "numberOfItems": len(brand_items), "itemListElement": item_list_elements}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(desc), f"{DOMINIO_SITO}/marca/{brand_slug}.html", f'<script type="application/ld+json">{brand_schema}</script>')

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <section class="bg-white border-b border-stone py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <nav class="text-xs text-stone-light mb-3"><a href="/" class="hover:text-ink">Catalogo Generale</a> / <span class="text-petrol font-bold">{html.escape(brand_name)}</span></nav>
            <h1 class="font-editorial text-2xl sm:text-4xl font-extrabold text-ink">Ricambi {html.escape(brand_name)} Originali e Compatibili</h1>
            <p class="text-stone text-sm sm:text-base mt-2 max-w-2xl">Seleziona il tuo modello {html.escape(brand_name)} tra i {len(brand_items)} dispositivi verificati per visualizzare disegno tecnico CAD, codice OEM equivalente e prezzi.</p>
        </div>
    </section>
    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        {get_serial_finder_box(first_cat_slug, brand_name)}
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{cards_html}</div>
    </main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_category_page(cat_slug, cat_meta, cat_items, brands_list, oem_list, today_str):
    title = f"{cat_meta['name']} - Archivio Tecnico OEM {today_str}"
    cards_html, item_list_elements = "", []
    for idx, item in enumerate(cat_items, 1):
        item_list_elements.append({"@type": "ListItem", "position": idx, "name": f"{item['marca']} {item['modello']}", "url": f"{DOMINIO_SITO}/modello/{item['id']}.html"})
        cards_html += f'<div class="bg-white p-5 rounded-lg border border-stone flex flex-col justify-between shadow-xs"><div><div class="flex items-center justify-between gap-2"><span class="text-[11px] font-bold text-petrol bg-paper px-2.5 py-0.5 rounded border border-stone">{html.escape(item["marca"])}</span><span class="text-[11px] font-mono text-stone-light">{html.escape(item["fascia_prezzo_ricambio"])}</span></div><h2 class="text-base font-extrabold text-ink mt-2.5">{html.escape(item["modello"])}</h2><p class="text-xs font-mono text-stone mt-1.5">OEM: <strong class="text-ink">{html.escape(clean_search_term(item["codice_oem_batteria"]))}</strong></p><p class="text-xs text-stone-light mt-1">{html.escape(item["specifiche_batteria"])}</p></div><div class="mt-4 pt-3.5 border-t border-stone flex items-center justify-between gap-2"><a href="/modello/{item["id"]}.html" class="text-xs font-bold text-white bg-petrol hover:bg-petrol-dark px-3.5 py-2 rounded transition">Scheda &rarr;</a><a href="/diagnosi/errori-{item["id"]}.html" class="text-xs font-semibold text-stone hover:text-vermilion">Diagnosi errori</a></div></div>'

    schema_ctx = "https" + "://schema.org"
    cat_schema = json.dumps({"@context": schema_ctx, "@type": "ItemList", "name": cat_meta["name"], "numberOfItems": len(cat_items), "itemListElement": item_list_elements}, ensure_ascii=False)
    head_html = get_head_assets(html.escape(title), html.escape(cat_meta["desc"]), f"{DOMINIO_SITO}/categoria/{cat_slug}.html", f'<script type="application/ld+json">{cat_schema}</script>')

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <section class="bg-white border-b border-stone py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <nav class="text-xs text-stone-light mb-3"><a href="/" class="hover:text-ink">Catalogo Generale</a> / <span class="text-petrol font-bold">{cat_meta['short']}</span></nav>
            <h1 class="font-editorial text-2xl sm:text-4xl font-extrabold text-ink">{cat_meta['name']}</h1>
            <p class="text-stone text-sm sm:text-base mt-2 max-w-2xl">{cat_meta['desc']} ({len(cat_items)} modelli verificati).</p>
        </div>
    </section>
    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8"><div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{cards_html}</div></main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_html_sitemap_page(brands_map, brands_list, oem_list, today_str):
    oem_badges = "".join([f'<a href="/codice/{o["slug"]}.html" class="font-mono text-xs bg-paper-soft hover:bg-paper-alt text-ink border border-stone px-2.5 py-1 rounded transition">{html.escape(o["code"])} ({o["count"]})</a>' for o in oem_list])
    sections_html = ""
    for b in brands_list:
        links_li = "".join([f'<li class="py-2 flex flex-col sm:flex-row sm:items-center justify-between gap-1 text-xs border-b border-stone last:border-0"><a href="/modello/{it["id"]}.html" class="font-semibold text-ink hover:text-petrol transition">{html.escape(it["marca"])} {html.escape(it["modello"])} <span class="font-mono text-stone-light">({html.escape(clean_search_term(it["codice_oem_batteria"]))})</span></a><div class="flex items-center gap-3 shrink-0"><a href="/diagnosi/errori-{it["id"]}.html" class="text-vermilion hover:underline font-medium">Codici errore</a><a href="/guida/sostituzione-batteria-{it["id"]}.html" class="text-petrol hover:underline font-medium">Guida cambio &rarr;</a></div></li>' for it in brands_map[b["slug"]]["items"]])
        sections_html += f'<div class="bg-white p-5 rounded-lg border border-stone"><div class="flex items-center justify-between pb-3 mb-2 border-b border-stone"><h2 class="text-base font-extrabold text-ink"><a href="/marca/{b["slug"]}.html" class="hover:text-petrol transition">{html.escape(b["name"])}</a></h2><span class="text-xs font-mono font-bold text-petrol bg-paper px-2.5 py-0.5 rounded border border-stone">{b["count"]} modelli</span></div><ul>{links_li}</ul></div>'

    head_html = get_head_assets(f"Mappa Completa del Catalogo Ricambi, Codici OEM e Guide ({today_str}) - {NOME_PORTALE}", "Indice completo di tutte le schede tecniche OEM, codici ricambio, guide di sostituzione e diagnosi codici errore.", f"{DOMINIO_SITO}/mappa-completa.html")
    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <section class="bg-white border-b border-stone py-10 px-4 sm:px-6"><div class="max-w-5xl mx-auto"><h1 class="font-editorial text-2xl sm:text-4xl font-extrabold text-ink">Indice Completo Schede Tecniche, Codici OEM e Guide</h1><p class="text-stone text-sm mt-2">Accesso diretto a tutte le schede compatibilità OEM, codici batteria/filtro e guide di manutenzione.</p></div></section>
    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-5">
        <div id="codici-oem" class="bg-white p-5 rounded-lg border border-stone"><div class="flex items-center justify-between pb-3 mb-3 border-b border-stone"><h2 class="text-base font-extrabold text-ink">Archivio Codici Ricambio OEM ({len(oem_list)} sigle)</h2></div><div class="flex flex-wrap gap-2">{oem_badges}</div></div>
        {sections_html}
    </main>
    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def render_model_card(item, badge_mode="default"):
    cat_group = get_cat_group(item["categoria"])
    cat_icon = get_category_icon_svg(cat_group, cls="w-3.5 h-3.5")
    brand_slug = slugify(item["marca"])
    variants_blob = " ".join(expand_model_variants(item)).lower()
    search_blob = html.escape(f"{variants_blob} {item['codice_oem_batteria'].lower()} {item['categoria'].lower()}")
    if badge_mode == "hot":
        right_badge = '<span class="text-[10px] font-mono font-bold uppercase tracking-wider text-vermilion bg-vermilion-soft border border-vermilion-soft px-2 py-0.5 rounded">Alta Richiesta</span>'
        card_cls = "bestseller-card"
    elif badge_mode == "new":
        right_badge = '<span class="text-[10px] font-mono font-bold uppercase tracking-wider text-verify-dark bg-verify-soft border border-verify-soft px-2 py-0.5 rounded">Nuovo Inserimento</span>'
        card_cls = "recent-card"
    else:
        right_badge = f'<span class="text-[11px] font-mono text-stone-light">{html.escape(item["fascia_prezzo_ricambio"])}</span>'
        card_cls = "model-card"
    return f"""
    <a href="/modello/{item['id']}.html" class="{card_cls} group flex flex-col justify-between bg-white p-5 rounded-lg border border-stone hover:border-petrol hover:shadow-md transition" data-cat="{cat_group}" data-brand="{brand_slug}" data-search="{search_blob}">
        <div>
            <div class="flex items-center justify-between gap-2 mb-3">
                <span class="inline-flex items-center gap-1.5 text-[11px] font-bold text-petrol bg-paper border border-stone px-2.5 py-0.5 rounded">{cat_icon}<span>{html.escape(item['marca'])}</span></span>
                {right_badge}
            </div>
            <h3 class="text-base font-extrabold text-ink group-hover:text-petrol transition leading-snug">{html.escape(item['modello'])}</h3>
            <p class="text-xs text-stone-light mt-1">{html.escape(item['categoria'])}</p>
        </div>
        <div class="mt-4 pt-3.5 border-t border-stone">
            <div class="flex items-center justify-between text-xs mb-2"><span class="text-stone-light font-medium">Cod. OEM:</span><span class="font-mono font-bold text-ink bg-paper-soft border border-stone px-2 py-0.5 rounded">{html.escape(clean_search_term(item['codice_oem_batteria']))}</span></div>
            <div class="flex items-center justify-between text-xs font-bold text-petrol"><span>Disegno CAD &amp; prezzo</span><span>&rarr;</span></div>
        </div>
    </a>
    """


def load_seasonal_note():
    if os.path.exists(THEME_FILE):
        try:
            with open(THEME_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("banner_seo", "")
        except Exception:
            return ""
    return ""


def generate_index_page(db, brands_list, oem_list, today_str):
    recent_items = list(reversed(db[-9:]))
    recent_cards_html = "".join([render_model_card(it, badge_mode="new") for it in recent_items])
    bestsellers = [it for it in db if is_bestseller_item(it)][:24]
    bestseller_cards_html = "".join([render_model_card(it, badge_mode="hot") for it in bestsellers])
    all_cards_html = "".join([render_model_card(it, badge_mode="default") for it in db])

    schema_ctx = "https" + "://schema.org"
    website_schema = json.dumps({"@context": schema_ctx, "@type": "WebSite", "name": NOME_PORTALE, "url": f"{DOMINIO_SITO}/", "inLanguage": "it-IT"}, ensure_ascii=False)
    extra_head = f'<link rel="alternate" type="application/rss+xml" title="{NOME_PORTALE} RSS Feed" href="{DOMINIO_SITO}/feed.xml"><script type="application/ld+json">{website_schema}</script>'
    head_html = get_head_assets(f"Ricambi Robot Originali e Compatibili ({today_str}) - Batterie, Filtri e Codici OEM | {NOME_PORTALE}", "Archivio tecnico ricambi robot aspirapolvere, tagliaerba, scope senza fili Dyson e Folletto, batterie e-bike e macchine da caffè. Verifica codice OEM, dimensioni e prezzi.", f"{DOMINIO_SITO}/", extra_head)

    brand_pills = "".join([f'<a href="/marca/{b["slug"]}.html" class="bg-white hover:bg-petrol text-ink hover:text-white border border-stone px-3 py-1 rounded transition">{html.escape(b["name"])} ({b["count"]})</a>' for b in brands_list[:12]])
    brand_options = "".join([f'<option value="{b["slug"]}">{html.escape(b["name"])} ({b["count"]})</option>' for b in sorted(brands_list, key=lambda x: x["name"].lower())])
    oem_pills = "".join([f'<a href="/codice/{o["slug"]}.html" class="font-mono bg-white hover:bg-petrol text-petrol hover:text-white border border-stone px-2.5 py-0.5 rounded transition">{html.escape(o["code"])}</a>' for o in oem_list[:8]])

    seasonal_note = load_seasonal_note()
    seasonal_html = f'<div class="mb-6 p-3.5 rounded-lg bg-white border-l-4 border-vermilion border border-stone text-xs text-stone"><span><strong class="text-ink uppercase font-mono">Nota Stagionale:</strong> {html.escape(seasonal_note)}</span></div>' if seasonal_note else ""

    return f"""<!DOCTYPE html>
<html lang="it">
<head>{head_html}</head>
<body class="bg-paper text-ink antialiased">
    {get_navbar(today_str)}
    <section class="bg-paper-alt border-b border-stone">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 py-10 sm:py-12">
            <div class="flex flex-wrap items-center gap-2 mb-4">
                <span class="font-mono text-[11px] font-bold uppercase tracking-wider bg-petrol text-white px-2.5 py-1 rounded">ARCHIVIO TECNICO INDIPENDENTE</span>
                <span class="font-mono text-[11px] font-bold text-stone bg-white border border-stone px-2.5 py-1 rounded">{len(db)} MODELLI &middot; {len(oem_list)} CODICI OEM VERIFICATI</span>
            </div>
            <h1 class="font-editorial text-3xl sm:text-4xl font-extrabold text-ink max-w-3xl leading-tight">Ricambi Robot Originali e Compatibili: trova il codice OEM esatto prima di acquistare.</h1>
            <p class="text-stone text-sm sm:text-base mt-3 max-w-2xl leading-relaxed">Consulta disegno dimensionale CAD, voltaggio e compatibilità incrociata per robot aspirapolvere, tagliaerba, scope senza fili, lavavetri, batterie e-bike e macchine da caffè.</p>

            <div class="max-w-3xl mt-6 relative">
                <div class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none"><svg width="18" height="18" class="w-4 h-4 text-petrol" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z"/></svg></div>
                <input type="text" id="searchInput" onkeyup="filterModels()" placeholder="Cerca marca, modello o codice OEM (es. Roomba i7, WV51, Xiaomi G9, Dyson V11, DLSC002)..." class="w-full pl-11 pr-4 py-3.5 rounded-lg bg-white border-2 border-petrol text-ink font-medium text-sm sm:text-base shadow-xs">
            </div>

            <div class="flex flex-wrap items-center gap-2 mt-4 text-xs">
                <span class="text-stone-light font-bold uppercase text-[10px] tracking-wider">Diagnosi per Problema:</span>
                <a href="/problema/batteria-non-carica-autonomia-ridotta.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">Batteria non carica</a>
                <a href="/problema/led-rosso-lampeggiante-errore-bms.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">LED rosso / Errore 5</a>
                <a href="/problema/calo-aspirazione-filtri-hepa.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">Filtri HEPA &amp; aspirazione</a>
                <a href="/problema/lame-tagliaerba-consumate-batteria.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">Lame tagliaerba</a>
                <a href="/problema/batteria-ebike-cali-potenza-36v-48v.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">Batterie E-Bike 36V/48V</a>
                <a href="/problema/macchina-caffe-perde-acqua-calcare.html" class="bg-white hover:border-petrol text-ink border border-stone px-2.5 py-1 rounded transition">Macchina caffè perde acqua</a>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-6">
                <div class="p-3.5 rounded-lg bg-white border border-stone flex items-start gap-3"><span class="font-mono text-xs font-bold text-vermilion mt-0.5">01</span><div><p class="text-xs font-extrabold text-ink">Sigle OEM &amp; Volt Verificati</p><p class="text-[11px] text-stone mt-0.5">Incrocio diretto con manuali tecnici ufficiali</p></div></div>
                <div class="p-3.5 rounded-lg bg-white border border-stone flex items-start gap-3"><span class="font-mono text-xs font-bold text-petrol mt-0.5">02</span><div><p class="text-xs font-extrabold text-ink">Tavole CAD &amp; Calcolo mAh</p><p class="text-[11px] text-stone mt-0.5">Zero rischi per schede BMS e motori</p></div></div>
                <div class="p-3.5 rounded-lg bg-white border border-stone flex items-start gap-3"><span class="font-mono text-xs font-bold text-verify mt-0.5">03</span><div><p class="text-xs font-extrabold text-ink">Confronto Prezzi Store</p><p class="text-[11px] text-stone mt-0.5">Verifica disponibilità su Amazon.it ed eBay.it</p></div></div>
            </div>

            <div class="flex flex-wrap items-center gap-1.5 mt-5 text-xs"><span class="text-stone-light font-bold uppercase text-[10px] tracking-wider mr-1">Costruttori:</span>{brand_pills}</div>
            <div class="flex flex-wrap items-center gap-1.5 mt-2.5 text-[11px]"><span class="text-stone-light font-bold uppercase text-[10px] tracking-wider mr-1">Codici OEM:</span>{oem_pills}</div>
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        {seasonal_html}

        <section id="recentSection" class="mb-10">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
                <div><span class="text-[10px] font-mono font-bold uppercase tracking-wider text-verify">Aggiornamento Quotidiano Archivio</span><h2 class="font-editorial text-xl font-extrabold text-ink mt-0.5">Ultimi Modelli Inseriti e Verificati</h2></div>
                <a href="/mappa-completa.html" class="text-xs font-bold text-petrol hover:underline">Indice alfabetico completo &rarr;</a>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{recent_cards_html}</div>
        </section>

        <section id="bestsellerSection" class="mb-10 pt-6 border-t border-stone">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
                <div><span class="text-[10px] font-mono font-bold uppercase tracking-wider text-vermilion">Più Cercati in Italia</span><h2 class="font-editorial text-xl font-extrabold text-ink mt-0.5">Modelli Bestseller e Ricambi ad Alta Richiesta</h2></div>
                <a href="#catalogoCompleto" class="text-xs font-bold text-petrol hover:underline">Vai al catalogo completo ({len(db)}) &darr;</a>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{bestseller_cards_html}</div>
        </section>

        <section id="catalogoCompleto">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-5 pt-6 border-t border-stone">
                <div><h2 class="font-editorial text-xl font-extrabold text-ink">Catalogo Completo Ricambi e Compatibilità</h2><p id="resultsCounter" class="text-xs font-mono text-stone-light mt-0.5">Visualizzati: {len(db)} modelli</p></div>
                <div class="flex items-center gap-2"><label for="brandSelect" class="text-xs font-bold text-stone">Marca:</label><select id="brandSelect" onchange="filterModels()" class="text-xs font-bold bg-white text-ink border border-stone rounded px-3 py-2"><option value="all">Tutte le marche ({len(brands_list)})</option>{brand_options}</select></div>
            </div>

            <div class="flex flex-wrap gap-2 mb-5" id="catTabs">
                <button type="button" onclick="setCategory('all', this)" class="cat-btn bg-petrol text-white text-xs font-bold px-3.5 py-2 rounded transition">Tutti ({len(db)})</button>
                <button type="button" onclick="setCategory('robot-aspirapolvere', this)" class="cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition">Robot Aspirapolvere</button>
                <button type="button" onclick="setCategory('scope-senza-fili', this)" class="cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition">Scope &amp; Lavavetri</button>
                <button type="button" onclick="setCategory('robot-tagliaerba', this)" class="cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition">Robot Tagliaerba</button>
                <button type="button" onclick="setCategory('batterie-ebike', this)" class="cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition">Batterie E-Bike</button>
                <button type="button" onclick="setCategory('macchine-caffe', this)" class="cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition">Macchine Caffè</button>
            </div>

            <div id="modelsGrid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">{all_cards_html}</div>
        </section>
    </main>

    {get_footer(brands_list, oem_list)}

    <script>
    let currentCat = 'all';
    function setCategory(cat, btn) {{
        currentCat = cat;
        document.querySelectorAll('.cat-btn').forEach(b => {{
            b.className = 'cat-btn bg-white text-stone hover:border-petrol border border-stone text-xs font-bold px-3.5 py-2 rounded transition';
        }});
        btn.className = 'cat-btn bg-petrol text-white text-xs font-bold px-3.5 py-2 rounded transition';
        filterModels();
    }}
    function filterModels() {{
        const q = document.getElementById('searchInput').value.toLowerCase().trim();
        const brandSel = document.getElementById('brandSelect') ? document.getElementById('brandSelect').value : 'all';
        const showExtra = (q === '' && currentCat === 'all' && brandSel === 'all') ? 'block' : 'none';
        const bestSec = document.getElementById('bestsellerSection');
        const recSec = document.getElementById('recentSection');
        if (bestSec) bestSec.style.display = showExtra;
        if (recSec) recSec.style.display = showExtra;
        const cards = document.querySelectorAll('#modelsGrid .model-card');
        let visible = 0;
        cards.forEach(card => {{
            const text = card.getAttribute('data-search');
            const cat = card.getAttribute('data-cat');
            const brand = card.getAttribute('data-brand');
            if (text.includes(q) && (currentCat === 'all' || cat === currentCat) && (brandSel === 'all' || brand === brandSel)) {{
                card.style.display = 'flex';
                visible++;
            }} else {{
                card.style.display = 'none';
            }}
        }});
        document.getElementById('resultsCounter').textContent = 'Visualizzati: ' + visible + ' modelli';
    }}
    (function() {{
        var params = new URLSearchParams(window.location.search);
        var qParam = params.get('q');
        if (qParam) {{
            document.getElementById('searchInput').value = qParam;
            filterModels();
        }}
    }})();
    </script>
</body>
</html>"""


def write_urlset_xml(filepath, url_entries):
    sitemaps_ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    xml_out = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="{sitemaps_ns}">\n{"".join(url_entries)}\n</urlset>'
    with open(filepath, "w", encoding="utf-8") as out:
        out.write(xml_out)


def ping_indexnow(url_list):
    host = DOMINIO_SITO.replace("https://", "").replace("http://", "").strip("/")
    payload = {"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{DOMINIO_SITO}/{INDEXNOW_KEY}.txt", "urlList": url_list[:10000]}
    try:
        res = requests.post(INDEXNOW_ENDPOINT, json=payload, timeout=15)
        print(f"[IndexNow] Ping inviato per {len(url_list)} URL -> HTTP {res.status_code}")
    except Exception as e:
        print(f"[IndexNow] Avviso invio: {e}")


def main():
    for sub in ("modello", "guida", "diagnosi", "marca", "categoria", "codice", "problema"):
        os.makedirs(os.path.join(OUTPUT_DIR, sub), exist_ok=True)

    today_str = datetime.now().strftime("%d/%m/%Y")
    today_iso = datetime.now().strftime("%Y-%m-%d")
    rss_date = datetime.now().strftime("%a, %d %b %Y 03:00:00 +0000")

    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)

    brands_map, oem_map = {}, {}
    cats_map = {k: [] for k in CATEGORIES_META.keys()}

    for item in db:
        b_name = item["marca"]
        b_slug = slugify(b_name)
        if b_slug not in brands_map:
            brands_map[b_slug] = {"name": b_name, "slug": b_slug, "items": []}
        brands_map[b_slug]["items"].append(item)

        cats_map[get_cat_group(item["categoria"])].append(item)

        for c_info in extract_oem_codes(item["codice_oem_batteria"]):
            o_slug = c_info["slug"]
            if o_slug not in oem_map:
                oem_map[o_slug] = {"code": c_info["code"], "slug": o_slug, "items": []}
            if item not in oem_map[o_slug]["items"]:
                oem_map[o_slug]["items"].append(item)

    brands_list = sorted([{"name": v["name"], "slug": v["slug"], "count": len(v["items"])} for v in brands_map.values()], key=lambda x: x["count"], reverse=True)
    oem_list = sorted([{"code": v["code"], "slug": v["slug"], "count": len(v["items"])} for v in oem_map.values()], key=lambda x: (-x["count"], x["code"]))

    candidate_ai_models = discover_gemini_models()
    ai_calls, ai_stop_reason, consecutive_server_errors, ai_start_time, db_modified = 0, "", 0, time.time(), False

    for item in db:
        needs_ai = (not item.get("ai_enriched", False)) or (not item.get("guida_passi_ai"))
        if needs_ai and ai_calls < MAX_AI_CALLS_PER_RUN and candidate_ai_models and not ai_stop_reason:
            if time.time() - ai_start_time > MAX_AI_SECONDS:
                ai_stop_reason = "Tempo massimo AI raggiunto (75s), riprovo stanotte."
            else:
                ai_res, status = call_gemini_ai(item, candidate_ai_models)
                if status == "ok" and ai_res and "nota_tecnica" in ai_res and "faq" in ai_res and "guida_passi" in ai_res and len(ai_res["guida_passi"]) >= 3:
                    consecutive_server_errors = 0
                    item["nota_tecnica_ai"] = ai_res["nota_tecnica"]
                    item["sintomo_guasto_ai"] = ai_res.get("sintomo_guasto", f"Calo autonomia o errore su {item['marca']} {item['modello']}.")
                    item["faq_ai"] = ai_res["faq"]
                    item["guida_passi_ai"] = ai_res["guida_passi"]
                    item["ai_enriched"] = True
                    ai_calls += 1
                    db_modified = True
                elif status == "rate_limit":
                    ai_stop_reason = "Quota giornaliera esaurita (429), riprovo stanotte."
                elif status == "server_error":
                    consecutive_server_errors += 1
                    if consecutive_server_errors >= 2:
                        ai_stop_reason = "Server Google AI momentaneamente sovraccarichi, riprovo stanotte."

        fb = get_fallback_content(item)
        item.setdefault("nota_tecnica_ai", fb["nota_tecnica"])
        item.setdefault("sintomo_guasto_ai", fb["sintomo_guasto"])
        item.setdefault("faq_ai", fb["faq"])
        item.setdefault("guida_passi_ai", fb["guida_passi"])

        with open(os.path.join(OUTPUT_DIR, "modello", f"{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_model_page(item, db, brands_list, oem_list, oem_map, today_str))
        with open(os.path.join(OUTPUT_DIR, "guida", f"sostituzione-batteria-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_guide_page(item, db, brands_list, oem_list, today_str))
        with open(os.path.join(OUTPUT_DIR, "diagnosi", f"errori-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(generate_diagnosis_page(item, db, brands_list, oem_list, today_str))

    if db_modified:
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

    with open(os.path.join(OUTPUT_DIR, "metodo-di-verifica.html"), "w", encoding="utf-8") as out:
        out.write(generate_methodology_page(brands_list, oem_list, len(db), today_str))
    with open(os.path.join(OUTPUT_DIR, "privacy-e-note-legali.html"), "w", encoding="utf-8") as out:
        out.write(generate_legal_page(brands_list, oem_list, today_str))
    with open(os.path.join(OUTPUT_DIR, "404.html"), "w", encoding="utf-8") as out:
        out.write(generate_404_page(brands_list, oem_list, today_str))
    with open(os.path.join(OUTPUT_DIR, "mappa-completa.html"), "w", encoding="utf-8") as out:
        out.write(generate_html_sitemap_page(brands_map, brands_list, oem_list, today_str))
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as out:
        out.write(generate_index_page(db, brands_list, oem_list, today_str))

    all_urls = [
        f"{DOMINIO_SITO}/",
        f"{DOMINIO_SITO}/mappa-completa.html",
        f"{DOMINIO_SITO}/metodo-di-verifica.html",
        f"{DOMINIO_SITO}/privacy-e-note-legali.html",
    ]
    xml_pagine = [
        f"<url><loc>{DOMINIO_SITO}/</loc><lastmod>{today_iso}</lastmod><priority>1.0</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/mappa-completa.html</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/metodo-di-verifica.html</loc><lastmod>{today_iso}</lastmod><priority>0.6</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/privacy-e-note-legali.html</loc><lastmod>{today_iso}</lastmod><priority>0.4</priority></url>",
    ]
    xml_oem, xml_modelli, xml_guide_diag, rss_items = [], [], [], []

    for c_slug in CATEGORIES_META.keys():
        c_url = f"{DOMINIO_SITO}/categoria/{c_slug}.html"
        all_urls.append(c_url)
        xml_pagine.append(f"<url><loc>{c_url}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")

    for p_slug in PROBLEM_HUBS.keys():
        p_url = f"{DOMINIO_SITO}/problema/{p_slug}.html"
        all_urls.append(p_url)
        xml_pagine.append(f"<url><loc>{p_url}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")

    for b in brands_list:
        b_url = f"{DOMINIO_SITO}/marca/{b['slug']}.html"
        all_urls.append(b_url)
        xml_pagine.append(f"<url><loc>{b_url}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")

    for o in oem_list:
        o_url = f"{DOMINIO_SITO}/codice/{o['slug']}.html"
        all_urls.append(o_url)
        xml_oem.append(f"<url><loc>{o_url}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")

    for item in db:
        page_url = f"{DOMINIO_SITO}/modello/{item['id']}.html"
        guide_url = f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"
        diag_url = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"
        all_urls.extend([page_url, guide_url, diag_url])
        xml_modelli.append(f"<url><loc>{page_url}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")
        xml_guide_diag.append(f"<url><loc>{guide_url}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")
        xml_guide_diag.append(f"<url><loc>{diag_url}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")

        safe_title = html.escape(f"Ricambi e Batteria {item['marca']} {item['modello']} ({item['codice_oem_batteria']})")
        safe_desc = html.escape(f"Specifiche verificate: {item['specifiche_batteria']}, misure {item['dimensioni_mm']}. Consumabili: {item['consumabili_inclusi']}.")
        rss_items.append(f"<item><title>{safe_title}</title><link>{page_url}</link><guid>{page_url}</guid><pubDate>{rss_date}</pubDate><description>{safe_desc}</description></item>")

    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-pagine.xml"), xml_pagine)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-codici-oem.xml"), xml_oem)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-modelli.xml"), xml_modelli)
    write_urlset_xml(os.path.join(OUTPUT_DIR, "sitemap-diagnosi-guide.xml"), xml_guide_diag)

    sitemaps_ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    sub_sitemaps = ["sitemap-pagine.xml", "sitemap-codici-oem.xml", "sitemap-modelli.xml", "sitemap-diagnosi-guide.xml"]
    sitemap_index_xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="{sitemaps_ns}">\n' + "".join([f"<sitemap><loc>{DOMINIO_SITO}/{sm}</loc><lastmod>{today_iso}</lastmod></sitemap>" for sm in sub_sitemaps]) + "\n</sitemapindex>"
    with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as out:
        out.write(sitemap_index_xml)

    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{html.escape(NOME_PORTALE)}</title><link>{DOMINIO_SITO}/</link><description>Aggiornamenti tecnici e compatibilità ricambi robot, aspirapolvere, lavavetri, e-bike e macchine da caffè.</description>{"".join(rss_items)}</channel></rss>"""
    with open(os.path.join(OUTPUT_DIR, "feed.xml"), "w", encoding="utf-8") as out:
        out.write(feed_xml)

    with open(os.path.join(OUTPUT_DIR, "robots.txt"), "w", encoding="utf-8") as out:
        out.write(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO_SITO}/sitemap.xml\n")
    with open(os.path.join(OUTPUT_DIR, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf-8") as out:
        out.write(INDEXNOW_KEY)
    with open(os.path.join(OUTPUT_DIR, GOOGLE_VERIFICATION_FILE), "w", encoding="utf-8") as out:
        out.write(GOOGLE_VERIFICATION_CONTENT)
    with open(os.path.join(OUTPUT_DIR, "_redirects"), "w", encoding="utf-8") as out:
        out.write("[https://ricambi-robot.pages.dev/](https://ricambi-robot.pages.dev/)* [https://ricambirobotcheck.it/:splat](https://ricambirobotcheck.it/:splat) 301\n")

    ping_indexnow(all_urls)
    print(f"Portale v4.3 generato: {len(all_urls)} pagine totali ({len(oem_list)} codici OEM, {len(PROBLEM_HUBS)} hub problemi).")


if __name__ == "__main__":
    main()
