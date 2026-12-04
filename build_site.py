import html
import json
import os
import re
import time
import urllib.parse
from datetime import datetime
import requests

# ==========================================
# CONFIGURAZIONE PORTALE (v3.4 SEO & UX PRO)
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

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

BESTSELLER_KEYWORDS = [
    "roomba i7", "roomba j7", "roomba j9", "roomba e5", "roomba 960", "roomba 692",
    "dreame l10s", "dreame l20", "dreame x40", "dreame d10", "dreame h12", "dreame h14",
    "roborock s7", "roborock s8", "roborock qrevo", "roborock q8", "roborock s5",
    "deebot t20", "deebot t30", "deebot x2", "xiaomi", "narwal freo",
    "dyson v8", "dyson v10", "dyson v11", "dyson v12", "dyson v15", "gen5detect",
    "folletto", "tineco floor one", "rowenta x-force",
    "worx landroid", "automower 305", "automower 315", "sileno", "indego", "parkside",
    "powertube 500", "powertube 625", "powerpack 500", "shimano", "hailong",
    "magnifica s", "magnifica evo", "dinamica", "lattego", "dedica"
]

CORE_CSS = r"""
*, *::before, *::after { box-sizing: border-box; }
html { line-height: 1.5; -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #f1f5f9;
  color: #1e293b;
  -webkit-font-smoothing: antialiased;
}
a { color: inherit; text-decoration: none; }
svg { display: inline-block; vertical-align: middle; flex-shrink: 0; }
table { border-collapse: collapse; width: 100%; }
button, input { font-family: inherit; }
button { cursor: pointer; border: none; }
h1, h2, h3, p, ul { margin: 0; }
ul { padding: 0; list-style: none; }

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
.max-w-5xl { max-width: 64rem; }
.mx-auto { margin-left: auto; margin-right: auto; }
.w-full { width: 100%; }
.w-1\/3 { width: 33.333333%; }
.w-1\/4 { width: 25%; }
.h-16 { height: 4rem; }
.w-2 { width: 0.5rem; }
.h-2 { height: 0.5rem; }
.w-3\.5 { width: 0.875rem; }
.h-3\.5 { height: 0.875rem; }
.w-4 { width: 1rem; }
.h-4 { height: 1rem; }
.w-5 { width: 1.25rem; }
.h-5 { height: 1.25rem; }
.w-6 { width: 1.5rem; }
.h-6 { height: 1.5rem; }
.w-7 { width: 1.75rem; }
.h-7 { height: 1.75rem; }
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
.pl-4 { padding-left: 1rem; }
.pl-6 { padding-left: 1.5rem; }
.pl-12 { padding-left: 3rem; }
.pr-5 { padding-right: 1.25rem; }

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

.font-mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace; }
.text-\[10px\] { font-size: 10px; line-height: 1.4; }
.text-\[11px\] { font-size: 11px; line-height: 1.4; }
.text-xs { font-size: 0.75rem; line-height: 1rem; }
.text-sm { font-size: 0.875rem; line-height: 1.25rem; }
.text-base { font-size: 1rem; line-height: 1.5rem; }
.text-lg { font-size: 1.125rem; line-height: 1.75rem; }
.text-2xl { font-size: 1.5rem; line-height: 2rem; }
.text-3xl { font-size: 1.875rem; line-height: 2.25rem; }
.font-medium { font-weight: 500; }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.font-extrabold { font-weight: 800; }
.uppercase { text-transform: uppercase; }
.tracking-tight { letter-spacing: -0.025em; }
.tracking-wider { letter-spacing: 0.05em; }
.tracking-widest { letter-spacing: 0.1em; }
.leading-none { line-height: 1; }
.leading-snug { line-height: 1.375; }
.leading-tight { line-height: 1.25; }
.leading-relaxed { line-height: 1.625; }
.text-left { text-align: left; }
.text-center { text-align: center; }
.truncate { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.break-words { overflow-wrap: break-word; }

.bg-white { background-color: #ffffff; }
.bg-slate-50 { background-color: #f8fafc; }
.bg-slate-50\/50 { background-color: rgba(248, 250, 252, 0.5); }
.bg-slate-100 { background-color: #f1f5f9; }
.bg-slate-100\/80 { background-color: rgba(241, 245, 249, 0.8); }
.bg-slate-800 { background-color: #1e293b; }
.bg-slate-800\/80 { background-color: rgba(30, 41, 59, 0.8); }
.bg-slate-800\/90 { background-color: rgba(30, 41, 59, 0.9); }
.bg-slate-900 { background-color: #0f172a; }
.bg-slate-900\/80 { background-color: rgba(15, 23, 42, 0.8); }
.bg-slate-950 { background-color: #020617; }
.bg-slate-950\/95 { background-color: rgba(2, 6, 23, 0.95); }
.bg-gradient-to-br.from-emerald-400.to-teal-600 { background: linear-gradient(135deg, #34d399, #0d9488); }
.bg-gradient-to-r.from-slate-900.via-slate-900.to-slate-800 { background: linear-gradient(90deg, #0f172a, #0f172a, #1e293b); }
.bg-emerald-50 { background-color: #ecfdf5; }
.bg-emerald-50\/40 { background-color: rgba(236, 253, 245, 0.4); }
.bg-emerald-50\/70 { background-color: rgba(236, 253, 245, 0.7); }
.bg-emerald-100 { background-color: #d1fae5; }
.bg-emerald-400 { background-color: #34d399; }
.bg-emerald-500 { background-color: #10b981; }
.bg-emerald-500\/10 { background-color: rgba(16, 185, 129, 0.1); }
.bg-emerald-500\/15 { background-color: rgba(16, 185, 129, 0.15); }
.bg-emerald-600 { background-color: #059669; }
.bg-teal-50 { background-color: #f0fdfa; }
.bg-sky-50 { background-color: #f0f9ff; }
.bg-indigo-50 { background-color: #eef2ff; }
.bg-amber-50 { background-color: #fffbeb; }
.bg-amber-50\/70 { background-color: rgba(255, 251, 235, 0.7); }
.bg-amber-100 { background-color: #fef3c7; }
.bg-amber-400 { background-color: #fbbf24; }
.bg-amber-500\/20 { background-color: rgba(245, 158, 11, 0.2); }
.bg-amber-950 { background-color: #451a03; }
.bg-red-50 { background-color: #fef2f2; }
.bg-red-50\/40 { background-color: rgba(254, 242, 242, 0.4); }
.bg-red-100 { background-color: #fee2e2; }
.bg-red-500\/20 { background-color: rgba(239, 68, 68, 0.2); }
.bg-blue-600 { background-color: #2563eb; }

.text-white { color: #ffffff; }
.text-slate-200 { color: #e2e8f0; }
.text-slate-300 { color: #cbd5e1; }
.text-slate-400 { color: #94a3b8; }
.text-slate-500 { color: #64748b; }
.text-slate-600 { color: #475569; }
.text-slate-700 { color: #334155; }
.text-slate-800 { color: #1e293b; }
.text-slate-900 { color: #0f172a; }
.text-slate-950 { color: #020617; }
.text-emerald-300 { color: #6ee7b7; }
.text-emerald-400 { color: #34d399; }
.text-emerald-600 { color: #059669; }
.text-emerald-700 { color: #047857; }
.text-emerald-800 { color: #065f46; }
.text-emerald-900 { color: #064e3b; }
.text-emerald-950 { color: #022c22; }
.text-teal-700 { color: #0f766e; }
.text-sky-400 { color: #38bdf8; }
.text-sky-700 { color: #0369a1; }
.text-indigo-700 { color: #4338ca; }
.text-amber-300 { color: #fcd34d; }
.text-amber-400 { color: #fbbf24; }
.text-amber-700 { color: #b45309; }
.text-amber-800 { color: #92400e; }
.text-amber-950 { color: #451a03; }
.text-red-300 { color: #fca5a5; }
.text-red-700 { color: #b91c1c; }
.text-red-800 { color: #991b1b; }

.border { border-width: 1px; border-style: solid; }
.border-2 { border-width: 2px; border-style: solid; }
.border-t { border-top-width: 1px; border-top-style: solid; }
.border-b { border-bottom-width: 1px; border-bottom-style: solid; }
.border-slate-100 { border-color: #f1f5f9; }
.border-slate-200 { border-color: #e2e8f0; }
.border-slate-200\/80 { border-color: rgba(226, 232, 240, 0.8); }
.border-slate-200\/90 { border-color: rgba(226, 232, 240, 0.9); }
.border-slate-700 { border-color: #334155; }
.border-slate-800 { border-color: #1e293b; }
.border-slate-800\/80 { border-color: rgba(30, 41, 59, 0.8); }
.border-emerald-200 { border-color: #a7f3d0; }
.border-emerald-200\/70 { border-color: rgba(167, 243, 208, 0.7); }
.border-emerald-300 { border-color: #6ee7b7; }
.border-emerald-500 { border-color: #10b981; }
.border-emerald-500\/25 { border-color: rgba(16, 185, 129, 0.25); }
.border-emerald-500\/30 { border-color: rgba(16, 185, 129, 0.3); }
.border-teal-200 { border-color: #99f6e4; }
.border-sky-200 { border-color: #bae6fd; }
.border-indigo-200 { border-color: #c7d2fe; }
.border-amber-200 { border-color: #fde68a; }
.border-amber-200\/80 { border-color: rgba(253, 230, 138, 0.8); }
.border-amber-300 { border-color: #fcd34d; }
.border-amber-400\/30 { border-color: rgba(251, 191, 36, 0.3); }
.border-red-200 { border-color: #fecaca; }
.border-red-400\/30 { border-color: rgba(248, 113, 113, 0.3); }

.rounded { border-radius: 0.25rem; }
.rounded-lg { border-radius: 0.5rem; }
.rounded-xl { border-radius: 0.75rem; }
.rounded-2xl { border-radius: 1rem; }
.rounded-full { border-radius: 9999px; }

.shadow { box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12); }
.shadow-sm { box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06); }
.shadow-md { box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.shadow-lg { box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.12); }
.shadow-xl { box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.18); }
.shadow-2xl { box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.35); }
.shadow-inner { box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.25); }
.backdrop-blur-md { backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
.transition, .transition-all { transition: all 0.15s ease; }

.divide-y > :not([hidden]) ~ :not([hidden]) { border-top: 1px solid #e2e8f0; }
.last\:border-0:last-child { border-width: 0; }
input:focus { outline: none; box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.45); }

.hover\:bg-slate-50:hover { background-color: #f8fafc; }
.hover\:bg-slate-200:hover { background-color: #e2e8f0; }
.hover\:bg-slate-700:hover { background-color: #334155; }
.hover\:bg-slate-900:hover { background-color: #0f172a; }
.hover\:bg-emerald-50:hover { background-color: #ecfdf5; }
.hover\:bg-emerald-600:hover { background-color: #059669; }
.hover\:bg-emerald-700:hover { background-color: #047857; }
.hover\:bg-amber-100:hover { background-color: #fef3c7; }
.hover\:bg-amber-500:hover { background-color: #f59e0b; }
.hover\:bg-blue-700:hover { background-color: #1d4ed8; }
.hover\:text-white:hover { color: #ffffff; }
.hover\:text-slate-900:hover { color: #0f172a; }
.hover\:text-emerald-300:hover { color: #6ee7b7; }
.hover\:text-emerald-400:hover { color: #34d399; }
.hover\:text-emerald-700:hover { color: #047857; }
.hover\:text-emerald-800:hover { color: #065f46; }
.hover\:border-emerald-500:hover { border-color: #10b981; }
.hover\:shadow-md:hover { box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
.hover\:shadow-lg:hover { box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); }
.hover\:-translate-y-0\.5:hover { transform: translateY(-2px); }
.hover\:underline:hover { text-decoration: underline; }
.group:hover .group-hover\:text-emerald-700 { color: #047857; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.45; }
}
.animate-pulse { animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite; }

@media (min-width: 640px) {
  .sm\:inline-block { display: inline-block; }
  .sm\:hidden { display: none; }
  .sm\:flex-row { flex-direction: row; }
  .sm\:items-center { align-items: center; }
  .sm\:grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .sm\:grid-cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .sm\:gap-3 { gap: 0.75rem; }
  .sm\:px-6 { padding-left: 1.5rem; padding-right: 1.5rem; }
  .sm\:p-8 { padding: 2rem; }
  .sm\:py-16 { padding-top: 4rem; padding-bottom: 4rem; }
  .sm\:pb-0 { padding-bottom: 0; }
  .sm\:text-base { font-size: 1rem; line-height: 1.5rem; }
  .sm\:text-lg { font-size: 1.125rem; line-height: 1.75rem; }
  .sm\:text-3xl { font-size: 1.875rem; line-height: 2.25rem; }
  .sm\:text-4xl { font-size: 2.25rem; line-height: 2.5rem; }
  .sm\:text-5xl { font-size: 3rem; line-height: 1.15; }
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
        btn.innerHTML = '&#10003; Copiato';
        btn.classList.add('bg-emerald-600', 'text-white');
        setTimeout(function() {
            btn.innerHTML = orig;
            btn.classList.remove('bg-emerald-600', 'text-white');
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
</script>
"""


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def clean_search_term(text):
    """Pulisce barre e parentesi per evitare ricerche a zero risultati su Amazon ed eBay."""
    return text.split("/")[0].split("(")[0].strip()


def extract_oem_codes(oem_str):
    """Estrae i codici ricambio OEM reali escludendo unità elettriche o note descrittive."""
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
    if "scopa" in cat_lower or "lavapavimenti" in cat_lower:
        return "scope-senza-fili"
    return "robot-aspirapolvere"


CATEGORIES_META = {
    "robot-aspirapolvere": {
        "name": "Ricambi Robot Aspirapolvere e Lavapavimenti Originali e Compatibili",
        "short": "Robot Aspirapolvere",
        "badge_cls": "bg-emerald-50 text-emerald-700 border-emerald-200",
        "desc": "Database tecnico di batterie OEM, filtri HEPA, panni rotanti e spazzole compatibili per robot aspirapolvere e lavapavimenti Roomba, Dreame, Roborock, Ecovacs e Xiaomi."
    },
    "scope-senza-fili": {
        "name": "Batterie e Ricambi Scope Elettriche Senza Fili",
        "short": "Scope Senza Fili",
        "badge_cls": "bg-sky-50 text-sky-700 border-sky-200",
        "desc": "Codici batteria originali e compatibili, filtri lavabili e rulli per scope elettriche senza fili Dyson, Folletto, Tineco, Rowenta e Samsung."
    },
    "robot-tagliaerba": {
        "name": "Batterie e Lame Robot Tagliaerba Automatici",
        "short": "Robot Tagliaerba",
        "badge_cls": "bg-teal-50 text-teal-700 border-teal-200",
        "desc": "Batterie al litio 18V/20V/25.9V e kit lame in titanio o acciaio inox compatibili per robot rasaerba Worx, Husqvarna, Gardena, Bosch e Parkside."
    },
    "batterie-ebike": {
        "name": "Batterie e Caricabatterie E-Bike 36V / 48V",
        "short": "Batterie E-Bike",
        "badge_cls": "bg-indigo-50 text-indigo-700 border-indigo-200",
        "desc": "Specifiche tecniche, attacchi telaio (PowerTube, Hailong, Silverfish, Portapacchi), voltaggio 36V/48V e caricabatterie compatibili per bici elettriche."
    },
    "macchine-caffe": {
        "name": "Ricambi Macchine da Caffè Automatiche e Manuali",
        "short": "Macchine Caffè",
        "badge_cls": "bg-amber-50 text-amber-800 border-amber-200",
        "desc": "Gruppi infusori, filtri anticalcare, guarnizioni O-ring in silicone e decalcificanti compatibili per macchine da caffè De'Longhi, Philips, Saeco, Gaggia e Krups."
    }
}


def get_serial_location_tip(cat_slug, marca_name):
    """Restituisce istruzioni reali su dove leggere la targhetta modello/OEM sul dispositivo."""
    marca_l = marca_name.lower()
    if cat_slug == "macchine-caffe":
        return (
            f"Apri lo sportello laterale di servizio (dietro il serbatoio dell'acqua) oppure guarda sotto la base di appoggio della tua macchina {marca_name}: "
            f"troverai l'etichetta argentata con la sigla esatta (es. ECAM, EP, RI, EA) e il codice del gruppo infusore o del filtro."
        )
    if cat_slug == "batterie-ebike":
        return (
            f"Controlla l'etichetta adesiva sul lato interno della batteria {marca_name} (visibile dopo aver sbloccato la serratura ed estratto il pacco dalla slitta): "
            f"riporta sempre tensione (36V o 48V), capacità in Ah/Wh e il codice OEM del produttore."
        )
    if cat_slug == "robot-tagliaerba":
        return (
            f"Capovolgi il robot tagliaerba {marca_name} dopo aver premuto STOP e portato l'interruttore su OFF: "
            f"la targhetta identificativa con matricola e codice batteria si trova sotto il telaio o all'interno dello sportello stagno della batteria."
        )
    if "dyson" in marca_l:
        return (
            "Guarda sotto l'impugnatura (alla base del pacco batteria) oppure dietro il contenitore trasparente della polvere: "
            "troverai sia il codice seriale SV (es. SV10, SV11, SV12, SV14) sia la sigla del pacco batteria e la presenza di viti o pulsante Click-in."
        )
    if cat_slug == "scope-senza-fili":
        return (
            f"Controlla la targhetta posta sul retro del corpo motore o sotto il vano batteria della scopa {marca_name}: "
            f"sono indicati il codice modello completo, i Volt nominali e la sigla della batteria estraibile."
        )
    return (
        f"Capovolgi il robot {marca_name} su un panno morbido e rimuovi il cassetto della polvere: "
        f"l'etichetta con il modello esatto, il numero di serie e il codice OEM della batteria è applicata sotto la scocca o nel vano batteria inferiore."
    )


def get_serial_finder_box(cat_slug, marca_name):
    tip = get_serial_location_tip(cat_slug, marca_name)
    return f"""<div class="mb-7 p-4 sm:p-5 rounded-xl bg-slate-50 border border-slate-200 flex items-start gap-3">
        <div class="w-8 h-8 shrink-0 rounded-lg bg-slate-900 text-emerald-400 font-mono font-bold text-xs flex items-center justify-center">
            ID
        </div>
        <div>
            <h3 class="text-xs font-extrabold uppercase tracking-wider text-slate-900">Dove Trovare la Targhetta e il Codice Modello ({html.escape(marca_name)})</h3>
            <p class="text-xs text-slate-600 mt-1 leading-relaxed">{html.escape(tip)}</p>
        </div>
    </div>"""


def get_category_icon_svg(cat_slug, cls="w-3.5 h-3.5"):
    if cat_slug == "batterie-ebike":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>'
    if cat_slug == "macchine-caffe":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M18 8h1a4 4 0 010 8h-1M2 8h16v9a4 4 0 01-4 4H6a4 4 0 01-4-4V8zm4-4v2m4-2v2m4-2v2"/></svg>'
    if cat_slug == "robot-tagliaerba":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>'
    if cat_slug == "scope-senza-fili":
        return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M9 3v18m0 0l-4-4m4 4l4-4M15 7h4"/></svg>'
    return f'<svg width="14" height="14" class="{cls}" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/></svg>'


def get_technical_blueprint_svg(item):
    cat_slug = get_cat_group(item["categoria"])
    marca_l = item["marca"].lower()
    oem_esc = html.escape(clean_search_term(item["codice_oem_batteria"]))
    dim_esc = html.escape(item["dimensioni_mm"])
    spec_esc = html.escape(item["specifiche_batteria"])
    volt_esc = html.escape(extract_voltage_label(item["specifiche_batteria"]))

    if cat_slug == "macchine-caffe":
        diagram_body = f"""
        <rect x="135" y="42" width="130" height="84" rx="10" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
        <circle cx="200" cy="84" r="24" fill="#020617" stroke="#fbbf24" stroke-width="2" stroke-dasharray="4 3"/>
        <circle cx="200" cy="84" r="14" fill="none" stroke="#38bdf8" stroke-width="1.5"/>
        <line x1="95" y1="84" x2="135" y2="84" stroke="#38bdf8" stroke-width="2"/>
        <polygon points="135,84 127,80 127,88" fill="#38bdf8"/>
        <line x1="265" y1="84" x2="305" y2="84" stroke="#34d399" stroke-width="2"/>
        <polygon points="305,84 297,80 297,88" fill="#34d399"/>
        <text x="64" y="80" fill="#38bdf8" font-family="monospace" font-size="9" font-weight="bold">INGRESSO H2O</text>
        <text x="64" y="92" fill="#94a3b8" font-family="monospace" font-size="8">Filtro Anticalcare</text>
        <text x="312" y="80" fill="#34d399" font-family="monospace" font-size="9" font-weight="bold">EROGAZIONE</text>
        <text x="312" y="92" fill="#94a3b8" font-family="monospace" font-size="8">Tenuta O-Ring</text>
        <text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Ingombro Gruppo / Ricambio: {dim_esc}</text>
        """
        subtitle = "SCHEMA IDRAULICO &amp; TENUTA GUARNIZIONI (230V AC)"
    elif cat_slug == "batterie-ebike":
        diagram_body = f"""
        <rect x="105" y="48" width="190" height="68" rx="8" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
        <rect x="295" y="64" width="18" height="36" rx="3" fill="#1e293b" stroke="#fbbf24" stroke-width="2"/>
        <line x1="301" y1="73" x2="309" y2="73" stroke="#ef4444" stroke-width="2.5"/>
        <line x1="301" y1="91" x2="309" y2="91" stroke="#38bdf8" stroke-width="2.5"/>
        <text x="200" y="78" text-anchor="middle" fill="#34d399" font-family="monospace" font-size="12" font-weight="bold">{volt_esc} LITHIUM BMS</text>
        <text x="200" y="96" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9">{oem_esc}</text>
        <text x="322" y="76" fill="#fca5a5" font-family="monospace" font-size="9" font-weight="bold">PIN + (Scarica)</text>
        <text x="322" y="94" fill="#7dd3fc" font-family="monospace" font-size="9" font-weight="bold">PIN - / BMS</text>
        <line x1="105" y1="130" x2="295" y2="130" stroke="#64748b" stroke-width="1.2"/>
        <line x1="105" y1="125" x2="105" y2="135" stroke="#64748b" stroke-width="1.2"/>
        <line x1="295" y1="125" x2="295" y2="135" stroke="#64748b" stroke-width="1.2"/>
        <text x="200" y="145" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Slitta / Telaio: {dim_esc}</text>
        """
        subtitle = "BLUEPRINT PACCO E-BIKE &amp; SLITTA CONTATTI"
    elif "dyson" in marca_l:
        is_clickin = "click" in (item["codice_oem_batteria"] + item["specifiche_batteria"]).lower()
        mount_txt = "ATTACCO CLICK-IN (Sgancio Rapido)" if is_clickin else "ATTACCO A VITI (Impugnatura)"
        diagram_body = f"""
        <path d="M135,44 L235,44 L250,76 L250,116 L135,116 Z" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
        <rect x="155" y="34" width="52" height="10" rx="2" fill="#1e293b" stroke="#fbbf24" stroke-width="1.8"/>
        <text x="192" y="76" text-anchor="middle" fill="#34d399" font-family="monospace" font-size="11" font-weight="bold">{volt_esc}</text>
        <text x="192" y="94" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9">{oem_esc}</text>
        <text x="262" y="52" fill="#fcd34d" font-family="monospace" font-size="9" font-weight="bold">{mount_txt}</text>
        <text x="262" y="70" fill="#94a3b8" font-family="monospace" font-size="8.5">Connettore 2 Poli + Termistore</text>
        <text x="200" y="142" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Ingombro Scocca: {dim_esc}</text>
        """
        subtitle = "SCHEMA ATTACCO IMPUGNATURA &amp; POLI DYSON"
    elif cat_slug == "robot-tagliaerba":
        diagram_body = f"""
        <rect x="115" y="45" width="150" height="72" rx="8" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
        <text x="190" y="78" text-anchor="middle" fill="#34d399" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} OUTDOOR</text>
        <text x="190" y="95" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9">{oem_esc}</text>
        <circle cx="322" cy="81" r="24" fill="#0f172a" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="5 3"/>
        <line x1="322" y1="53" x2="322" y2="63" stroke="#ef4444" stroke-width="2.5"/>
        <line x1="298" y1="95" x2="306" y2="90" stroke="#ef4444" stroke-width="2.5"/>
        <line x1="346" y1="95" x2="338" y2="90" stroke="#ef4444" stroke-width="2.5"/>
        <text x="322" y="118" text-anchor="middle" fill="#fcd34d" font-family="monospace" font-size="8.5">Disco 3 Lame</text>
        <text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Vano Stagnum: {dim_esc}</text>
        """
        subtitle = "BLUEPRINT VANO BATTERIA &amp; BILANCIAMENTO LAME"
    else:
        diagram_body = f"""
        <rect x="115" y="46" width="150" height="70" rx="8" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
        <line x1="265" y1="72" x2="295" y2="72" stroke="#ef4444" stroke-width="2.5"/>
        <line x1="265" y1="81" x2="295" y2="81" stroke="#fbbf24" stroke-width="2"/>
        <line x1="265" y1="90" x2="295" y2="90" stroke="#38bdf8" stroke-width="2.5"/>
        <rect x="295" y="65" width="18" height="32" rx="3" fill="#1e293b" stroke="#cbd5e1" stroke-width="1.8"/>
        <text x="190" y="78" text-anchor="middle" fill="#34d399" font-family="monospace" font-size="11" font-weight="bold">{volt_esc} LI-ION BMS</text>
        <text x="190" y="95" text-anchor="middle" fill="#cbd5e1" font-family="monospace" font-size="9">{oem_esc}</text>
        <text x="320" y="75" fill="#fca5a5" font-family="monospace" font-size="8.5">V+ Rosso</text>
        <text x="320" y="85" fill="#fcd34d" font-family="monospace" font-size="8.5">NTC/BMS</text>
        <text x="320" y="95" fill="#7dd3fc" font-family="monospace" font-size="8.5">GND Nero</text>
        <line x1="115" y1="128" x2="265" y2="128" stroke="#64748b" stroke-width="1.2"/>
        <line x1="115" y1="123" x2="115" y2="133" stroke="#64748b" stroke-width="1.2"/>
        <line x1="265" y1="123" x2="265" y2="133" stroke="#64748b" stroke-width="1.2"/>
        <text x="200" y="144" text-anchor="middle" fill="#e2e8f0" font-family="monospace" font-size="10">Quota Alloggiamento: {dim_esc}</text>
        """
        subtitle = "BLUEPRINT DIMENSIONALE &amp; CONNETTORE BMS"

    return f"""<div class="mb-7 rounded-2xl bg-slate-950 border border-slate-800 p-4 sm:p-5 text-white overflow-hidden">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
            <span class="text-[11px] font-mono font-bold uppercase tracking-wider text-emerald-400">{subtitle}</span>
            <span class="text-[11px] font-mono text-slate-400">{spec_esc}</span>
        </div>
        <svg viewBox="0 0 420 156" class="w-full" style="max-height:175px;" role="img" aria-label="Schema tecnico {html.escape(item['marca'])} {html.escape(item['modello'])}">
            <defs>
                <pattern id="cadGrid" width="20" height="20" patternUnits="userSpaceOnUse">
                    <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#1e293b" stroke-width="0.8"/>
                </pattern>
            </defs>
            <rect width="420" height="156" rx="8" fill="#020617"/>
            <rect width="420" height="156" rx="8" fill="url(#cadGrid)"/>
            {diagram_body}
        </svg>
    </div>"""


def get_interactive_checker_block(item):
    """Calcolatore compatibilità mAh con tasti rapidi e stima autonomia (o checklist 230V)."""
    if is_wired_device(item):
        return f"""<div class="mb-7 p-5 rounded-xl bg-slate-50 border border-slate-200">
            <div class="flex items-center justify-between gap-2 mb-3">
                <p class="text-xs font-extrabold uppercase tracking-wider text-slate-800">Checklist Sicurezza Intervento 230V AC</p>
                <span class="text-[11px] font-mono font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">Verifica Rapida</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs text-slate-700">
                <div class="p-3 bg-white rounded-lg border border-slate-200">
                    <strong class="text-slate-900 block mb-0.5">1. Spina scollegata</strong>
                    Operare sempre a dispositivo spento, scollegato dalla rete 230V e freddo.
                </div>
                <div class="p-3 bg-white rounded-lg border border-slate-200">
                    <strong class="text-slate-900 block mb-0.5">2. Sigla {html.escape(clean_search_term(item['codice_oem_batteria']))}</strong>
                    Controllare che flangia, guarnizioni O-ring e innesti combacino senza gioco.
                </div>
                <div class="p-3 bg-white rounded-lg border border-slate-200">
                    <strong class="text-slate-900 block mb-0.5">3. Tenuta &amp; Risciacquo</strong>
                    Eseguire un test a vuoto o ciclo di spurgo prima dell'uso ordinario.
                </div>
            </div>
        </div>"""

    cat_slug = get_cat_group(item["categoria"])
    target_mah = extract_capacity_mah(item["specifiche_batteria"])
    if target_mah <= 0:
        target_mah = 14000 if cat_slug == "batterie-ebike" else 3200
    volt_label = html.escape(extract_voltage_label(item["specifiche_batteria"]))

    if cat_slug == "batterie-ebike":
        presets = [10400, 13400, 14000, 17500]
        unit_hint = "km stimati a carica (assistenza media)"
        base_est = max(45, round(target_mah / 220))
    elif cat_slug == "scope-senza-fili":
        presets = [2000, 2500, 3000, 4000]
        unit_hint = "minuti stimati in modalità standard"
        base_est = max(25, round(target_mah / 65))
    else:
        presets = [2200, 2600, 3200, 5200]
        unit_hint = "minuti stimati di lavoro continuo"
        base_est = max(60, round(target_mah / 32))

    preset_btns = "".join(
        [f'<button type="button" onclick="setPresetMah({p}, {target_mah}, \'{volt_label}\', {base_est}, \'{unit_hint}\')" class="text-[11px] font-mono font-bold bg-white hover:bg-emerald-50 text-slate-700 border border-slate-200 px-2.5 py-1 rounded-lg transition">{p} mAh</button>' for p in presets]
    )

    return f"""<div class="mb-7 p-5 rounded-xl bg-slate-50 border border-slate-200">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
            <p class="text-xs font-extrabold uppercase tracking-wider text-slate-900">Calcolatore Compatibilità Capacità (mAh) &amp; Autonomia</p>
            <span class="text-[11px] font-mono font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded">Tensione Fissa: {volt_label}</span>
        </div>
        <p class="text-xs text-slate-600 mb-2.5">
            Seleziona o digita i <strong>mAh</strong> della batteria originale per verificare la compatibilità e l'autonomia stimata (<strong>~{base_est} {unit_hint}</strong> con pacco da <strong>{target_mah} mAh</strong>):
        </p>
        <div class="flex flex-wrap items-center gap-1.5 mb-3">
            <span class="text-[11px] text-slate-400 font-medium">Valori comuni:</span>
            {preset_btns}
        </div>
        <div class="flex flex-col sm:flex-row gap-2">
            <input type="number" id="oldMahInput" min="500" max="30000" placeholder="Oppure inserisci mAh vecchia (es. 2600)" class="flex-1 px-3.5 py-2.5 rounded-lg border border-slate-200 bg-white text-sm text-slate-900 font-mono">
            <button type="button" onclick="checkMahCompat({target_mah}, '{volt_label}', {base_est}, '{unit_hint}')" class="bg-slate-900 hover:bg-emerald-600 text-white text-xs font-bold px-4 py-2.5 rounded-lg transition">
                Calcola Compatibilità
            </button>
        </div>
        <p id="mahResultMsg" class="hidden text-xs font-semibold text-emerald-900 bg-emerald-50 border border-emerald-200 rounded-lg p-3 mt-3"></p>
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
            out.textContent = '100% COMPATIBILE (' + voltTxt + '): passando da ' + val + ' mAh a ' + newMah + ' mAh ottieni circa +' + diff + '% di capacità (' + baseEst + ' ' + unitHint + '), senza alcun sovraccarico per il motore.';
        }} else if (diff >= -5) {{
            out.textContent = '100% COMPATIBILE (' + voltTxt + '): capacità equivalente all\\'originale (' + newMah + ' mAh, circa ' + baseEst + ' ' + unitHint + '), mantiene i tempi standard di fabbrica.';
        }} else {{
            out.textContent = '100% COMPATIBILE (' + voltTxt + '): il pacco da ' + newMah + ' mAh funziona regolarmente (' + baseEst + ' ' + unitHint + ') ma ha capacità inferiore rispetto a ' + val + ' mAh.';
        }}
        out.classList.remove('hidden');
    }}
    </script>"""


def get_oem_vs_compatible_table(item):
    wired = is_wired_device(item)
    life_orig = "12 - 24 mesi" if wired else "500 - 700 cicli"
    life_comp = "10 - 18 mesi" if wired else "400 - 600 cicli (Celle Grado A)"
    check_tip = (
        "Guarnizioni in silicone integre e codice flangia esatto"
        if wired
        else "Marchio CE/RoHS, protezione termica BMS e voltaggio identico"
    )
    return f"""<div class="mb-7 border border-slate-200 rounded-xl overflow-hidden bg-white">
        <div class="bg-slate-50 px-4 py-3 border-b border-slate-200 flex items-center justify-between">
            <h3 class="text-xs font-extrabold uppercase tracking-wider text-slate-800">Confronto Scelta e Prezzo: Originale (OEM) vs Compatibile</h3>
            <span class="text-[11px] text-slate-500">Guida all'acquisto</span>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left text-xs sm:text-sm">
                <thead class="bg-slate-50/50 border-b border-slate-200 text-slate-500 text-xs">
                    <tr>
                        <th class="py-2.5 px-4 font-bold">Parametro</th>
                        <th class="py-2.5 px-4 font-bold text-slate-900">Ricambio Originale (OEM)</th>
                        <th class="py-2.5 px-4 font-bold text-emerald-700">Compatibile Equivalente</th>
                    </tr>
                </thead>
                <tbody class="divide-y">
                    <tr>
                        <td class="py-2.5 px-4 font-semibold text-slate-600">Codice Riferimento</td>
                        <td class="py-2.5 px-4 font-mono text-xs text-slate-900">{html.escape(item['codice_oem_batteria'])}</td>
                        <td class="py-2.5 px-4 font-mono text-xs text-emerald-700 font-bold">Equivalente 100% ({html.escape(clean_search_term(item['codice_oem_batteria']))})</td>
                    </tr>
                    <tr>
                        <td class="py-2.5 px-4 font-semibold text-slate-600">Durata Stimata</td>
                        <td class="py-2.5 px-4 text-slate-800">{life_orig}</td>
                        <td class="py-2.5 px-4 text-slate-800">{life_comp}</td>
                    </tr>
                    <tr>
                        <td class="py-2.5 px-4 font-semibold text-slate-600">Prezzo Medio</td>
                        <td class="py-2.5 px-4 text-slate-800">Listino costruttore (più alto)</td>
                        <td class="py-2.5 px-4 font-bold text-emerald-700">{html.escape(item['fascia_prezzo_ricambio'])} (risparmio 35-50%)</td>
                    </tr>
                    <tr>
                        <td class="py-2.5 px-4 font-semibold text-slate-600">Cosa Controllare</td>
                        <td class="py-2.5 px-4 text-slate-700">Venditore ufficiale / sigillo confezione</td>
                        <td class="py-2.5 px-4 text-slate-700">{check_tip}</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>"""


def discover_gemini_models():
    preferred = [
        "models/gemini-flash-latest",
        "models/gemini-2.5-flash",
        "models/gemini-2.0-flash",
    ]
    if not GEMINI_API_KEY:
        return []
    list_url = "https" + f"://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}"
    try:
        res = requests.get(list_url, timeout=10)
        res.raise_for_status()
        models = res.json().get("models", [])
        available_names = {
            m.get("name", "")
            for m in models
            if "generateContent" in m.get("supportedGenerationMethods", [])
        }
        candidates = [m for m in preferred if m in available_names]
        if not candidates:
            candidates = preferred
        print(f"[AI] Modelli selezionati: {', '.join(candidates)}")
        return candidates
    except Exception as e:
        print(f"[AVVISO AI] Lista modelli non raggiungibile: {e}")
        return preferred


def call_gemini_ai(item, candidate_models):
    if not GEMINI_API_KEY or not candidate_models:
        return None, "disabled"

    cat_l = item["categoria"].lower()
    if "caffè" in cat_l or "caffe" in cat_l:
        device_hint = "macchina da caffè 230V (focus su filtro acqua anticalcare, gruppo infusore/erogatore, guarnizioni O-ring e decalcificazione)"
    elif "e-bike" in cat_l or "ebike" in cat_l:
        device_hint = "batteria per bici elettrica e-bike (focus su tensione 36V/48V, slitta telaio/portapacchi, connettore scarica e caricabatterie compatibile)"
    elif is_wired_device(item):
        device_hint = "dispositivo alimentato a filo 230V (senza batteria, focus su sacchetti/filtri/accessori)"
    else:
        device_hint = "dispositivo a batteria (focus su sostituzione pacco batteria, connettore/attacco e reset errore)"

    prompt = f"""
    Sei un tecnico specializzato nella riparazione di elettrodomestici e mobilità elettrica. Scrivi in italiano tecnico chiaro e concreto per {item['marca']} {item['modello']} ({item['categoria']} - {device_hint}).
    Dati tecnici verificati: Codice OEM {item['codice_oem_batteria']}, specifiche {item['specifiche_batteria']}, misure {item['dimensioni_mm']}, consumabili {item['consumabili_inclusi']}.
    
    Restituisci ESCLUSAMENTE un oggetto JSON valido con questa struttura esatta (nessun markdown attorno):
    {{
      "nota_tecnica": "Un paragrafo di 60 parole con consigli pratici specifici per {item['marca']} {item['modello']} su come verificare codice OEM, connettori/attacchi ed evitare errori di montaggio.",
      "sintomo_guasto": "Una frase di 18-22 parole sul sintomo tipico di usura o errore LED/display su {item['marca']} {item['modello']} che richiede il cambio ricambi.",
      "faq": [
        {{"q": "Domanda tecnica specifica sul ricambio principale di {item['modello']}?", "a": "Risposta diretta e precisa di 30 parole."}},
        {{"q": "Domanda tecnica sulla compatibilita o durata su {item['modello']}?", "a": "Risposta diretta e precisa di 30 parole."}},
        {{"q": "Come ripristinare il funzionamento dopo il cambio ricambi su {item['modello']}?", "a": "Risposta procedurale di 30 parole."}}
      ],
      "guida_passi": [
        {{"name": "Titolo breve passaggio 1 (verifica codice)", "text": "Istruzione pratica di 30-35 parole specifica per {item['marca']} {item['modello']} citando il codice {item['codice_oem_batteria']}."}},
        {{"name": "Titolo breve passaggio 2 (apertura vano/sgancio)", "text": "Istruzione pratica di 30-35 parole su come aprire l'alloggiamento o sganciare il componente su {item['modello']}."}},
        {{"name": "Titolo breve passaggio 3 (montaggio e pulizia)", "text": "Istruzione pratica di 30-35 parole sul montaggio del nuovo ricambio e sostituzione di {item['consumabili_inclusi']}."}},
        {{"name": "Titolo breve passaggio 4 (calibrazione/test)", "text": "Istruzione pratica di 30-35 parole su ricarica iniziale, calibrazione BMS o test di tenuta su {item['modello']}."}}
      ]
    }}
    """
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }

    saw_rate_limit = False
    for model_name in list(candidate_models):
        url = "https" + f"://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent?key={GEMINI_API_KEY}"
        try:
            res = requests.post(url, json=payload, timeout=12)
            if res.status_code == 404:
                print(f"[AI] Modello {model_name} non trovato (404), rimosso.")
                candidate_models.remove(model_name)
                continue
            if res.status_code == 429:
                print(f"[AI] Limite quota su {model_name} (429), provo il modello successivo...")
                saw_rate_limit = True
                continue
            if res.status_code >= 500:
                print(f"[AI] Server Google temporaneamente non disponibile su {model_name} (HTTP {res.status_code}), provo il modello successivo...")
                continue
            res.raise_for_status()
            data = res.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()
            parsed = json.loads(raw_text)
            time.sleep(4.2)
            return parsed, "ok"
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            print(f"[AI] Timeout di connessione su {model_name} per {item['id']}, provo il modello successivo...")
            continue
        except Exception as e:
            print(f"[AVVISO AI] Risposta non valida su {model_name} per {item['id']}: {e}")
            continue

    if saw_rate_limit:
        return None, "rate_limit"
    return None, "server_error"


def get_fallback_content(item):
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    wired = is_wired_device(item)

    if "caffè" in cat_l or "caffe" in cat_l:
        sintomo = f"Flusso caffè lento a gocce, spia decalcificazione persistente o perdita d'acqua sotto {item['marca']} {item['modello']}."
        nota = (
            f"Su {item['marca']} {item['modello']}, la maggior parte dei blocchi idraulici deriva dal calcare o dall'indurimento delle guarnizioni O-ring del gruppo infusore ({item['codice_oem_batteria']}). "
            f"Sostituire il filtro acqua ogni 2 mesi, lubrificare con grasso alimentare i pistoni dell'infusore ({item['dimensioni_mm']}) e rinnovare {item['consumabili_inclusi']}."
        )
        steps = [
            {
                "name": "Verifica sigla filtro e gruppo infusore OEM",
                "text": f"Controlla sull'etichetta del serbatoio o del gruppo erogatore di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} per confermare la piena compatibilità."
            },
            {
                "name": "Spegnimento, raffreddamento e apertura sportello",
                "text": f"Spegni {item['modello']}, stacca la spina 230V, attendi 15 minuti che la caldaia si raffreddi e rimuovi il serbatoio dell'acqua o lo sportello laterale."
            },
            {
                "name": "Sostituzione filtro, guarnizioni O-ring e pulizia",
                "text": f"Installa il nuovo filtro acqua immerso prima in acqua per eliminare bolle d'aria, sostituisci le guarnizioni usurate ({item['consumabili_inclusi']}) e applica un velo di grasso alimentare."
            },
            {
                "name": "Spurgo circuito e ciclo di risciacquo",
                "text": "Reinserisci il gruppo infusore fino allo scatto, riaccendi la macchina ed eroga 2 tazze di sola acqua calda per spurgare l'aria dal circuito."
            }
        ]
    elif "e-bike" in cat_l or "ebike" in cat_l:
        sintomo = f"Spegnimento improvviso del display in salita, crollo rapido delle tacche o mancata ricarica su {item['marca']} {item['modello']}."
        nota = (
            f"Prima di acquistare la batteria per {item['marca']} {item['modello']}, verifica tassativamente che il voltaggio ({item['specifiche_batteria']}) e l'ingombro ({item['dimensioni_mm']}) coincidano con l'originale ({item['codice_oem_batteria']}). "
            f"Non collegare mai un caricabatterie da 48V su un pacco da 36V e controlla il numero di pin sulla slitta di scarica."
        )
        steps = [
            {
                "name": "Controllo voltaggio (36V/48V), misure e attacco",
                "text": f"Verifica sull'etichetta del pacco batteria di {item['marca']} {item['modello']} la tensione {item['specifiche_batteria']}, il codice {item['codice_oem_batteria']} e le misure {item['dimensioni_mm']}."
            },
            {
                "name": "Spegnimento display e sblocco serratura telaio",
                "text": "Spegni il computer di bordo della e-bike, gira la chiave nella serratura del vano batteria e sfila il pacco lungo la slitta senza forzare i contatti."
            },
            {
                "name": "Pulizia pin slitta e inserimento nuova batteria",
                "text": f"Pulisci i contatti metallici della base da polvere o ossido, inserisci la nuova batteria fino allo scatto della serratura e verifica gli accessori ({item['consumabili_inclusi']})."
            },
            {
                "name": "Prima carica completa con caricabatterie dedicato",
                "text": "Ricarica la nuova batteria fino al LED verde del caricabatterie compatibile prima della prima uscita per bilanciare le celle del BMS."
            }
        ]
    elif wired:
        sintomo = f"Calo improvviso della potenza di aspirazione, surriscaldamento del motore o fuoriuscita di polvere fine su {item['marca']} {item['modello']}."
        nota = (
            f"Su {item['marca']} {item['modello']} (alimentazione 230V), l'efficienza del motore dipende dalla tenuta dei sacchetti e dei filtri {item['codice_oem_batteria']}. "
            f"Verificare sempre l'integrità delle guarnizioni del vano ({item['dimensioni_mm']}) e sostituire regolarmente {item['consumabili_inclusi']} per evitare sovraccarichi termici."
        )
        steps = [
            {
                "name": "Controllo sigla sacchetti e filtri OEM",
                "text": f"Verifica sull'alloggiamento interno di {item['marca']} {item['modello']} la sigla {item['codice_oem_batteria']} per assicurarti che flangia e guarnizioni combacino perfettamente."
            },
            {
                "name": "Scollegamento dalla presa 230V e apertura vano",
                "text": f"Spegni l'interruttore principale e stacca sempre la spina dalla rete elettrica prima di sganciare il coperchio superiore o il vano filtri di {item['modello']}."
            },
            {
                "name": "Sostituzione consumabili e pulizia sede",
                "text": f"Estrai i ricambi esauriti ({item['consumabili_inclusi']}), rimuovi eventuali residui di polvere dai bordi in gomma e inserisci i nuovi filtri fino allo scatto."
            },
            {
                "name": "Verifica chiusura ermetica e prova flusso",
                "text": "Richiudi lo sportello controllando che non vi siano fessure lungo la guarnizione e avvia l'aspirazione per confermare il ripristino della depressione."
            }
        ]
    elif "tagliaerba" in cat_l:
        sintomo = f"Rientro anticipato alla stazione di ricarica, taglio irregolare del prato o avviso tensione bassa su {item['marca']} {item['modello']}."
        nota = (
            f"Per il robot tagliaerba {item['marca']} {item['modello']}, è indispensabile montare un pacco batteria con codice {item['codice_oem_batteria']} "
            f"e tensione {item['specifiche_batteria']}. Controllare la guarnizione impermeabile del vano ({item['dimensioni_mm']}) e bilanciare il disco sostituendo tutte le lame contemporaneamente."
        )
        steps = [
            {
                "name": "Verifica voltaggio e codice batteria OEM",
                "text": f"Controlla sull'etichetta della batteria originale di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} e la tensione {item['specifiche_batteria']}."
            },
            {
                "name": "Spegnimento totale e apertura sportello stagno",
                "text": f"Premi il tasto STOP, porta l'interruttore generale su OFF e svita il coperchio inferiore del vano batteria (dimensioni {item['dimensioni_mm']})."
            },
            {
                "name": "Collegamento batteria e rinnovo lame",
                "text": f"Collega il connettore della nuova batteria senza forzare i pin, richiudi la guarnizione stagna e installa i consumabili nuovi ({item['consumabili_inclusi']})."
            },
            {
                "name": "Ricarica completa in base e sblocco PIN",
                "text": "Posiziona il robot sui contatti della base di ricarica fino al 100%, inserisci il codice PIN e avvia un ciclo di taglio di prova."
            }
        ]
    elif "dyson" in marca_l:
        sintomo = f"LED rosso lampeggiante sul corpo motore o spegnimento immediato dopo pochi secondi in modalità Max su {item['marca']} {item['modello']}."
        nota = (
            f"Prima di ordinare la batteria per {item['marca']} {item['modello']}, verifica se il tuo modello utilizza l'attacco a viti o a sgancio rapido Click-in ({item['codice_oem_batteria']}). "
            f"Rispetta sempre la tensione {item['specifiche_batteria']} e lascia asciugare il filtro HEPA per almeno 24 ore dopo il lavaggio prima di riaccendere."
        )
        steps = [
            {
                "name": "Identificazione attacco (Viti vs Click-in) e codice",
                "text": f"Controlla sotto l'impugnatura di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']}) e verifica la presenza di viti o pulsante rosso."
            },
            {
                "name": "Rimozione del pacco batteria esaurito",
                "text": "Svuota il contenitore della polvere, rimuovi la vite posteriore sull'impugnatura (o premi il tasto di sgancio Click-in) e sfila la batteria verso il basso."
            },
            {
                "name": "Inserimento nuova batteria e controllo filtri",
                "text": f"Allinea le guide del nuovo pacco batteria fino al clic di blocco e verifica la pulizia di {item['consumabili_inclusi']} per non ostruire il flusso d'aria."
            },
            {
                "name": "Ciclo di carica completa prima dell'uso",
                "text": "Collega il caricatore originale fino allo spegnimento del LED blu di ricarica (circa 3,5 - 4,5 ore) prima di utilizzare la modalità Boost."
            }
        ]
    elif "scopa" in cat_l or "lavapavimenti" in cat_l:
        sintomo = f"Autonomia inferiore a pochi minuti, ricarica interrotta o calo di aspirazione su {item['marca']} {item['modello']}."
        nota = (
            f"Per {item['marca']} {item['modello']}, assicurati che la batteria sostitutiva corrisponda al codice {item['codice_oem_batteria']} "
            f"e alle specifiche {item['specifiche_batteria']}. Pulisci regolarmente i rulli e i filtri ({item['consumabili_inclusi']}) per evitare il blocco della spazzola motorizzata."
        )
        steps = [
            {
                "name": "Controllo sigla batteria e specifiche elettriche",
                "text": f"Verifica sulla targhetta di {item['marca']} {item['modello']} la corrispondenza con il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']})."
            },
            {
                "name": "Sgancio batteria e rimozione serbatoio/rullo",
                "text": f"Spegni l'apparecchio, scollegalo dalla base di ricarica e sblocca l'alloggiamento batteria o il coperchio vano ({item['dimensioni_mm']})."
            },
            {
                "name": "Installazione ricambio e manutenzione rulli/filtri",
                "text": f"Inserisci il nuovo pacco batteria verificando il fermo meccanico e rinnova i componenti soggetti a usura ({item['consumabili_inclusi']})."
            },
            {
                "name": "Ricarica di calibrazione iniziale",
                "text": "Riponi la scopa elettrica sulla stazione di ricarica per un ciclo completo ininterrotto prima di avviare la pulizia."
            }
        ]
    else:
        sintomo = f"Errore batteria sul display/app, mancato rientro alla base o arresto durante la pulizia su {item['marca']} {item['modello']}."
        nota = (
            f"Per il robot {item['marca']} {item['modello']}, è fondamentale verificare che la batteria sostitutiva rispetti il codice {item['codice_oem_batteria']} "
            f"e le specifiche {item['specifiche_batteria']}. Controllare la polarità del connettore, le misure {item['dimensioni_mm']} e rinnovare {item['consumabili_inclusi']}."
        )
        steps = [
            {
                "name": "Verifica codice OEM, tensione e connettore",
                "text": f"Controlla sull'etichetta della batteria di {item['marca']} {item['modello']} il codice {item['codice_oem_batteria']} ({item['specifiche_batteria']}) e il numero di pin del connettore."
            },
            {
                "name": "Spegnimento e apertura sportello inferiore",
                "text": f"Capovolgi {item['modello']} su un panno morbido, svita la spazzola laterale se necessario e rimuovi le viti del coperchio vano batteria ({item['dimensioni_mm']})."
            },
            {
                "name": "Montaggio nuova batteria e cambio consumabili",
                "text": f"Scollega il vecchio pacco, collega la nuova batteria rispettando la guida del connettore e sostituisci i ricambi usurati ({item['consumabili_inclusi']})."
            },
            {
                "name": "Calibrazione BMS di 6 ore sulla base",
                "text": "Richiudi il coperchio inferiore, posiziona il robot sui contatti della base e lascialo in carica continua per almeno 6 ore prima del primo avvio."
            }
        ]

    faq = [
        {
            "q": f"Qual è il codice ricambio originale per {item['marca']} {item['modello']}?",
            "a": f"Il codice OEM di riferimento è {item['codice_oem_batteria']} con specifiche {item['specifiche_batteria']} e ingombro {item['dimensioni_mm']}."
        },
        {
            "q": f"Posso montare ricambi compatibili certificati su {item['modello']}?",
            "a": "Sì, purché i parametri tecnici e gli attacchi meccanici siano identici all'originale per preservare sicurezza, tenuta e durata."
        },
        {
            "q": f"Ogni quanto vanno sostituiti i consumabili ({item['consumabili_inclusi']})?",
            "a": "I componenti soggetti a usura (filtri, guarnizioni, spazzole o lame) vanno controllati periodicamente e sostituiti ai primi segni di calo prestazioni."
        }
    ]
    return {
        "nota_tecnica": nota,
        "sintomo_guasto": sintomo,
        "faq": faq,
        "guida_passi": steps
    }


def get_diagnostic_table_rows(item):
    marca_l = item["marca"].lower()
    cat_l = item["categoria"].lower()
    oem = item["codice_oem_batteria"]
    spec = item["specifiche_batteria"]
    cons = item["consumabili_inclusi"]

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
    if "scopa" in cat_l or "lavapavimenti" in cat_l:
        return [
            ("Autonomia sotto i 3-4 minuti", "Degrado chimico delle celle della batteria", f"Sostituire pacco batteria {oem} ({spec})"),
            ("Spazzola motorizzata ferma / Errore rullo", "Capelli avvolti o filtro umido/ostruito", f"Manutenzione rullo e cambio {cons}"),
            ("Non avvia la ricarica sulla base", "Contatti metallici sporchi o BMS in blocco", f"Pulizia pin e verifica batteria {oem}")
        ]
    return [
        ("Errore batteria / Arresto improvviso", "Tensione sotto soglia minima durante il ciclo", f"Sostituire batteria {oem} ({spec})"),
        ("Mancato rientro alla stazione", "Contatti ricarica ossidati o batteria esaurita", f"Pulizia contatti e pacco {oem}"),
        ("Residui non raccolti / Rumore anomalo", "Filtro HEPA intasato o spazzole usurate", f"Kit manutenzione ({cons})")
    ]


def build_affiliate_links(item, suffix=""):
    clean_mod = clean_search_term(item["modello"])
    clean_oem = clean_search_term(item["codice_oem_batteria"])

    if is_wired_device(item):
        raw_primary = f"ricambi {item['marca']} {clean_mod} {clean_oem}"
    else:
        raw_primary = f"batteria {item['marca']} {clean_mod} {clean_oem}"

    q_primary = urllib.parse.quote_plus(raw_primary)
    q_amz_kit = urllib.parse.quote_plus(item["query_amazon"].replace("+", " "))
    q_eby_kit = urllib.parse.quote_plus(item["query_ebay"].replace("+", " "))

    tag_suffix = f"-{suffix}" if suffix else ""
    amz_base = "https" + "://www.amazon.it/s"
    eby_base = "https" + "://www.ebay.it/sch/i.html"

    amz_batt_url = f"{amz_base}?k={q_primary}&tag={AMAZON_TAG}"
    eby_batt_url = (
        f"{eby_base}?_nkw={q_primary}"
        f"&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-pri{tag_suffix}&toolid=10001&mkevt=1"
    )
    amz_kit_url = f"{amz_base}?k={q_amz_kit}&tag={AMAZON_TAG}"
    eby_kit_url = (
        f"{eby_base}?_nkw={q_eby_kit}"
        f"&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid={item['id']}-kit{tag_suffix}&toolid=10001&mkevt=1"
    )
    return amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url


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
    <link href="{fonts_api}/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>{CORE_CSS}</style>
    {extra_head}"""


def get_navbar(today_str):
    return f"""<header class="sticky top-0 z-50 bg-slate-950/95 backdrop-blur-md border-b border-slate-800 text-white">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex justify-between items-center">
            <a href="/" class="flex items-center gap-2.5 group">
                <div class="w-9 h-9 rounded-lg bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center shadow-lg">
                    <svg width="20" height="20" class="w-5 h-5 text-slate-950" fill="none" stroke="currentColor" stroke-width="2.4" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
                    </svg>
                </div>
                <div>
                    <span class="font-extrabold text-lg tracking-tight text-white block leading-none">{NOME_PORTALE}</span>
                    <span class="text-[10px] font-medium uppercase tracking-widest text-emerald-400">Ricambi Originali e Compatibili</span>
                </div>
            </a>
            <div class="flex items-center gap-1.5 sm:gap-2">
                <span class="hidden md:inline-flex items-center gap-1.5 text-xs font-medium bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-full text-slate-300">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    Aggiornato: {today_str}
                </span>
                <a href="/categoria/robot-aspirapolvere.html" class="hidden sm:inline-block text-xs font-medium text-slate-300 hover:text-white px-2 py-1.5 transition">Robot</a>
                <a href="/categoria/scope-senza-fili.html" class="hidden sm:inline-block text-xs font-medium text-slate-300 hover:text-white px-2 py-1.5 transition">Scope</a>
                <a href="/categoria/robot-tagliaerba.html" class="hidden sm:inline-block text-xs font-medium text-slate-300 hover:text-white px-2 py-1.5 transition">Tagliaerba</a>
                <a href="/categoria/batterie-ebike.html" class="hidden sm:inline-block text-xs font-medium text-slate-300 hover:text-white px-2 py-1.5 transition">E-Bike</a>
                <a href="/categoria/macchine-caffe.html" class="hidden sm:inline-block text-xs font-medium text-slate-300 hover:text-white px-2 py-1.5 transition">Caffè</a>
                <a href="/" class="text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-white px-3 py-2 rounded-lg transition">
                    Catalogo
                </a>
            </div>
        </div>
    </header>"""


def get_footer(brands_list, oem_list):
    brand_links = " &middot; ".join(
        [f'<a href="/marca/{b["slug"]}.html" class="hover:text-emerald-400 transition">{html.escape(b["name"])}</a>' for b in brands_list[:18]]
    )
    oem_links = " &middot; ".join(
        [f'<a href="/codice/{o["slug"]}.html" class="font-mono hover:text-emerald-400 transition">{html.escape(o["code"])}</a>' for o in oem_list[:20]]
    )
    cat_links = " &middot; ".join(
        [f'<a href="/categoria/{slug}.html" class="hover:text-emerald-400 transition">{meta["name"]}</a>' for slug, meta in CATEGORIES_META.items()]
    )
    return f"""<footer class="bg-slate-950 text-slate-400 border-t border-slate-800 mt-16">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 py-12">
            <div class="mb-6 pb-6 border-b border-slate-800/80 space-y-4">
                <div>
                    <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1.5">Categorie Principali</p>
                    <div class="text-xs text-slate-300 leading-relaxed">{cat_links} &middot; <a href="/mappa-completa.html" class="text-emerald-400 hover:text-emerald-300 font-semibold transition">Indice Completo Modelli, Codici OEM e Diagnosi</a></div>
                </div>
                <div>
                    <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1.5">Archivio Ricambi per Marca</p>
                    <div class="text-xs text-slate-400 leading-relaxed">{brand_links}</div>
                </div>
                <div>
                    <p class="text-[11px] font-bold uppercase tracking-wider text-slate-500 mb-1.5">Codici Ricambio OEM Più Cercati</p>
                    <div class="text-xs text-slate-400 leading-relaxed">{oem_links}</div>
                </div>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-8 pb-8 border-b border-slate-800/80 text-xs leading-relaxed">
                <div>
                    <p class="text-white font-bold text-sm mb-2">{NOME_PORTALE} Italia</p>
                    <p class="text-slate-400">Archivio indipendente di specifiche elettriche, ingombri e codici ricambio OEM originali e compatibili per robot aspirapolvere, tagliaerba, scope elettriche, e-bike e macchine da caffè.</p>
                </div>
                <div>
                    <p class="text-white font-bold text-sm mb-2">Protocollo di Verifica Tecnica</p>
                    <p class="text-slate-400">I parametri di tensione (Volt), capacità (mAh/Ah) e compatibilità meccanica sono incrociati con i manuali di servizio ufficiali. <a href="/metodo-di-verifica.html" class="text-emerald-400 hover:underline">Leggi la metodologia &rarr;</a></p>
                </div>
                <div>
                    <p class="text-white font-bold text-sm mb-2">Informativa Affiliazione</p>
                    <p class="text-slate-400">In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei. Il portale partecipa inoltre al programma eBay Partner Network senza alcun sovrapprezzo per l'utente.</p>
                </div>
            </div>
            <div class="pt-6 flex flex-col sm:flex-row justify-between items-center gap-4 text-xs text-slate-500">
                <p>&copy; {datetime.now().year} {NOME_PORTALE} (ricambirobotcheck.it) — Tutti i marchi citati appartengono ai rispettivi proprietari.</p>
                <div class="flex flex-wrap items-center gap-4">
                    <a href="/metodo-di-verifica.html" class="text-slate-400 hover:text-white transition">Metodo di Verifica</a>
                    <a href="/privacy-e-note-legali.html" class="text-slate-400 hover:text-white transition">Privacy e Note Legali</a>
                    <a href="/mappa-completa.html" class="text-slate-400 hover:text-white transition">Mappa Sito HTML</a>
                    <a href="/" class="text-emerald-400 hover:text-emerald-300 font-medium">Torna all'indice &uarr;</a>
                </div>
            </div>
        </div>
    </footer>"""


def get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url):
    pri_label = "Ricambi Amazon &rarr;" if is_wired_device(item) else "Batteria Amazon &rarr;"
    return f"""<div class="fixed bottom-0 inset-x-0 z-40 sm:hidden bg-slate-950/95 backdrop-blur-md border-t border-slate-800 px-3 py-2.5 shadow-2xl">
        <div class="grid grid-cols-2 gap-2">
            <a href="{amz_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center bg-amber-400 text-slate-950 font-extrabold text-xs py-2.5 px-3 rounded-lg shadow">
                {pri_label}
            </a>
            <a href="{amz_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center bg-emerald-500 text-slate-950 font-extrabold text-xs py-2.5 px-3 rounded-lg shadow">
                Kit Completo &rarr;
            </a>
        </div>
    </div>"""


def get_prepurchase_check_box(item, btn_suffix="box"):
    oem_clean_js = clean_search_term(item["codice_oem_batteria"]).replace("'", "\\'")
    btn_id = f"copyBtn_{btn_suffix}"
    return f"""<div class="mb-5 p-4 rounded-xl bg-emerald-50/70 border border-emerald-300">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-2.5">
            <div class="flex items-center gap-2">
                <span class="w-5 h-5 rounded-full bg-emerald-600 text-white text-xs font-extrabold flex items-center justify-center">&#10003;</span>
                <p class="text-xs font-extrabold uppercase tracking-wider text-emerald-950">Controllo Obbligatorio Prima di Confermare l'Ordine</p>
            </div>
            <button type="button" id="{btn_id}" onclick="copyOemCode('{oem_clean_js}', '{btn_id}')" class="text-[11px] font-bold bg-white hover:bg-slate-200 text-slate-800 border border-emerald-300 px-2.5 py-1 rounded-lg transition">
                Copia Codice OEM
            </button>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
            <div class="bg-white p-3 rounded-lg border border-emerald-200">
                <span class="text-[10px] font-bold uppercase text-slate-400 block">1. Verifica Sigla OEM</span>
                <span class="font-mono font-extrabold text-emerald-700">{html.escape(item['codice_oem_batteria'])}</span>
            </div>
            <div class="bg-white p-3 rounded-lg border border-emerald-200">
                <span class="text-[10px] font-bold uppercase text-slate-400 block">2. Controlla Tensione / Tipo</span>
                <span class="font-bold text-slate-900">{html.escape(item['specifiche_batteria'])}</span>
            </div>
            <div class="bg-white p-3 rounded-lg border border-emerald-200">
                <span class="text-[10px] font-bold uppercase text-slate-400 block">3. Misure / Vano</span>
                <span class="font-mono font-bold text-slate-900">{html.escape(item['dimensioni_mm'])}</span>
            </div>
        </div>
    </div>"""


def get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, btn_suffix="main"):
    wired = is_wired_device(item)
    pri_title = f"Ricambio Principale ({item['codice_oem_batteria']})" if wired else f"Batteria Compatibile ({item['codice_oem_batteria']})"
    pri_amz_btn = "Cerca Prezzo su Amazon.it" if wired else "Verifica Prezzo Batteria su Amazon.it"
    pri_eby_btn = "Confronta Prezzo su eBay.it" if wired else "Confronta Batteria su eBay.it"

    return f"""{get_prepurchase_check_box(item, btn_suffix=btn_suffix)}
    <div class="space-y-4 mb-7">
        <div id="box-batteria" class="p-5 rounded-xl border-2 border-slate-200 bg-white transition-all">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                    <span class="text-[11px] font-bold uppercase tracking-wider text-amber-700 bg-amber-100 px-2 py-0.5 rounded">Ricambio Principale</span>
                    <h2 class="text-base font-extrabold text-slate-900 mt-1">{html.escape(pri_title)}</h2>
                </div>
                <span class="text-xs font-medium text-slate-500">Reso gratuito 30 giorni</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <a href="{amz_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-amber-400 hover:bg-amber-500 text-slate-950 font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                    <span>{pri_amz_btn}</span>
                    <svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg>
                </a>
                <a href="{eby_batt_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                    <span>{pri_eby_btn}</span>
                    <svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg>
                </a>
            </div>
        </div>

        <div id="box-kit" class="p-5 rounded-xl border-2 border-slate-200 bg-white transition-all">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                <div>
                    <span class="text-[11px] font-bold uppercase tracking-wider text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded">Manutenzione Periodica</span>
                    <h2 class="text-base font-extrabold text-slate-900 mt-1">Kit Consumabili ({html.escape(item['consumabili_inclusi'].split(',')[0])})</h2>
                </div>
                <span class="text-xs font-medium text-slate-500">Spedizione rapida</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <a href="{amz_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                    <span>Kit Ricambi su Amazon.it</span>
                    <svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg>
                </a>
                <a href="{eby_kit_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-slate-800 hover:bg-slate-900 text-white font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                    <span>Kit Ricambi su eBay.it</span>
                    <svg width="16" height="16" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg>
                </a>
            </div>
        </div>
    </div>"""


def get_editorial_trust_box(item, today_str):
    subj = urllib.parse.quote(f"Segnalazione scheda {item['marca']} {item['modello']}")
    body = urllib.parse.quote(f"Modello: {item['marca']} {item['modello']}\nCodice OEM attuale: {item['codice_oem_batteria']}\nSegnalazione: ")
    return f"""<div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 p-5 sm:p-6 mb-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div class="flex items-start gap-3">
            <div class="w-9 h-9 shrink-0 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 flex items-center justify-center font-extrabold text-sm">
                &#10003;
            </div>
            <div>
                <p class="text-xs font-extrabold uppercase tracking-wider text-slate-900">Scheda Validata dalla Redazione Tecnica RicambiRobot</p>
                <p class="text-xs text-slate-600 mt-1 leading-relaxed">
                    Revisione del <strong>{today_str}</strong> basata su documentazione OEM e specifiche BMS. <a href="/metodo-di-verifica.html" class="text-emerald-700 font-semibold hover:underline">Scopri il protocollo di controllo &rarr;</a>
                </p>
            </div>
        </div>
        <a href="mailto:{CONTACT_EMAIL}?subject={subj}&body={body}" class="shrink-0 text-xs font-bold text-slate-700 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 px-3.5 py-2.5 rounded-lg transition text-center">
            Segnala un dato
        </a>
    </div>"""


def get_related_grid(item, db):
    related = [x for x in db if x["marca"].lower() == item["marca"].lower() and x["id"] != item["id"]]
    if len(related) < 4:
        same_cat = [x for x in db if x["categoria"] == item["categoria"] and x["id"] != item["id"] and x not in related]
        related.extend(same_cat[:4 - len(related)])
    related = related[:4]

    related_html = ""
    for rel in related:
        related_html += f"""
        <a href="/modello/{rel['id']}.html" class="group block p-4 rounded-xl border border-slate-200/90 hover:border-emerald-500 bg-white hover:shadow-md transition-all">
            <span class="text-[10px] font-bold tracking-wider uppercase text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">{html.escape(rel['marca'])}</span>
            <p class="font-bold text-slate-900 text-sm mt-2 group-hover:text-emerald-700 transition">{html.escape(rel['modello'])}</p>
            <p class="text-xs font-mono text-slate-500 mt-1.5 truncate">OEM: {html.escape(rel['codice_oem_batteria'])}</p>
        </a>
        """
    return related_html


def generate_model_page(item, db, brands_list, oem_list, oem_map, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url = build_affiliate_links(item)
    brand_slug = slugify(item["marca"])
    cat_slug = get_cat_group(item["categoria"])
    wired = is_wired_device(item)

    title_prefix = "Ricambi e Consumabili" if wired else "Batteria e Ricambi"
    title = f"{title_prefix} {item['marca']} {item['modello']} ({item['codice_oem_batteria']}) - Prezzo e Compatibilità {today_str}"
    desc = f"Ricambi originali e compatibili per {item['marca']} {item['modello']}: codice OEM {item['codice_oem_batteria']}, misure {item['dimensioni_mm']}, guida sostituzione e confronto prezzi."
    oem_safe = item["codice_oem_batteria"].replace("'", "")
    oem_clean_js = clean_search_term(item["codice_oem_batteria"]).replace("'", "\\'")
    low_p, high_p = parse_price_range(item["fascia_prezzo_ricambio"])

    extracted_codes = extract_oem_codes(item["codice_oem_batteria"])
    oem_pills_html = ""
    sibling_models = []
    seen_sib_ids = {item["id"]}

    if extracted_codes:
        links_c = " &middot; ".join(
            [f'<a href="/codice/{c["slug"]}.html" class="underline hover:text-emerald-900">{html.escape(c["code"])}</a>' for c in extracted_codes]
        )
        oem_pills_html = f'<p class="text-[11px] text-slate-500 mt-1.5">Archivio codice: {links_c}</p>'
        for c_info in extracted_codes:
            for sib in oem_map.get(c_info["slug"], {}).get("items", []):
                if sib["id"] not in seen_sib_ids:
                    seen_sib_ids.add(sib["id"])
                    sibling_models.append(sib)

    sibling_box_html = ""
    if sibling_models:
        sib_links = ", ".join(
            [f'<a href="/modello/{s["id"]}.html" class="font-bold text-emerald-700 hover:underline">{html.escape(s["marca"])} {html.escape(s["modello"])}</a>' for s in sibling_models[:8]]
        )
        sibling_box_html = f"""<div class="mb-7 p-4 rounded-xl bg-emerald-50/40 border border-emerald-200/70 text-xs text-slate-700 leading-relaxed">
            <strong class="text-slate-900">Compatibilità Incrociata Verificata:</strong> questo stesso ricambio OEM (<span class="font-mono font-bold text-emerald-800">{html.escape(clean_search_term(item['codice_oem_batteria']))}</span>) è intercambiabile al 100% anche con {sib_links}.
        </div>"""

    related_html = get_related_grid(item, db)

    faq_schema_items = []
    faq_html_items = ""
    for f in item["faq_ai"]:
        faq_schema_items.append({
            "@type": "Question",
            "name": f["q"],
            "acceptedAnswer": {"@type": "Answer", "text": f["a"]}
        })
        faq_html_items += f"""
        <div class="p-5 rounded-xl bg-slate-50 border border-slate-200/80">
            <h3 class="font-bold text-slate-900 text-base flex items-start gap-2.5">
                <span class="text-emerald-600 font-mono text-sm mt-0.5">Q.</span>
                <span>{html.escape(f['q'])}</span>
            </h3>
            <p class="text-slate-600 text-sm mt-2 pl-6 leading-relaxed">{html.escape(f['a'])}</p>
        </div>
        """

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {
                "@type": "Product",
                "name": f"{title_prefix} Compatibili {item['marca']} {item['modello']}",
                "description": desc,
                "brand": {"@type": "Brand", "name": item["marca"]},
                "mpn": clean_search_term(item["codice_oem_batteria"]),
                "category": item["categoria"],
                "offers": {
                    "@type": "AggregateOffer",
                    "priceCurrency": "EUR",
                    "lowPrice": low_p,
                    "highPrice": high_p,
                    "offerCount": "4",
                    "availability": f"{schema_ctx}/InStock"
                }
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"},
                    {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"},
                    {"@type": "ListItem", "position": 3, "name": item["modello"], "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"}
                ]
            },
            {
                "@type": "FAQPage",
                "mainEntity": faq_schema_items
            }
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/modello/{item['id']}.html",
        f'<script type="application/ld+json">{schemas_graph}</script>'
    )

    blueprint_html = get_technical_blueprint_svg(item)
    checker_html = get_interactive_checker_block(item)
    comparison_html = get_oem_vs_compatible_table(item)
    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, btn_suffix="model")
    serial_box_html = get_serial_finder_box(cat_slug, item["marca"])
    trust_box_html = get_editorial_trust_box(item, today_str)

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-slate-500 mb-5 overflow-x-auto whitespace-nowrap">
            <a href="/" class="hover:text-slate-900 transition">Catalogo</a>
            <span>/</span>
            <a href="/categoria/{cat_slug}.html" class="hover:text-emerald-700 transition">{CATEGORIES_META[cat_slug]['short']}</a>
            <span>/</span>
            <a href="/marca/{brand_slug}.html" class="hover:text-emerald-700 transition">{html.escape(item['marca'])}</a>
            <span>/</span>
            <span class="text-slate-900 font-semibold">{html.escape(item['modello'])}</span>
        </nav>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 overflow-hidden mb-8">
            <div class="bg-gradient-to-r from-slate-900 via-slate-900 to-slate-800 px-6 py-7 text-white border-b border-slate-800">
                <div class="flex flex-wrap items-center gap-2 mb-3">
                    <span class="inline-flex items-center gap-1.5 bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs font-bold px-3 py-1 rounded-full">
                        <svg width="14" height="14" class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>
                        COMPATIBILITÀ VERIFICATA
                    </span>
                    <a href="/categoria/{cat_slug}.html" class="text-xs font-medium text-slate-300 hover:text-white bg-slate-800/80 px-2.5 py-1 rounded-full transition">{html.escape(item['categoria'])}</a>
                </div>
                <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                    {title_prefix} {html.escape(item['marca'])} {html.escape(item['modello'])} (Originali e Compatibili)
                </h1>
                <p class="text-slate-300 text-sm mt-2 max-w-2xl leading-relaxed">
                    Scheda tecnica di riferimento con blueprint dimensionale, codice OEM equivalente e confronto prezzi verificato al 100%.
                </p>
            </div>

            <div class="p-6 sm:p-8">
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 mb-6">
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <div class="flex items-center justify-between gap-1">
                            <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Codice OEM</p>
                            <button type="button" id="copyBtn_top" onclick="copyOemCode('{oem_clean_js}', 'copyBtn_top')" class="text-[10px] font-bold bg-white hover:bg-slate-200 text-slate-700 border border-slate-200 px-2 py-0.5 rounded transition">
                                Copia
                            </button>
                        </div>
                        <p class="font-mono text-sm font-bold text-emerald-700 mt-1 break-words">{html.escape(item['codice_oem_batteria'])}</p>
                        {oem_pills_html}
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Specifiche Tecniche</p>
                        <p class="text-xs font-bold text-slate-900 mt-1 leading-snug">{html.escape(item['specifiche_batteria'])}</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Dimensioni / Misure</p>
                        <p class="font-mono text-xs font-bold text-slate-900 mt-1">{html.escape(item['dimensioni_mm'])}</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Prezzo Medio Stimato</p>
                        <p class="text-sm font-extrabold text-slate-900 mt-1">{html.escape(item['fascia_prezzo_ricambio'])}</p>
                    </div>
                </div>

                {sibling_box_html}
                {blueprint_html}

                <div class="bg-slate-900 text-white rounded-xl p-5 mb-7 shadow-inner">
                    <div class="flex items-center justify-between mb-3">
                        <p class="text-xs font-bold uppercase tracking-wider text-emerald-400">Selettore Rapido Ricambio</p>
                        <span class="text-[11px] text-slate-400">Seleziona il sintomo</span>
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                        <button type="button" onclick="evidenziaRicambio('batteria')" class="flex items-center gap-2 text-left text-xs font-semibold text-white bg-slate-800/90 hover:bg-emerald-600 px-3.5 py-3 rounded-lg border border-slate-700 transition">
                            <span class="text-amber-400">&#9889;</span>
                            <span>{"Ricambio principale / Filtri" if wired else "Autonomia ridotta / Non carica"}</span>
                        </button>
                        <button type="button" onclick="evidenziaRicambio('kit')" class="flex items-center gap-2 text-left text-xs font-semibold text-white bg-slate-800/90 hover:bg-emerald-600 px-3.5 py-3 rounded-lg border border-slate-700 transition">
                            <span class="text-sky-400">&#128295;</span>
                            <span>Perdita potenza / Usura parti</span>
                        </button>
                        <button type="button" onclick="evidenziaRicambio('entrambi')" class="flex items-center gap-2 text-left text-xs font-semibold text-white bg-slate-800/90 hover:bg-emerald-600 px-3.5 py-3 rounded-lg border border-slate-700 transition">
                            <span class="text-emerald-400">&#10004;</span>
                            <span>Manutenzione completa</span>
                        </button>
                    </div>
                    <p id="diagnosi-msg" class="hidden text-xs text-emerald-300 font-medium mt-3 pt-3 border-t border-slate-800"></p>
                </div>

                {comparison_html}
                {buttons_html}
                {checker_html}
                {serial_box_html}

                <div class="mb-7 p-4 rounded-xl bg-amber-50/70 border border-amber-200/80 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div>
                        <p class="text-xs font-extrabold text-amber-950">{html.escape(item['sintomo_guasto_ai'])}</p>
                        <p class="text-xs text-amber-800 mt-0.5">Consulta la tabella dei codici errore o la procedura passo-passo di sostituzione.</p>
                    </div>
                    <div class="flex flex-wrap gap-2 shrink-0">
                        <a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-bold bg-white hover:bg-amber-100 text-amber-950 border border-amber-300 px-3.5 py-2.5 rounded-lg transition text-center">
                            Diagnosi Errori
                        </a>
                        <a href="/guida/sostituzione-batteria-{item['id']}.html" class="text-xs font-bold bg-amber-950 hover:bg-slate-900 text-white px-4 py-2.5 rounded-lg transition text-center">
                            Guida Montaggio &rarr;
                        </a>
                    </div>
                </div>

                <div class="border border-slate-200 rounded-xl overflow-hidden">
                    <div class="bg-slate-50 px-4 py-3 border-b border-slate-200">
                        <h3 class="text-xs font-bold uppercase tracking-wider text-slate-700">Specifiche Tecniche Complete</h3>
                    </div>
                    <table class="w-full text-left text-sm">
                        <tbody class="divide-y">
                            <tr>
                                <th class="py-3 px-4 font-semibold text-slate-600 w-1/3 bg-slate-50/50">Dispositivo</th>
                                <td class="py-3 px-4 font-bold text-slate-900">{html.escape(item['marca'])} {html.escape(item['modello'])}</td>
                            </tr>
                            <tr>
                                <th class="py-3 px-4 font-semibold text-slate-600 bg-slate-50/50">Codici OEM Equivalenti</th>
                                <td class="py-3 px-4 font-mono text-emerald-700 font-bold">{html.escape(item['codice_oem_batteria'])}</td>
                            </tr>
                            <tr>
                                <th class="py-3 px-4 font-semibold text-slate-600 bg-slate-50/50">Alimentazione / Specifiche</th>
                                <td class="py-3 px-4 text-slate-800">{html.escape(item['specifiche_batteria'])}</td>
                            </tr>
                            <tr>
                                <th class="py-3 px-4 font-semibold text-slate-600 bg-slate-50/50">Dimensioni Alloggiamento</th>
                                <td class="py-3 px-4 font-mono text-slate-800">{html.escape(item['dimensioni_mm'])}</td>
                            </tr>
                            <tr>
                                <th class="py-3 px-4 font-semibold text-slate-600 bg-slate-50/50">Consumabili Compatibili</th>
                                <td class="py-3 px-4 text-slate-800">{html.escape(item['consumabili_inclusi'])}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 p-6 sm:p-8 mb-8">
            <h2 class="text-lg font-extrabold text-slate-900 mb-3">Note Tecniche di Installazione e Sicurezza</h2>
            <p class="text-slate-600 text-sm sm:text-base leading-relaxed">{html.escape(item['nota_tecnica_ai'])}</p>
        </div>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 p-6 sm:p-8 mb-8">
            <h2 class="text-lg font-extrabold text-slate-900 mb-4">Domande Frequenti su {html.escape(item['marca'])} {html.escape(item['modello'])}</h2>
            <div class="space-y-3">
                {faq_html_items}
            </div>
        </div>

        {trust_box_html}

        <div>
            <h2 class="text-sm font-extrabold uppercase tracking-wider text-slate-500 mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2>
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">
                {related_html}
            </div>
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
        boxBatt.classList.remove('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
        boxKit.classList.remove('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
        boxBatt.classList.add('border-slate-200');
        boxKit.classList.add('border-slate-200');
        if (tipo === 'batteria') {{
            boxBatt.classList.remove('border-slate-200');
            boxBatt.classList.add('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
            msg.textContent = 'Ricambio consigliato: codice OEM {oem_safe}.';
        }} else if (tipo === 'kit') {{
            boxKit.classList.remove('border-slate-200');
            boxKit.classList.add('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
            msg.textContent = 'Ricambio consigliato: kit consumabili e accessori di manutenzione periodica.';
        }} else {{
            boxBatt.classList.remove('border-slate-200');
            boxKit.classList.remove('border-slate-200');
            boxBatt.classList.add('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
            boxKit.classList.add('border-emerald-500', 'bg-emerald-50/40', 'shadow-md');
            msg.textContent = 'Manutenzione completa: ricambio principale ({oem_safe}) + sostituzione consumabili usurati.';
        }}
        msg.classList.remove('hidden');
    }}
    </script>
</body>
</html>"""


def generate_oem_page(oem_entry, brands_list, oem_list, today_str):
    code_str = oem_entry["code"]
    code_slug = oem_entry["slug"]
    items = oem_entry["items"]
    rep = items[0]
    wired = is_wired_device(rep)

    brands_names = sorted(list({it["marca"] for it in items}))
    brands_joined = ", ".join(brands_names)
    item_type = "Ricambio / Filtro" if wired else "Batteria / Ricambio"

    title = f"Codice OEM {code_str}: Compatibilità Modelli {brands_joined} e Prezzi ({today_str})"
    desc = f"Elenco completo dei {len(items)} modelli compatibili con il codice ricambio {code_str} ({rep['specifiche_batteria']}, {rep['dimensioni_mm']}) per {brands_joined}."

    q_code = urllib.parse.quote_plus(f"{code_str} {brands_names[0]} ricambio")
    amz_url = f"[https://www.amazon.it/s?k=](https://www.amazon.it/s?k=){q_code}&tag={AMAZON_TAG}"
    eby_url = (
        f"[https://www.ebay.it/sch/i.html?_nkw=](https://www.ebay.it/sch/i.html?_nkw=){q_code}"
        f"&mkcid=1&mkrid=724-53478-19255-0&siteid=101&campid={EBAY_CAMPID}&customid=oem-{code_slug}&toolid=10001&mkevt=1"
    )
    code_js = code_str.replace("'", "\\'")

    rows_html = ""
    for it in items:
        rows_html += f"""
        <tr>
            <td class="py-3 px-4 font-bold text-slate-900 text-xs sm:text-sm">
                <a href="/modello/{it['id']}.html" class="hover:text-emerald-700 transition">{html.escape(it['marca'])} {html.escape(it['modello'])}</a>
            </td>
            <td class="py-3 px-4 text-slate-600 text-xs">{html.escape(it['categoria'])}</td>
            <td class="py-3 px-4 font-mono text-xs text-slate-700">{html.escape(it['dimensioni_mm'])}</td>
            <td class="py-3 px-4 text-right text-xs">
                <a href="/modello/{it['id']}.html" class="font-bold text-emerald-700 hover:underline">Scheda &rarr;</a>
            </td>
        </tr>
        """

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"},
                    {"@type": "ListItem", "position": 2, "name": "Mappa Codici OEM", "item": f"{DOMINIO_SITO}/mappa-completa.html"},
                    {"@type": "ListItem", "position": 3, "name": f"Codice {code_str}", "item": f"{DOMINIO_SITO}/codice/{code_slug}.html"}
                ]
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Quali modelli sono compatibili con il codice ricambio {code_str}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Il codice OEM {code_str} ({rep['specifiche_batteria']}) è verificato per {len(items)} modelli tra cui {', '.join([x['marca'] + ' ' + x['modello'] for x in items[:4]])}."
                        }
                    },
                    {
                        "@type": "Question",
                        "name": f"Quali sono le dimensioni e le specifiche tecniche del ricambio {code_str}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f"Specifiche nominali: {rep['specifiche_batteria']}. Dimensioni dell'alloggiamento: {rep['dimensioni_mm']}."
                        }
                    }
                ]
            }
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/codice/{code_slug}.html",
        f'<script type="application/ld+json">{schemas_graph}</script>'
    )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-slate-500 mb-5 overflow-x-auto whitespace-nowrap">
            <a href="/" class="hover:text-slate-900">Catalogo</a>
            <span>/</span>
            <a href="/mappa-completa.html#codici-oem" class="hover:text-emerald-700">Codici OEM</a>
            <span>/</span>
            <span class="font-mono text-slate-900 font-bold">{html.escape(code_str)}</span>
        </nav>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 overflow-hidden mb-8">
            <div class="bg-gradient-to-r from-slate-900 via-slate-900 to-slate-800 px-6 py-7 text-white border-b border-slate-800">
                <div class="flex flex-wrap items-center gap-2 mb-3">
                    <span class="inline-flex items-center gap-1.5 bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs font-bold px-3 py-1 rounded-full">
                        SCHEDA CODICE RICAMBIO OEM
                    </span>
                    <span class="text-xs font-medium text-slate-300 bg-slate-800/80 px-2.5 py-1 rounded-full">{len(items)} dispositivi compatibili</span>
                </div>
                <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                    {item_type} Codice OEM <span class="font-mono text-emerald-400">{html.escape(code_str)}</span>
                </h1>
                <p class="text-slate-300 text-sm mt-2 max-w-2xl leading-relaxed">
                    Verifica compatibilità incrociata, specifiche elettriche e prezzi disponibili per la sigla originale <strong>{html.escape(code_str)}</strong> ({html.escape(brands_joined)}).
                </p>
            </div>

            <div class="p-6 sm:p-8">
                <div class="grid grid-cols-1 sm:grid-cols-3 gap-3.5 mb-7">
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <div class="flex items-center justify-between gap-1">
                            <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Sigla OEM</p>
                            <button type="button" id="copyBtn_oem" onclick="copyOemCode('{code_js}', 'copyBtn_oem')" class="text-[10px] font-bold bg-white hover:bg-slate-200 text-slate-700 border border-slate-200 px-2 py-0.5 rounded transition">
                                Copia
                            </button>
                        </div>
                        <p class="font-mono text-sm font-bold text-emerald-700 mt-1 break-words">{html.escape(code_str)}</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Specifiche di Riferimento</p>
                        <p class="text-xs font-bold text-slate-900 mt-1">{html.escape(rep['specifiche_batteria'])}</p>
                    </div>
                    <div class="p-4 rounded-xl bg-slate-50 border border-slate-200/80">
                        <p class="text-[11px] font-bold uppercase tracking-wider text-slate-400">Dimensioni / Misure</p>
                        <p class="font-mono text-xs font-bold text-slate-900 mt-1">{html.escape(rep['dimensioni_mm'])}</p>
                    </div>
                </div>

                <div class="p-5 rounded-xl border-2 border-slate-200 bg-white mb-7">
                    <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
                        <h2 class="text-base font-extrabold text-slate-900">Confronta Prezzo Ricambio {html.escape(code_str)}</h2>
                        <span class="text-xs text-slate-500">Fascia stimata: {html.escape(rep['fascia_prezzo_ricambio'])}</span>
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <a href="{amz_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-amber-400 hover:bg-amber-500 text-slate-950 font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                            <span>Cerca {html.escape(code_str)} su Amazon.it &rarr;</span>
                        </a>
                        <a href="{eby_url}" target="_blank" rel="nofollow sponsored noopener" class="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-extrabold text-sm py-3.5 px-5 rounded-xl shadow-sm transition">
                            <span>Confronta {html.escape(code_str)} su eBay.it &rarr;</span>
                        </a>
                    </div>
                </div>

                <h2 class="text-lg font-extrabold text-slate-900 mb-3">Dispositivi Compatibili Verificati con {html.escape(code_str)}</h2>
                <div class="border border-slate-200 rounded-xl overflow-hidden">
                    <table class="w-full text-left">
                        <thead class="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
                            <tr>
                                <th class="py-3 px-4 font-bold">Marca e Modello</th>
                                <th class="py-3 px-4 font-bold">Categoria</th>
                                <th class="py-3 px-4 font-bold">Misure</th>
                                <th class="py-3 px-4 font-bold">Dettagli</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y">
                            {rows_html}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_guide_page(item, db, brands_list, oem_list, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url = build_affiliate_links(item, suffix="guida")
    brand_slug = slugify(item["marca"])
    wired = is_wired_device(item)
    steps = item["guida_passi_ai"]

    if wired:
        title = f"Sostituzione Filtri, Guarnizioni e Manutenzione {item['marca']} {item['modello']} - Guida {today_str}"
        desc = f"Come sostituire filtri, guarnizioni ({item['codice_oem_batteria']}) e accessori soggetti a usura su {item['marca']} {item['modello']}."
    else:
        title = f"Sostituzione Batteria e Reset Errore {item['marca']} {item['modello']} - Guida {today_str}"
        desc = f"Come sostituire la batteria ({item['codice_oem_batteria']}) e risolvere i problemi di ricarica o blocco su {item['marca']} {item['modello']}."

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {
                "@type": "HowTo",
                "name": f"Manutenzione e cambio ricambi su {item['marca']} {item['modello']}",
                "description": desc,
                "step": [{"@type": "HowToStep", "name": s["name"], "text": s["text"]} for s in steps]
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"},
                    {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"},
                    {"@type": "ListItem", "position": 3, "name": item["modello"], "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"},
                    {"@type": "ListItem", "position": 4, "name": "Guida Manutenzione", "item": f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"}
                ]
            }
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html",
        f'<script type="application/ld+json">{schemas_graph}</script>'
    )

    steps_html = ""
    for idx, st in enumerate(steps, 1):
        steps_html += f"""
        <div class="flex gap-4 p-5 rounded-xl bg-slate-50 border border-slate-200/80">
            <div class="w-8 h-8 shrink-0 rounded-full bg-slate-900 text-emerald-400 font-mono font-bold text-sm flex items-center justify-center">
                {idx}
            </div>
            <div>
                <h3 class="font-bold text-slate-900 text-base">{html.escape(st['name'])}</h3>
                <p class="text-slate-600 text-sm mt-1.5 leading-relaxed">{html.escape(st['text'])}</p>
            </div>
        </div>
        """

    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, btn_suffix="guide")
    related_html = get_related_grid(item, db)

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-slate-500 mb-5 overflow-x-auto whitespace-nowrap">
            <a href="/" class="hover:text-slate-900">Catalogo</a>
            <span>/</span>
            <a href="/marca/{brand_slug}.html" class="hover:text-emerald-700">{html.escape(item['marca'])}</a>
            <span>/</span>
            <a href="/modello/{item['id']}.html" class="hover:text-emerald-700">{html.escape(item['modello'])}</a>
            <span>/</span>
            <span class="text-slate-900 font-semibold">Guida Manutenzione</span>
        </nav>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 overflow-hidden mb-8">
            <div class="bg-slate-900 px-6 py-7 text-white border-b border-slate-800">
                <span class="inline-block bg-amber-500/20 border border-amber-400/30 text-amber-300 text-xs font-bold px-3 py-1 rounded-full mb-3">
                    PROCEDURA TECNICA E MANUTENZIONE
                </span>
                <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                    {"Sostituzione Filtri, Guarnizioni e Ricambi" if wired else "Sostituzione Batteria e Risoluzione Errori"} {html.escape(item['marca'])} {html.escape(item['modello'])}
                </h1>
                <p class="text-slate-300 text-sm mt-2 leading-relaxed">
                    {html.escape(item['sintomo_guasto_ai'])} Verifica il codice OEM <span class="font-mono text-emerald-400 font-bold">{html.escape(item['codice_oem_batteria'])}</span> prima di procedere.
                </p>
            </div>

            <div class="p-6 sm:p-8">
                <div class="mb-7 p-4 rounded-xl bg-slate-50 border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div>
                        <p class="text-xs font-bold uppercase text-slate-400">Scheda Tecnica di Riferimento</p>
                        <p class="text-sm font-extrabold text-slate-900 mt-0.5">{html.escape(item['marca'])} {html.escape(item['modello'])} &mdash; {html.escape(item['specifiche_batteria'])}</p>
                    </div>
                    <div class="flex flex-wrap gap-2 shrink-0">
                        <a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-bold text-amber-950 bg-amber-100 border border-amber-300 px-3.5 py-2 rounded-lg transition text-center">
                            Codici Errore
                        </a>
                        <a href="/modello/{item['id']}.html" class="text-xs font-bold text-emerald-700 hover:text-emerald-800 bg-emerald-50 border border-emerald-200 px-3.5 py-2 rounded-lg transition text-center">
                            &larr; Scheda Tecnica
                        </a>
                    </div>
                </div>

                <h2 class="text-lg font-extrabold text-slate-900 mb-4">Procedura Passo-Passo</h2>
                <div class="space-y-3.5 mb-8">
                    {steps_html}
                </div>

                <h2 class="text-lg font-extrabold text-slate-900 mb-3">Ricambi Verificati Pronti per il Montaggio</h2>
                {buttons_html}

                <div class="bg-slate-50 rounded-xl p-5 border border-slate-200/80">
                    <h3 class="text-sm font-extrabold text-slate-900 mb-2">Avvertenze del Tecnico su {html.escape(item['modello'])}</h3>
                    <p class="text-slate-600 text-sm leading-relaxed">{html.escape(item['nota_tecnica_ai'])}</p>
                </div>
            </div>
        </div>

        <div>
            <h2 class="text-sm font-extrabold uppercase tracking-wider text-slate-500 mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2>
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">
                {related_html}
            </div>
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
    {get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_diagnosis_page(item, db, brands_list, oem_list, today_str):
    amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url = build_affiliate_links(item, suffix="diagnosi")
    brand_slug = slugify(item["marca"])

    title = f"Codici Errore e Problemi {item['marca']} {item['modello']}: Diagnosi e Ricambi ({today_str})"
    desc = f"Guida rapida ai codici errore, spie lampeggianti, problemi di carica o flusso e ricambi OEM {item['codice_oem_batteria']} per {item['marca']} {item['modello']}."

    diag_rows = get_diagnostic_table_rows(item)
    rows_html = ""
    for err_name, cause_txt, fix_txt in diag_rows:
        rows_html += f"""
        <tr>
            <td class="py-3.5 px-4 font-bold text-red-800 bg-red-50/40 text-xs sm:text-sm">{html.escape(err_name)}</td>
            <td class="py-3.5 px-4 text-slate-700 text-xs sm:text-sm">{html.escape(cause_txt)}</td>
            <td class="py-3.5 px-4 font-semibold text-emerald-700 text-xs sm:text-sm">{html.escape(fix_txt)}</td>
        </tr>
        """

    faq_diag = [
        {
            "q": f"Perché {item['marca']} {item['modello']} segnala errore o perde prestazioni?",
            "a": f"{item['sintomo_guasto_ai']} Verifica subito lo stato del componente principale ({item['codice_oem_batteria']}) e la manutenzione di {item['consumabili_inclusi']}."
        },
        {
            "q": f"Come capisco se devo sostituire il componente principale o solo i consumabili su {item['modello']}?",
            "a": "Se il problema riguarda autonomia, carica o blocco meccanico centrale serve il ricambio OEM principale; se è solo un calo di resa o manutenzione ordinaria basta il kit consumabili."
        }
    ]

    schema_ctx = "https" + "://schema.org"
    schemas_graph = json.dumps({
        "@context": schema_ctx,
        "@graph": [
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": f["a"]}
                    }
                    for f in faq_diag
                ]
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Catalogo", "item": f"{DOMINIO_SITO}/"},
                    {"@type": "ListItem", "position": 2, "name": item["marca"], "item": f"{DOMINIO_SITO}/marca/{brand_slug}.html"},
                    {"@type": "ListItem", "position": 3, "name": item["modello"], "item": f"{DOMINIO_SITO}/modello/{item['id']}.html"},
                    {"@type": "ListItem", "position": 4, "name": "Diagnosi Errori", "item": f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"}
                ]
            }
        ]
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html",
        f'<script type="application/ld+json">{schemas_graph}</script>'
    )

    buttons_html = get_affiliate_buttons_block(item, amz_batt_url, eby_batt_url, amz_kit_url, eby_kit_url, btn_suffix="diag")
    related_html = get_related_grid(item, db)

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased pb-16 sm:pb-0">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        <nav class="flex items-center gap-2 text-xs font-medium text-slate-500 mb-5 overflow-x-auto whitespace-nowrap">
            <a href="/" class="hover:text-slate-900">Catalogo</a>
            <span>/</span>
            <a href="/marca/{brand_slug}.html" class="hover:text-emerald-700">{html.escape(item['marca'])}</a>
            <span>/</span>
            <a href="/modello/{item['id']}.html" class="hover:text-emerald-700">{html.escape(item['modello'])}</a>
            <span>/</span>
            <span class="text-slate-900 font-semibold">Diagnosi e Codici Errore</span>
        </nav>

        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 overflow-hidden mb-8">
            <div class="bg-slate-900 px-6 py-7 text-white border-b border-slate-800">
                <span class="inline-block bg-red-500/20 border border-red-400/30 text-red-300 text-xs font-bold px-3 py-1 rounded-full mb-3">
                    DIAGNOSI GUASTI &amp; CODICI ERRORE
                </span>
                <h1 class="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
                    Codici Errore, Spie e Problemi {html.escape(item['marca'])} {html.escape(item['modello'])}
                </h1>
                <p class="text-slate-300 text-sm mt-2 leading-relaxed">
                    Identifica subito la causa del blocco su {html.escape(item['marca'])} {html.escape(item['modello'])} e verifica il ricambio OEM corretto (<span class="font-mono text-emerald-400 font-bold">{html.escape(item['codice_oem_batteria'])}</span>).
                </p>
            </div>

            <div class="p-6 sm:p-8">
                <div class="p-4 rounded-xl bg-red-50 border border-red-200 mb-7">
                    <p class="text-xs font-bold uppercase tracking-wider text-red-700 mb-1">Sintomo Più Frequente Rilevato</p>
                    <p class="text-sm font-bold text-slate-900">{html.escape(item['sintomo_guasto_ai'])}</p>
                </div>

                <h2 class="text-lg font-extrabold text-slate-900 mb-3">Tabella Rapida Guasti e Soluzioni ({html.escape(item['modello'])})</h2>
                <div class="border border-slate-200 rounded-xl overflow-hidden mb-8">
                    <table class="w-full text-left">
                        <thead class="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
                            <tr>
                                <th class="py-3 px-4 font-bold">Segnale / Errore</th>
                                <th class="py-3 px-4 font-bold">Causa Probabile</th>
                                <th class="py-3 px-4 font-bold">Intervento Risolutivo</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y">
                            {rows_html}
                        </tbody>
                    </table>
                </div>

                <h2 class="text-lg font-extrabold text-slate-900 mb-3">Ricambi Compatibili Verificati per il Ripristino</h2>
                {buttons_html}

                <div class="flex flex-wrap items-center justify-between gap-3 p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <a href="/modello/{item['id']}.html" class="text-xs font-bold text-slate-800 hover:text-emerald-700">
                        &larr; Scheda Tecnica Completa {html.escape(item['modello'])}
                    </a>
                    <a href="/guida/sostituzione-batteria-{item['id']}.html" class="text-xs font-bold text-emerald-700 hover:underline">
                        Leggi la Guida di Smontaggio Passo-Passo &rarr;
                    </a>
                </div>
            </div>
        </div>

        <div>
            <h2 class="text-sm font-extrabold uppercase tracking-wider text-slate-500 mb-3">Altre Schede Verificate ({html.escape(item['marca'])})</h2>
            <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">
                {related_html}
            </div>
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
    {get_mobile_sticky_bar(item, amz_batt_url, amz_kit_url)}
    {COPY_OEM_SCRIPT}
</body>
</html>"""


def generate_methodology_page(brands_list, oem_list, total_models, today_str):
    title = f"Protocollo di Verifica Tecnica e Standard OEM - {NOME_PORTALE}"
    desc = "Come verifichiamo codici batteria OEM, voltaggio, tolleranze meccaniche e compatibilità BMS per robot aspirapolvere, tagliaerba, e-bike e macchine da caffè."
    head_html = get_head_assets(title, desc, f"{DOMINIO_SITO}/metodo-di-verifica.html")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-10">
        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 p-6 sm:p-8 space-y-6 text-sm text-slate-700 leading-relaxed">
            <div class="border-b border-slate-200 pb-5">
                <span class="text-xs font-bold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full">Qualità e Sicurezza Tecnica</span>
                <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-3">Protocollo di Verifica Tecnica {NOME_PORTALE}</h1>
                <p class="text-xs text-slate-500 mt-1">Archivio attivo: {total_models} modelli verificati &mdash; Aggiornato al {today_str}</p>
            </div>

            <p>Un errore nella scelta di un pacco batteria al litio (tensione errata o polarità invertita) o di una guarnizione in pressione può danneggiare irreversibilmente la scheda madre dell'apparecchio. Ogni scheda pubblicata su <strong>ricambirobotcheck.it</strong> segue un controllo strutturato su 4 livelli:</p>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div class="p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <h2 class="text-sm font-extrabold text-slate-900 mb-1">1. Tensione Nominale e Chimica Celle</h2>
                    <p class="text-xs text-slate-600">Incrocio dei Volt nominali (14.4V, 14.8V, 18V, 20V, 21.6V, 25.2V, 36V, 48V) e configurazione serie/parallelo (es. 4S1P, 4S2P, 10S4P) per garantire compatibilità con il caricabatterie originale.</p>
                </div>
                <div class="p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <h2 class="text-sm font-extrabold text-slate-900 mb-1">2. Tolleranze Meccaniche e Attacchi</h2>
                    <p class="text-xs text-slate-600">Verifica delle quote del vano (Lunghezza &times; Larghezza &times; Altezza in mm) e del sistema di fissaggio (es. attacco a viti vs sgancio rapido Click-in, slitte Hailong o PowerTube).</p>
                </div>
                <div class="p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <h2 class="text-sm font-extrabold text-slate-900 mb-1">3. Connettori e Protezione BMS</h2>
                    <p class="text-xs text-slate-600">Controllo della disposizione dei pin di potenza e dei sensori termici NTC per evitare blocchi da parte della centralina del robot o del display e-bike.</p>
                </div>
                <div class="p-4 rounded-xl bg-slate-50 border border-slate-200">
                    <h2 class="text-sm font-extrabold text-slate-900 mb-1">4. Codici Consumabili e Tenuta Idraulica</h2>
                    <p class="text-xs text-slate-600">Mappatura delle sigle OEM per filtri HEPA, panni rotanti, lame tagliaerba, filtri anticalcare e guarnizioni O-ring in silicone alimentare.</p>
                </div>
            </div>

            <section id="segnala" class="p-5 rounded-xl bg-emerald-50/70 border border-emerald-200 space-y-2">
                <h2 class="text-base font-extrabold text-emerald-950">Segnala una Correzione o Richiedi un Modello</h2>
                <p class="text-xs sm:text-sm text-slate-700">Hai trovato una variante di codice OEM sulla targhetta del tuo dispositivo oppure vuoi che aggiungiamo un nuovo modello al database? Scrivici indicando <strong>Marca, Modello esatto e sigla stampata sul ricambio originale</strong>:</p>
                <p class="pt-1"><a href="mailto:{CONTACT_EMAIL}" class="font-mono text-xs sm:text-sm font-bold text-emerald-800 underline">{CONTACT_EMAIL}</a></p>
            </section>
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_legal_page(brands_list, oem_list, today_str):
    title = f"Privacy Policy, Cookie e Note Legali - {NOME_PORTALE}"
    desc = "Informativa sulla privacy, cookie tecnici e trasparenza sull'affiliazione commerciale Amazon e eBay di RicambiRobot Check."
    head_html = get_head_assets(title, desc, f"{DOMINIO_SITO}/privacy-e-note-legali.html")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <main class="max-w-4xl mx-auto px-4 sm:px-6 py-10">
        <div class="bg-white rounded-2xl shadow-sm border border-slate-200/90 p-6 sm:p-8 space-y-6 text-sm text-slate-700 leading-relaxed">
            <div class="border-b border-slate-200 pb-5">
                <span class="text-xs font-bold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full">Trasparenza e Conformità</span>
                <h1 class="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-3">Privacy Policy, Cookie e Note Legali</h1>
                <p class="text-xs text-slate-500 mt-1">Ultimo aggiornamento: {today_str} &mdash; Dominio ufficiale: ricambirobotcheck.it</p>
            </div>

            <section class="space-y-2">
                <h2 class="text-base font-extrabold text-slate-900">1. Natura del Servizio</h2>
                <p><strong>{NOME_PORTALE}</strong> (<code>ricambirobotcheck.it</code>) è un archivio tecnico indipendente dedicato alla consultazione di specifiche elettriche, dimensioni, codici OEM e procedure di manutenzione per robot aspirapolvere, robot tagliaerba, scope elettriche, e-bike e macchine da caffè. Il portale non effettua vendita diretta di prodotti né gestisce pagamenti o spedizioni.</p>
            </section>

            <section class="space-y-2 p-4 rounded-xl bg-amber-50/70 border border-amber-200/80">
                <h2 class="text-base font-extrabold text-amber-950">2. Informativa sui Programmi di Affiliazione</h2>
                <p class="text-amber-950 font-semibold">In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.</p>
                <p class="text-slate-700">Il sito partecipa inoltre al programma di affiliazione <strong>eBay Partner Network</strong>. Alcuni pulsanti e collegamenti presenti nelle schede tecniche indirizzano verso le piattaforme Amazon.it ed eBay.it: se l'utente completa un acquisto dopo aver cliccato su tali collegamenti, il portale può ricevere una commissione pubblicitaria senza alcun costo aggiuntivo sul prezzo finale pagato dall'acquirente.</p>
            </section>

            <section class="space-y-2">
                <h2 class="text-base font-extrabold text-slate-900">3. Trattamento dei Dati Personali (GDPR - Reg. UE 2016/679)</h2>
                <p>La navigazione su <code>ricambirobotcheck.it</code> avviene senza richiesta di registrazione o moduli di contatto. L'infrastruttura di distribuzione (Cloudflare Pages) elabora esclusivamente i dati tecnici di connessione strettamente necessari per garantire la sicurezza e la corretta erogazione delle pagine web.</p>
            </section>

            <section class="space-y-2">
                <h2 class="text-base font-extrabold text-slate-900">4. Cookie Policy</h2>
                <p>Questo sito non installa cookie di profilazione proprietari né banner pubblicitari invasivi. Quando l'utente clicca volontariamente su un pulsante esterno verso <strong>Amazon.it</strong> o <strong>eBay.it</strong>, la piattaforma di destinazione può utilizzare cookie tecnici di attribuzione secondo le rispettive informative sulla privacy.</p>
            </section>

            <section class="space-y-2">
                <h2 class="text-base font-extrabold text-slate-900">5. Marchi Registrati ed Esclusione di Responsabilità</h2>
                <p>Tutti i nomi dei costruttori e dei modelli citati appartengono ai rispettivi legittimi proprietari e sono utilizzati esclusivamente a scopo descrittivo per identificare la compatibilità dei ricambi. Prima di installare qualsiasi componente, verificare sempre la corrispondenza del codice OEM e dei parametri elettrici sull'etichetta del proprio apparecchio.</p>
            </section>
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_brand_page(brand_info, brand_items, brands_list, oem_list, today_str):
    brand_name = brand_info["name"]
    brand_slug = brand_info["slug"]
    title = f"Ricambi {brand_name} Originali e Compatibili: Batterie, Filtri e Codici OEM ({today_str})"
    desc = f"Catalogo completo dei {len(brand_items)} modelli {brand_name} verificati: codici OEM, dimensioni, guida targhetta modello e prezzi ricambi."

    first_cat_slug = get_cat_group(brand_items[0]["categoria"]) if brand_items else "robot-aspirapolvere"
    serial_box = get_serial_finder_box(first_cat_slug, brand_name)

    cards_html = ""
    item_list_elements = []
    for idx, item in enumerate(brand_items, 1):
        item_list_elements.append({
            "@type": "ListItem",
            "position": idx,
            "name": f"{item['marca']} {item['modello']}",
            "url": f"{DOMINIO_SITO}/modello/{item['id']}.html"
        })
        cards_html += f"""
        <div class="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm flex flex-col justify-between">
            <div>
                <div class="flex items-center justify-between gap-2">
                    <span class="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full">{html.escape(item['categoria'])}</span>
                    <span class="text-[11px] text-slate-400">{html.escape(item['fascia_prezzo_ricambio'])}</span>
                </div>
                <h2 class="text-lg font-extrabold text-slate-900 mt-2.5">{html.escape(item['marca'])} {html.escape(item['modello'])}</h2>
                <p class="text-xs font-mono text-slate-600 mt-1.5">Cod. OEM: <strong>{html.escape(item['codice_oem_batteria'])}</strong></p>
                <p class="text-xs text-slate-500 mt-1">{html.escape(item['specifiche_batteria'])}</p>
            </div>
            <div class="mt-4 pt-3.5 border-t border-slate-100 flex items-center justify-between gap-2">
                <a href="/modello/{item['id']}.html" class="text-xs font-bold text-white bg-slate-900 hover:bg-emerald-600 px-3.5 py-2 rounded-lg transition">
                    Scheda Ricambi &rarr;
                </a>
                <a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-semibold text-slate-600 hover:text-slate-900">
                    Codici errore
                </a>
            </div>
        </div>
        """

    schema_ctx = "https" + "://schema.org"
    brand_schema = json.dumps({
        "@context": schema_ctx,
        "@type": "ItemList",
        "name": f"Ricambi {brand_name} Originali e Compatibili",
        "numberOfItems": len(brand_items),
        "itemListElement": item_list_elements
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/marca/{brand_slug}.html",
        f'<script type="application/ld+json">{brand_schema}</script>'
    )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <section class="bg-slate-950 text-white border-b border-slate-800 py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <nav class="text-xs text-slate-400 mb-3">
                <a href="/" class="hover:text-white">Catalogo Generale</a> / <span class="text-emerald-400 font-semibold">{html.escape(brand_name)}</span>
            </nav>
            <h1 class="text-2xl sm:text-4xl font-extrabold text-white">Ricambi {html.escape(brand_name)} Originali e Compatibili</h1>
            <p class="text-slate-400 text-sm sm:text-base mt-2 max-w-2xl">
                Seleziona il tuo modello {html.escape(brand_name)} tra i {len(brand_items)} dispositivi verificati per visualizzare blueprint tecnico, codice OEM equivalente e prezzi.
            </p>
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        {serial_box}
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {cards_html}
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_category_page(cat_slug, cat_meta, cat_items, brands_list, oem_list, today_str):
    title = f"{cat_meta['name']} - Archivio Tecnico OEM {today_str}"
    desc = cat_meta["desc"]

    cards_html = ""
    item_list_elements = []
    for idx, item in enumerate(cat_items, 1):
        item_list_elements.append({
            "@type": "ListItem",
            "position": idx,
            "name": f"{item['marca']} {item['modello']}",
            "url": f"{DOMINIO_SITO}/modello/{item['id']}.html"
        })
        cards_html += f"""
        <div class="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm flex flex-col justify-between">
            <div>
                <div class="flex items-center justify-between gap-2">
                    <span class="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full">{html.escape(item['marca'])}</span>
                    <span class="text-[11px] text-slate-400">{html.escape(item['fascia_prezzo_ricambio'])}</span>
                </div>
                <h2 class="text-base font-extrabold text-slate-900 mt-2.5">{html.escape(item['modello'])}</h2>
                <p class="text-xs font-mono text-slate-600 mt-1.5">OEM: <strong>{html.escape(clean_search_term(item['codice_oem_batteria']))}</strong></p>
                <p class="text-xs text-slate-500 mt-1">{html.escape(item['specifiche_batteria'])}</p>
            </div>
            <div class="mt-4 pt-3.5 border-t border-slate-100 flex items-center justify-between gap-2">
                <a href="/modello/{item['id']}.html" class="text-xs font-bold text-white bg-slate-900 hover:bg-emerald-600 px-3.5 py-2 rounded-lg transition">
                    Scheda &rarr;
                </a>
                <a href="/diagnosi/errori-{item['id']}.html" class="text-xs font-semibold text-slate-600 hover:text-slate-900">
                    Diagnosi errori
                </a>
            </div>
        </div>
        """

    schema_ctx = "https" + "://schema.org"
    cat_schema = json.dumps({
        "@context": schema_ctx,
        "@type": "ItemList",
        "name": cat_meta["name"],
        "numberOfItems": len(cat_items),
        "itemListElement": item_list_elements
    }, ensure_ascii=False)

    head_html = get_head_assets(
        html.escape(title),
        html.escape(desc),
        f"{DOMINIO_SITO}/categoria/{cat_slug}.html",
        f'<script type="application/ld+json">{cat_schema}</script>'
    )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <section class="bg-slate-950 text-white border-b border-slate-800 py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <nav class="text-xs text-slate-400 mb-3">
                <a href="/" class="hover:text-white">Catalogo Generale</a> / <span class="text-emerald-400 font-semibold">{cat_meta['short']}</span>
            </nav>
            <h1 class="text-2xl sm:text-4xl font-extrabold text-white">{cat_meta['name']}</h1>
            <p class="text-slate-400 text-sm sm:text-base mt-2 max-w-2xl">
                {cat_meta['desc']} ({len(cat_items)} modelli verificati).
            </p>
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {cards_html}
        </div>
    </main>

    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def generate_html_sitemap_page(brands_map, brands_list, oem_list, today_str):
    title = f"Mappa Completa del Catalogo Ricambi, Codici OEM e Guide ({today_str}) - {NOME_PORTALE}"
    desc = "Indice completo di tutte le schede tecniche OEM, codici ricambio, guide di sostituzione e diagnosi codici errore."

    oem_badges = "".join(
        [f'<a href="/codice/{o["slug"]}.html" class="font-mono text-xs bg-slate-50 hover:bg-emerald-50 text-slate-800 hover:text-emerald-800 border border-slate-200 px-2.5 py-1 rounded-lg transition">{html.escape(o["code"])} ({o["count"]})</a>' for o in oem_list]
    )

    sections_html = ""
    for b in brands_list:
        b_data = brands_map[b["slug"]]
        links_li = ""
        for it in b_data["items"]:
            links_li += f"""
            <li class="py-2 flex flex-col sm:flex-row sm:items-center justify-between gap-1 text-xs border-b border-slate-100 last:border-0">
                <a href="/modello/{it['id']}.html" class="font-semibold text-slate-800 hover:text-emerald-700 transition">
                    {html.escape(it['marca'])} {html.escape(it['modello'])} <span class="font-mono text-slate-400">({html.escape(clean_search_term(it['codice_oem_batteria']))})</span>
                </a>
                <div class="flex items-center gap-3 shrink-0">
                    <a href="/diagnosi/errori-{it['id']}.html" class="text-amber-700 hover:underline font-medium">Codici errore</a>
                    <a href="/guida/sostituzione-batteria-{it['id']}.html" class="text-emerald-700 hover:underline font-medium">Guida cambio &rarr;</a>
                </div>
            </li>
            """
        sections_html += f"""
        <div class="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm">
            <div class="flex items-center justify-between pb-3 mb-2 border-b border-slate-200">
                <h2 class="text-base font-extrabold text-slate-900">
                    <a href="/marca/{b['slug']}.html" class="hover:text-emerald-700 transition">{html.escape(b['name'])}</a>
                </h2>
                <span class="text-xs font-bold text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full">{b['count']} modelli</span>
            </div>
            <ul>{links_li}</ul>
        </div>
        """

    head_html = get_head_assets(title, desc, f"{DOMINIO_SITO}/mappa-completa.html")
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <section class="bg-slate-950 text-white border-b border-slate-800 py-10 px-4 sm:px-6">
        <div class="max-w-5xl mx-auto">
            <h1 class="text-2xl sm:text-4xl font-extrabold text-white">Indice Completo Schede Tecniche, Codici OEM e Guide</h1>
            <p class="text-slate-400 text-sm mt-2">Accesso diretto a tutte le schede compatibilità OEM, codici batteria/filtro e guide di manutenzione.</p>
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-5">
        <div id="codici-oem" class="bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm">
            <div class="flex items-center justify-between pb-3 mb-3 border-b border-slate-200">
                <h2 class="text-base font-extrabold text-slate-900">Archivio Codici Ricambio OEM ({len(oem_list)} sigle)</h2>
            </div>
            <div class="flex flex-wrap gap-2">
                {oem_badges}
            </div>
        </div>
        {sections_html}
    </main>

    {get_footer(brands_list, oem_list)}
</body>
</html>"""


def render_model_card(item, is_hot=False):
    cat_group = get_cat_group(item["categoria"])
    cat_meta = CATEGORIES_META[cat_group]
    cat_icon = get_category_icon_svg(cat_group, cls="w-3.5 h-3.5")
    search_blob = html.escape(f"{item['marca'].lower()} {item['modello'].lower()} {item['codice_oem_batteria'].lower()} {item['categoria'].lower()}")
    hot_badge = (
        '<span class="text-[10px] font-extrabold uppercase tracking-wider text-amber-800 bg-amber-100 px-2 py-0.5 rounded">Alta Richiesta</span>'
        if is_hot
        else f'<span class="text-[11px] font-semibold text-slate-400">{html.escape(item["fascia_prezzo_ricambio"])}</span>'
    )
    card_cls = "bestseller-card" if is_hot else "model-card"
    return f"""
    <a href="/modello/{item['id']}.html" class="{card_cls} group flex flex-col justify-between bg-white p-5 rounded-2xl border border-slate-200/90 shadow-sm hover:border-emerald-500 hover:shadow-lg hover:-translate-y-0.5 transition-all" data-cat="{cat_group}" data-search="{search_blob}">
        <div>
            <div class="flex items-center justify-between gap-2 mb-3">
                <span class="inline-flex items-center gap-1 text-[11px] font-bold border px-2.5 py-0.5 rounded-full {cat_meta['badge_cls']}">
                    {cat_icon}
                    <span>{html.escape(item['marca'])}</span>
                </span>
                {hot_badge}
            </div>
            <h3 class="text-base font-extrabold text-slate-900 group-hover:text-emerald-700 transition leading-snug">{html.escape(item['modello'])}</h3>
            <p class="text-xs text-slate-500 mt-1">{html.escape(item['categoria'])}</p>
        </div>
        <div class="mt-4 pt-3.5 border-t border-slate-100">
            <div class="flex items-center justify-between text-xs mb-2">
                <span class="text-slate-400 font-medium">Cod. OEM:</span>
                <span class="font-mono font-bold text-slate-800 bg-slate-100 px-2 py-0.5 rounded">{html.escape(clean_search_term(item['codice_oem_batteria']))}</span>
            </div>
            <div class="flex items-center justify-between text-xs font-bold text-emerald-600 group-hover:text-emerald-700">
                <span>Blueprint &amp; prezzo</span>
                <span>&rarr;</span>
            </div>
        </div>
    </a>
    """


def generate_index_page(db, brands_list, oem_list, today_str):
    bestsellers = [it for it in db if is_bestseller_item(it)][:24]
    bestseller_cards_html = "".join([render_model_card(it, is_hot=True) for it in bestsellers])
    all_cards_html = "".join([render_model_card(it, is_hot=False) for it in db])

    schema_ctx = "https" + "://schema.org"
    website_schema = json.dumps({
        "@context": schema_ctx,
        "@type": "WebSite",
        "name": NOME_PORTALE,
        "url": f"{DOMINIO_SITO}/",
        "inLanguage": "it-IT"
    }, ensure_ascii=False)

    extra_head = f"""<link rel="alternate" type="application/rss+xml" title="{NOME_PORTALE} RSS Feed" href="{DOMINIO_SITO}/feed.xml">
    <script type="application/ld+json">{website_schema}</script>"""

    head_html = get_head_assets(
        f"Ricambi Robot Originali e Compatibili ({today_str}) - Batterie, Filtri e Codici OEM | {NOME_PORTALE}",
        "Archivio tecnico ricambi robot aspirapolvere, tagliaerba, scope senza fili Dyson e Folletto, batterie e-bike e macchine da caffè. Verifica codice OEM, dimensioni e prezzi.",
        f"{DOMINIO_SITO}/",
        extra_head
    )

    brand_pills = "".join(
        [f'<a href="/marca/{b["slug"]}.html" class="bg-slate-900 hover:bg-emerald-600 text-slate-200 hover:text-white border border-slate-800 px-3 py-1 rounded-full transition">{html.escape(b["name"])} ({b["count"]})</a>' for b in brands_list[:12]]
    )

    oem_pills = "".join(
        [f'<a href="/codice/{o["slug"]}.html" class="font-mono bg-slate-900/80 hover:bg-emerald-600 text-emerald-300 hover:text-white border border-slate-800 px-2.5 py-0.5 rounded transition">{html.escape(o["code"])}</a>' for o in oem_list[:8]]
    )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
    {head_html}
</head>
<body class="bg-slate-100/80 text-slate-800 antialiased">
    {get_navbar(today_str)}

    <section class="bg-slate-950 text-white border-b border-slate-800">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 py-12 sm:py-16 text-center">
            <div class="inline-flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/25 text-emerald-300 text-xs font-bold px-3.5 py-1.5 rounded-full mb-5">
                <svg width="16" height="16" class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M2.166 4.999A11.954 11.954 0 0010 1.944 11.954 11.954 0 0017.834 5c.11.65.166 1.32.166 2.001 0 5.225-3.34 9.67-8 11.317C5.34 16.67 2 12.225 2 7c0-.682.057-1.35.166-2.001zm11.541 3.708a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>
                <span>{len(db)} MODELLI E {len(oem_list)} CODICI OEM VERIFICATI</span>
            </div>
            <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight text-white max-w-3xl mx-auto leading-tight">
                Ricambi Robot Originali e Compatibili: trova il codice esatto al 100%.
            </h1>
            <p class="text-slate-400 text-base sm:text-lg mt-4 max-w-2xl mx-auto">
                Controlla blueprint dimensionale, voltaggio e sigla OEM per robot aspirapolvere, tagliaerba, scope senza fili, batterie e-bike e macchine da caffè.
            </p>

            <div class="max-w-2xl mx-auto mt-8 relative">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <svg width="20" height="20" class="w-5 h-5 text-slate-400" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z"/></svg>
                </div>
                <input type="text" id="searchInput" onkeyup="filterModels()" placeholder="Cerca marca, modello o codice OEM (es. Roomba i7, Dreame L20, Dyson V11, DLSC002, WR141E)..." class="w-full pl-12 pr-5 py-4 rounded-2xl bg-white text-slate-900 font-medium text-sm sm:text-base shadow-xl">
            </div>

            <div class="flex flex-wrap justify-center gap-2 mt-4 text-[11px]">
                <span class="text-slate-500 py-1 font-semibold">Problemi frequenti:</span>
                <a href="/categoria/robot-aspirapolvere.html" class="bg-slate-900 hover:bg-slate-800 text-emerald-300 border border-slate-800 px-2.5 py-1 rounded-lg transition">Batteria non carica / Errore 5</a>
                <a href="/categoria/scope-senza-fili.html" class="bg-slate-900 hover:bg-slate-800 text-sky-300 border border-slate-800 px-2.5 py-1 rounded-lg transition">LED rosso Dyson / Autonomia</a>
                <a href="/categoria/robot-tagliaerba.html" class="bg-slate-900 hover:bg-slate-800 text-teal-300 border border-slate-800 px-2.5 py-1 rounded-lg transition">Lame e batterie tagliaerba</a>
                <a href="/categoria/batterie-ebike.html" class="bg-slate-900 hover:bg-slate-800 text-indigo-300 border border-slate-800 px-2.5 py-1 rounded-lg transition">Batterie E-Bike 36V / 48V</a>
                <a href="/categoria/macchine-caffe.html" class="bg-slate-900 hover:bg-slate-800 text-amber-300 border border-slate-800 px-2.5 py-1 rounded-lg transition">Infusore e O-Ring Caffè</a>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 max-w-3xl mx-auto mt-6 text-left">
                <div class="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center gap-3">
                    <span class="w-7 h-7 shrink-0 rounded-lg bg-emerald-500/15 text-emerald-400 font-bold text-xs flex items-center justify-center">1</span>
                    <div>
                        <p class="text-xs font-bold text-white">Sigle OEM &amp; Volt Verificati</p>
                        <p class="text-[11px] text-slate-400">Incrocio diretto con manuali tecnici</p>
                    </div>
                </div>
                <div class="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center gap-3">
                    <span class="w-7 h-7 shrink-0 rounded-lg bg-emerald-500/15 text-emerald-400 font-bold text-xs flex items-center justify-center">2</span>
                    <div>
                        <p class="text-xs font-bold text-white">Blueprint &amp; Calcolo mAh</p>
                        <p class="text-[11px] text-slate-400">Zero rischi per schede BMS e motori</p>
                    </div>
                </div>
                <div class="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center gap-3">
                    <span class="w-7 h-7 shrink-0 rounded-lg bg-emerald-500/15 text-emerald-400 font-bold text-xs flex items-center justify-center">3</span>
                    <div>
                        <p class="text-xs font-bold text-white">Confronto Prezzi Store</p>
                        <p class="text-[11px] text-slate-400">Verifica disponibilità Amazon ed eBay</p>
                    </div>
                </div>
            </div>

            <div class="flex flex-wrap justify-center gap-2 mt-5 text-xs">
                <span class="text-slate-500 py-1 font-medium">Cataloghi per marca:</span>
                {brand_pills}
            </div>

            <div class="flex flex-wrap justify-center items-center gap-2 mt-3 text-[11px]">
                <span class="text-slate-500 font-medium">Codici OEM popolari:</span>
                {oem_pills}
            </div>
        </div>
    </section>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 py-8">
        <section id="bestsellerSection" class="mb-10">
            <div class="flex flex-wrap items-center justify-between gap-2 mb-4">
                <div>
                    <span class="text-[11px] font-bold uppercase tracking-wider text-amber-700 bg-amber-100 px-2.5 py-0.5 rounded">Più Cercati in Italia</span>
                    <h2 class="text-xl font-extrabold text-slate-900 mt-1">Modelli Bestseller e Ricambi ad Alta Richiesta</h2>
                </div>
                <a href="#catalogoCompleto" class="text-xs font-bold text-emerald-700 hover:underline">Vedi tutti i {len(db)} modelli &darr;</a>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {bestseller_cards_html}
            </div>
        </section>

        <section id="catalogoCompleto">
            <div class="flex flex-wrap items-center justify-between gap-4 mb-5 pt-6 border-t border-slate-200">
                <div>
                    <h2 class="text-lg font-extrabold text-slate-900">Catalogo Completo Ricambi e Compatibilità</h2>
                    <p id="resultsCounter" class="text-xs font-semibold text-slate-500 mt-0.5">Visualizzati: {len(db)} modelli</p>
                </div>
                <div class="flex flex-wrap gap-2" id="catTabs">
                    <button type="button" onclick="setCategory('all', this)" class="cat-btn bg-slate-900 text-white text-xs font-bold px-3.5 py-2 rounded-xl shadow-sm transition">Tutti ({len(db)})</button>
                    <button type="button" onclick="setCategory('robot-aspirapolvere', this)" class="cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition">Robot Aspirapolvere</button>
                    <button type="button" onclick="setCategory('scope-senza-fili', this)" class="cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition">Scope Senza Fili</button>
                    <button type="button" onclick="setCategory('robot-tagliaerba', this)" class="cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition">Robot Tagliaerba</button>
                    <button type="button" onclick="setCategory('batterie-ebike', this)" class="cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition">Batterie E-Bike</button>
                    <button type="button" onclick="setCategory('macchine-caffe', this)" class="cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition">Macchine Caffè</button>
                </div>
            </div>

            <div id="modelsGrid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {all_cards_html}
            </div>
        </section>
    </main>

    {get_footer(brands_list, oem_list)}

    <script>
    let currentCat = 'all';

    function setCategory(cat, btn) {{
        currentCat = cat;
        document.querySelectorAll('.cat-btn').forEach(b => {{
            b.className = 'cat-btn bg-white text-slate-600 hover:bg-slate-50 border border-slate-200 text-xs font-bold px-3.5 py-2 rounded-xl transition';
        }});
        btn.className = 'cat-btn bg-slate-900 text-white text-xs font-bold px-3.5 py-2 rounded-xl shadow-sm transition';
        filterModels();
    }}

    function filterModels() {{
        const q = document.getElementById('searchInput').value.toLowerCase().trim();
        const bestSec = document.getElementById('bestsellerSection');
        if (bestSec) {{
            bestSec.style.display = (q === '' && currentCat === 'all') ? 'block' : 'none';
        }}
        const cards = document.querySelectorAll('#modelsGrid .model-card');
        let visible = 0;
        cards.forEach(card => {{
            const text = card.getAttribute('data-search');
            const cat = card.getAttribute('data-cat');
            const matchText = text.includes(q);
            const matchCat = (currentCat === 'all' || cat === currentCat);
            if (matchText && matchCat) {{
                card.style.display = 'flex';
                visible++;
            }} else {{
                card.style.display = 'none';
            }}
        }});
        document.getElementById('resultsCounter').textContent = 'Visualizzati: ' + visible + ' modelli';
    }}
    </script>
</body>
</html>"""


def ping_indexnow(url_list):
    host = DOMINIO_SITO.replace("https://", "").replace("http://", "").strip("/")
    payload = {
        "host": host,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{DOMINIO_SITO}/{INDEXNOW_KEY}.txt",
        "urlList": url_list[:10000]
    }
    try:
        res = requests.post(INDEXNOW_ENDPOINT, json=payload, timeout=15)
        print(f"[IndexNow] Ping inviato per {len(url_list)} URL -> HTTP {res.status_code}")
    except Exception as e:
        print(f"[IndexNow] Avviso invio: {e}")


def main():
    os.makedirs(os.path.join(OUTPUT_DIR, "modello"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "guida"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "diagnosi"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "marca"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "categoria"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "codice"), exist_ok=True)

    today_str = datetime.now().strftime("%d/%m/%Y")
    today_iso = datetime.now().strftime("%Y-%m-%d")
    rss_date = datetime.now().strftime("%a, %d %b %Y 03:00:00 +0000")

    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)

    brands_map = {}
    cats_map = {k: [] for k in CATEGORIES_META.keys()}
    oem_map = {}

    for item in db:
        b_name = item["marca"]
        b_slug = slugify(b_name)
        if b_slug not in brands_map:
            brands_map[b_slug] = {"name": b_name, "slug": b_slug, "items": []}
        brands_map[b_slug]["items"].append(item)

        c_slug = get_cat_group(item["categoria"])
        cats_map[c_slug].append(item)

        for c_info in extract_oem_codes(item["codice_oem_batteria"]):
            o_slug = c_info["slug"]
            if o_slug not in oem_map:
                oem_map[o_slug] = {"code": c_info["code"], "slug": o_slug, "items": []}
            if item not in oem_map[o_slug]["items"]:
                oem_map[o_slug]["items"].append(item)

    brands_list = sorted(
        [{"name": v["name"], "slug": v["slug"], "count": len(v["items"])} for v in brands_map.values()],
        key=lambda x: x["count"],
        reverse=True
    )

    oem_list = sorted(
        [{"code": v["code"], "slug": v["slug"], "count": len(v["items"])} for v in oem_map.values()],
        key=lambda x: (-x["count"], x["code"])
    )

    candidate_ai_models = discover_gemini_models()
    ai_calls = 0
    ai_stop_reason = ""
    consecutive_server_errors = 0
    ai_start_time = time.time()
    db_modified = False

    for item in db:
        needs_ai = (not item.get("ai_enriched", False)) or (not item.get("guida_passi_ai"))
        if needs_ai and ai_calls < MAX_AI_CALLS_PER_RUN and candidate_ai_models and not ai_stop_reason:
            if time.time() - ai_start_time > MAX_AI_SECONDS:
                ai_stop_reason = "Tempo massimo AI raggiunto (75s), riprovo stanotte."
                print(f"[AVVISO AI] {ai_stop_reason}")
            else:
                ai_res, status = call_gemini_ai(item, candidate_ai_models)
                if status == "ok" and ai_res and "nota_tecnica" in ai_res and "faq" in ai_res and "guida_passi" in ai_res and len(ai_res["guida_passi"]) >= 3:
                    consecutive_server_errors = 0
                    item["nota_tecnica_ai"] = ai_res["nota_tecnica"]
                    item["sintomo_guasto_ai"] = ai_res.get(
                        "sintomo_guasto",
                        f"Calo di autonomia o errore di funzionamento su {item['marca']} {item['modello']}."
                    )
                    item["faq_ai"] = ai_res["faq"]
                    item["guida_passi_ai"] = ai_res["guida_passi"]
                    item["ai_enriched"] = True
                    ai_calls += 1
                    db_modified = True
                elif status == "rate_limit":
                    ai_stop_reason = "Quota giornaliera esaurita (429), riprovo stanotte."
                    print(f"[AVVISO AI] {ai_stop_reason}")
                elif status == "server_error":
                    consecutive_server_errors += 1
                    if consecutive_server_errors >= 2:
                        ai_stop_reason = "Server Google AI momentaneamente sovraccarichi (503/Timeout), riprovo stanotte."
                        print(f"[AVVISO AI] {ai_stop_reason}")

        fb = get_fallback_content(item)
        if not item.get("nota_tecnica_ai"):
            item["nota_tecnica_ai"] = fb["nota_tecnica"]
        if not item.get("sintomo_guasto_ai"):
            item["sintomo_guasto_ai"] = fb["sintomo_guasto"]
        if not item.get("faq_ai"):
            item["faq_ai"] = fb["faq"]
        if not item.get("guida_passi_ai"):
            item["guida_passi_ai"] = fb["guida_passi"]

        page_html = generate_model_page(item, db, brands_list, oem_list, oem_map, today_str)
        with open(os.path.join(OUTPUT_DIR, "modello", f"{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(page_html)

        guide_html = generate_guide_page(item, db, brands_list, oem_list, today_str)
        with open(os.path.join(OUTPUT_DIR, "guida", f"sostituzione-batteria-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(guide_html)

        diag_html = generate_diagnosis_page(item, db, brands_list, oem_list, today_str)
        with open(os.path.join(OUTPUT_DIR, "diagnosi", f"errori-{item['id']}.html"), "w", encoding="utf-8") as out:
            out.write(diag_html)

    if db_modified:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
        print(f"[AI] Arricchiti con successo {ai_calls} modelli in database.json")

    for b_slug, b_data in brands_map.items():
        brand_html = generate_brand_page(b_data, b_data["items"], brands_list, oem_list, today_str)
        with open(os.path.join(OUTPUT_DIR, "marca", f"{b_slug}.html"), "w", encoding="utf-8") as out:
            out.write(brand_html)

    for c_slug, c_meta in CATEGORIES_META.items():
        cat_html = generate_category_page(c_slug, c_meta, cats_map[c_slug], brands_list, oem_list, today_str)
        with open(os.path.join(OUTPUT_DIR, "categoria", f"{c_slug}.html"), "w", encoding="utf-8") as out:
            out.write(cat_html)

    for o_slug, o_data in oem_map.items():
        oem_html = generate_oem_page(o_data, brands_list, oem_list, today_str)
        with open(os.path.join(OUTPUT_DIR, "codice", f"{o_slug}.html"), "w", encoding="utf-8") as out:
            out.write(oem_html)

    method_html = generate_methodology_page(brands_list, oem_list, len(db), today_str)
    with open(os.path.join(OUTPUT_DIR, "metodo-di-verifica.html"), "w", encoding="utf-8") as out:
        out.write(method_html)

    legal_html = generate_legal_page(brands_list, oem_list, today_str)
    with open(os.path.join(OUTPUT_DIR, "privacy-e-note-legali.html"), "w", encoding="utf-8") as out:
        out.write(legal_html)

    sitemap_html = generate_html_sitemap_page(brands_map, brands_list, oem_list, today_str)
    with open(os.path.join(OUTPUT_DIR, "mappa-completa.html"), "w", encoding="utf-8") as out:
        out.write(sitemap_html)

    index_html = generate_index_page(db, brands_list, oem_list, today_str)
    with open(os.path.join(OUTPUT_DIR, "index.html"), "w", encoding="utf-8") as out:
        out.write(index_html)

    all_urls = [
        f"{DOMINIO_SITO}/",
        f"{DOMINIO_SITO}/mappa-completa.html",
        f"{DOMINIO_SITO}/metodo-di-verifica.html",
        f"{DOMINIO_SITO}/privacy-e-note-legali.html",
    ]
    urls_xml = [
        f"<url><loc>{DOMINIO_SITO}/</loc><lastmod>{today_iso}</lastmod><priority>1.0</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/mappa-completa.html</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/metodo-di-verifica.html</loc><lastmod>{today_iso}</lastmod><priority>0.6</priority></url>",
        f"<url><loc>{DOMINIO_SITO}/privacy-e-note-legali.html</loc><lastmod>{today_iso}</lastmod><priority>0.4</priority></url>",
    ]
    rss_items = []

    for c_slug in CATEGORIES_META.keys():
        c_url = f"{DOMINIO_SITO}/categoria/{c_slug}.html"
        all_urls.append(c_url)
        urls_xml.append(f"<url><loc>{c_url}</loc><lastmod>{today_iso}</lastmod><priority>0.9</priority></url>")

    for b in brands_list:
        b_url = f"{DOMINIO_SITO}/marca/{b['slug']}.html"
        all_urls.append(b_url)
        urls_xml.append(f"<url><loc>{b_url}</loc><lastmod>{today_iso}</lastmod><priority>0.85</priority></url>")

    for o in oem_list:
        o_url = f"{DOMINIO_SITO}/codice/{o['slug']}.html"
        all_urls.append(o_url)
        urls_xml.append(f"<url><loc>{o_url}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")

    for item in db:
        page_url = f"{DOMINIO_SITO}/modello/{item['id']}.html"
        guide_url = f"{DOMINIO_SITO}/guida/sostituzione-batteria-{item['id']}.html"
        diag_url = f"{DOMINIO_SITO}/diagnosi/errori-{item['id']}.html"
        all_urls.extend([page_url, guide_url, diag_url])
        urls_xml.append(f"<url><loc>{page_url}</loc><lastmod>{today_iso}</lastmod><priority>0.8</priority></url>")
        urls_xml.append(f"<url><loc>{guide_url}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")
        urls_xml.append(f"<url><loc>{diag_url}</loc><lastmod>{today_iso}</lastmod><priority>0.75</priority></url>")

        safe_title = html.escape(f"Ricambi e Batteria {item['marca']} {item['modello']} ({item['codice_oem_batteria']})")
        safe_desc = html.escape(f"Specifiche verificate: {item['specifiche_batteria']}, misure {item['dimensioni_mm']}. Consumabili: {item['consumabili_inclusi']}.")
        rss_items.append(f"<item><title>{safe_title}</title><link>{page_url}</link><guid>{page_url}</guid><pubDate>{rss_date}</pubDate><description>{safe_desc}</description></item>")

    sitemaps_ns = "http" + "://www.sitemaps.org/schemas/sitemap/0.9"
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="{sitemaps_ns}">
{"".join(urls_xml)}
</urlset>"""
    with open(os.path.join(OUTPUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as out:
        out.write(sitemap_xml)

    feed_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>{html.escape(NOME_PORTALE)}</title>
<link>{DOMINIO_SITO}/</link>
<description>Aggiornamenti tecnici e compatibilità ricambi robot, aspirapolvere, e-bike e macchine da caffè.</description>
{"".join(rss_items)}
</channel>
</rss>"""
    with open(os.path.join(OUTPUT_DIR, "feed.xml"), "w", encoding="utf-8") as out:
        out.write(feed_xml)

    robots_txt = f"User-agent: *\nAllow: /\nSitemap: {DOMINIO_SITO}/sitemap.xml\n"
    with open(os.path.join(OUTPUT_DIR, "robots.txt"), "w", encoding="utf-8") as out:
        out.write(robots_txt)

    with open(os.path.join(OUTPUT_DIR, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf-8") as out:
        out.write(INDEXNOW_KEY)

    with open(os.path.join(OUTPUT_DIR, GOOGLE_VERIFICATION_FILE), "w", encoding="utf-8") as out:
        out.write(GOOGLE_VERIFICATION_CONTENT)

    with open(os.path.join(OUTPUT_DIR, "_redirects"), "w", encoding="utf-8") as out:
        out.write("[https://ricambi-robot.pages.dev/](https://ricambi-robot.pages.dev/)* [https://ricambirobotcheck.it/:splat](https://ricambirobotcheck.it/:splat) 301\n")

    ping_indexnow(all_urls)

    print(f"Portale generato con successo: {len(all_urls)} pagine totali indicizzabili ({len(oem_list)} pagine codice OEM).")


if __name__ == "__main__":
    main()
