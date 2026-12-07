import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
import requests

# ==========================================
# AUTO-PILOT v4.5: MANUTENZIONE, QA & CRESCITA
# ==========================================
DB_FILE = "database.json"
BACKUP_FILE = "database.backup.json"
THEME_FILE = "theme_config.json"
LOG_FILE = "EVOLUTION_LOG.md"
OUTPUT_DIR = "public"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

CATEGORIES_POOL = [
    ("Robot Aspirapolvere", "robot aspirapolvere e lavapavimenti con base autosvuotante (es. Dreame, Roborock, Ecovacs, Narwal, Xiaomi, iRobot Roomba)"),
    ("Scopa Senza Fili", "scope elettriche e lavapavimenti senza fili diffuse in Italia (es. Dyson, Tineco, Dreame, Rowenta, Samsung Jet, Hoover)"),
    ("Lavavetri e Pulitori a Vapore", "lavavetri elettrici e pulitori a vapore diffusi in Italia (es. Kärcher WV, Polti Vaporetto, Bissell SpotClean, Ariete, Bosch GlassVAC)"),
    ("Robot Tagliaerba", "robot tagliaerba automatici (es. Worx Landroid, Husqvarna Automower, Gardena Sileno, Segway Navimow, Mammotion, Bosch Indego)"),
    ("Batterie E-Bike", "batterie per bici elettriche 36V o 48V diffuse in Europa (es. Bosch PowerTube/PowerPack, Shimano Steps, Yamaha, Bafang, Engwe, Fiido, Eleglide)"),
    ("Ricambi Macchine da Caffè", "macchine da caffè automatiche o a capsule diffuse in Italia (es. De'Longhi Magnifica/Dinamica/Dedica, Nespresso Citiz/Pixie, Philips LatteGo, Saeco, Gaggia)")
]


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def get_seasonal_profile():
    month = datetime.now().month
    if month in (3, 4, 5, 6):
        return {"stagione": "Primavera / Estate", "focus_categoria": "robot-tagliaerba", "banner_seo": "Speciale Primavera: robot tagliaerba, lavavetri, batterie e-bike e filtri HEPA.", "keyword_boost": "manutenzione primavera estate"}
    if month in (7, 8):
        return {"stagione": "Estate", "focus_categoria": "batterie-ebike", "banner_seo": "Speciale Mobilità & Giardino: batterie e-bike 36V/48V e lame tagliaerba.", "keyword_boost": "lunga autonomia protezione termica"}
    return {"stagione": "Autunno / Inverno", "focus_categoria": "robot-aspirapolvere", "banner_seo": "Speciale Casa & Caffè: filtri HEPA, batterie robot, lavavetri e guarnizioni macchine da caffè.", "keyword_boost": "manutenzione invernale ricambi certificati"}


def discover_models():
    preferred = ["models/gemini-flash-latest", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    if not GEMINI_API_KEY:
        return []
    url = "https" + f"://[generativelanguage.googleapis.com/v1beta/models?key=](https://generativelanguage.googleapis.com/v1beta/models?key=){GEMINI_API_KEY}"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        available = {m.get("name", "") for m in res.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])}
        chosen = [m for m in preferred if m in available]
        return chosen if chosen else preferred
    except Exception:
        return preferred


def heal_and_optimize_database(db):
    healed, seen_ids, seen_models, cleaned = 0, set(), set(), []
    defaults = {"codice_oem_batteria": "OEM-STD-01", "specifiche_batteria": "Standard OEM Verificato", "dimensioni_mm": "Standard vano originale", "consumabili_inclusi": "Filtri HEPA e accessori di manutenzione", "fascia_prezzo_ricambio": "25€ - 49€"}
    for raw in db:
        if not isinstance(raw, dict):
            healed += 1
            continue
        marca = str(raw.get("marca", "")).strip()
        modello = str(raw.get("modello", "")).strip()
        categoria = str(raw.get("categoria", "Robot Aspirapolvere")).strip()
        if not marca or not modello:
            healed += 1
            continue
        m_key = f"{marca.lower()}::{modello.lower()}"
        if m_key in seen_models:
            healed += 1
            continue
        seen_models.add(m_key)
        item_id = slugify(raw.get("id") or f"{marca}-{modello}")
        if item_id in seen_ids:
            item_id = f"{item_id}-{len(seen_ids) + 1}"
            healed += 1
        seen_ids.add(item_id)
        item = dict(raw)
        item.update({"id": item_id, "marca": marca, "modello": modello, "categoria": categoria})
        for k, dv in defaults.items():
            if not str(item.get(k, "")).strip():
                item[k] = dv
                healed += 1
        clean_mod = modello.split("/")[0].split("(")[0].strip()
        primary_b = marca.split("/")[0].strip()
        if not str(item.get("query_amazon", "")).strip():
            item["query_amazon"] = f"ricambi {primary_b} {clean_mod}"
            healed += 1
        if not str(item.get("query_ebay", "")).strip():
            item["query_ebay"] = f"ricambi {primary_b} {clean_mod}"
            healed += 1
        for qk in ("query_amazon", "query_ebay"):
            fixed = re.sub(r"\s+", " ", re.sub(r"[()\[\]/]+", " ", item[qk])).strip()
            if fixed != item[qk]:
                item[qk] = fixed
                healed += 1
        cleaned.append(item)
    return cleaned, healed


def expand_catalog_with_ai(db, candidate_models, target_new=8):
    if not GEMINI_API_KEY or not candidate_models:
        return db, []
    day_idx = datetime.now().timetuple().tm_yday % len(CATEGORIES_POOL)
    cat_name, cat_desc = CATEGORIES_POOL[day_idx]
    existing_sample = ", ".join([f"{x['marca']} {x['modello']}" for x in db if x["categoria"].lower() == cat_name.lower()][-50:])
    prompt = f"""
    Sei un tecnico italiano di ricambi elettrodomestici. Genera {target_new} NUOVI modelli reali appartenenti a "{cat_name}" ({cat_desc}).
    NON ripetere: {existing_sample}.
    Restituisci SOLO un array JSON valido (senza barre '/' nei nomi modello):
    [{{"id":"marca-modello","marca":"Marca","modello":"Modello Esatto","categoria":"{cat_name}","codice_oem_batteria":"Codice OEM reale","specifiche_batteria":"Voltaggio e mAh o 230V AC","dimensioni_mm":"Misure in mm","consumabili_inclusi":"Lista ricambi separata da virgola","fascia_prezzo_ricambio":"29€ - 49€","query_amazon":"ricambi Marca Modello","query_ebay":"ricambi Marca Modello"}}]
    """
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
    existing_keys = {f"{x['marca'].lower()}::{x['modello'].lower()}" for x in db}
    existing_ids = {x["id"] for x in db}
    added = []
    for model_name in candidate_models:
        url = "https" + f"://[generativelanguage.googleapis.com/v1beta/](https://generativelanguage.googleapis.com/v1beta/){model_name}:generateContent?key={GEMINI_API_KEY}"
        try:
            res = requests.post(url, json=payload, timeout=18)
            if res.status_code != 200:
                continue
            raw_t = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if raw_t.startswith("```"):
                raw_t = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_t, flags=re.DOTALL).strip()
            items = json.loads(raw_t)
            if not isinstance(items, list):
                continue
            for entry in items:
                if not isinstance(entry, dict):
                    continue
                marca, modello = str(entry.get("marca", "")).strip(), str(entry.get("modello", "")).strip()
                if not marca or not modello:
                    continue
                mk, mid = f"{marca.lower()}::{modello.lower()}", slugify(f"{marca}-{modello}")
                if mk in existing_keys or mid in existing_ids:
                    continue
                entry["id"], entry["categoria"] = mid, cat_name
                db.append(entry)
                existing_keys.add(mk)
                existing_ids.add(mid)
                added.append(f"{marca} {modello}")
            break
        except Exception:
            continue
    return db, added


def run_pre_build():
    print("[AutoPilot] Avvio PRE-BUILD...")
    shutil.copyfile(DB_FILE, BACKUP_FILE)
    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)
    db, healed = heal_and_optimize_database(db)
    models = discover_models()
    db, added = expand_catalog_with_ai(db, models, target_new=8)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    seasonal = get_seasonal_profile()
    seasonal["ultimo_aggiornamento"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    seasonal["totale_modelli"] = len(db)
    with open(THEME_FILE, "w", encoding="utf-8") as f:
        json.dump(seasonal, f, ensure_ascii=False, indent=2)
    with open(".autopilot_state.json", "w", encoding="utf-8") as f:
        json.dump({"healed": healed, "added": added, "total_models": len(db), "season": seasonal["stagione"]}, f, ensure_ascii=False)
    print(f"[AutoPilot] Pre-build completato: +{len(added)} modelli, {healed} correzioni.")


def run_post_build():
    print("[AutoPilot] Avvio POST-BUILD (QA HTML, Sitemaps, llms.txt & Controllo Lingua)...")
    required = [
        os.path.join(OUTPUT_DIR, f)
        for f in ("index.html", "sitemap.xml", "sitemap-pagine.xml", "sitemap-codici-oem.xml", "sitemap-modelli.xml", "sitemap-diagnosi-guide.xml", "llms.txt", "llms-full.txt", "robots.txt", "mappa-completa.html", "404.html")
    ]
    for rf in required:
        if not os.path.exists(rf) or os.path.getsize(rf) < 20:
            print(f"[ERRORE CRITICO] File mancante: {rf}. Ripristino backup!")
            if os.path.exists(BACKUP_FILE):
                shutil.copyfile(BACKUP_FILE, DB_FILE)
            sys.exit(1)

    broken_links, double_parens, checked = [], 0, 0
    href_re = re.compile(r'href="(/[^"#?]*)"')
    for root, _, files in os.walk(OUTPUT_DIR):
        for fname in files:
            if not fname.endswith(".html"):
                continue
            checked += 1
            with open(os.path.join(root, fname), "r", encoding="utf-8") as f:
                content = f.read()
            if "((" in content:
                double_parens += 1
            for m in href_re.findall(content):
                rel = "index.html" if m == "/" else m.lstrip("/")
                if not os.path.exists(os.path.join(OUTPUT_DIR, rel)):
                    broken_links.append(f"{fname} -> {m}")

    print(f"[QA OK] {checked} pagine HTML verificate | Link rotti: {len(broken_links)} | Doppie parentesi: {double_parens}")
    state = {}
    if os.path.exists(".autopilot_state.json"):
        with open(".autopilot_state.json", "r", encoding="utf-8") as f:
            state = json.load(f)
        os.remove(".autopilot_state.json")
    if os.path.exists(BACKUP_FILE):
        os.remove(BACKUP_FILE)

    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    added_list = ", ".join(state.get("added", [])) or "Nessuno (database aggiornato)"
    entry = f"### Aggiornamento Automatico del {now_str}\n- **Modelli totali in archivio:** {state.get('total_models', 'N/D')} ({checked} pagine HTML verificate)\n- **Nuovi modelli aggiunti:** {added_list}\n- **Auto-riparazioni dati:** {state.get('healed', 0)}\n- **Controllo qualità HTML:** {'OK (0 errori)' if not broken_links and double_parens == 0 else 'Verificare avvisi'}\n\n"
    old_log = open(LOG_FILE, "r", encoding="utf-8").read() if os.path.exists(LOG_FILE) else ""
    header = "# Registro Evoluzione Automatica - RicambiRobot Check\n\n"
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(header + entry + old_log.replace(header, "")[:15000])


if __name__ == "__main__":
    if "--post-build" in sys.argv:
        run_post_build()
    else:
        run_pre_build()
