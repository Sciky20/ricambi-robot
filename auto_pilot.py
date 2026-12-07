import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
import requests

# ==========================================
# AUTO-PILOT v4.3: MANUTENZIONE, SEO & CRESCITA
# ==========================================
DB_FILE = "database.json"
BACKUP_FILE = "database.backup.json"
THEME_FILE = "theme_config.json"
LOG_FILE = "EVOLUTION_LOG.md"
OUTPUT_DIR = "public"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

CATEGORIES_POOL = [
    (
        "Robot Aspirapolvere",
        "robot aspirapolvere e lavapavimenti con base autosvuotante usciti tra 2023 e 2026 (es. Dreame, Roborock, Ecovacs, Narwal, Eureka, Mova, Xiaomi, iRobot Roomba)"
    ),
    (
        "Scopa Senza Fili",
        "scope elettriche e lavapavimenti senza fili molto vendute in Italia (es. Dyson, Tineco, Dreame, Bissell, Shark, Rowenta, Samsung Jet, Hoover)"
    ),
    (
        "Lavavetri e Pulitori a Vapore",
        "lavavetri elettrici a batteria, lavapavimenti a vapore e smacchiatori portatili molto diffusi in Italia (es. Kärcher WV, Polti Vaporetto, Bissell SpotClean, Ariete, Vileda, Bosch GlassVAC)"
    ),
    (
        "Robot Tagliaerba",
        "robot tagliaerba automatici con o senza filo perimetrale (es. Worx Landroid, Husqvarna Automower, Gardena Sileno, Segway Navimow, Mammotion, Dreame, Stiga, Bosch Indego)"
    ),
    (
        "Batterie E-Bike",
        "batterie per bici elettriche e-bike 36V o 48V molto diffuse in Europa (es. Bosch PowerTube/PowerPack, Shimano Steps, Yamaha, Bafang, Engwe, Fiido, Nilox, Fantic, Eleglide)"
    ),
    (
        "Ricambi Macchine da Caffè",
        "macchine da caffè automatiche o manuali diffuse in Italia (es. De'Longhi Magnifica/Dinamica/Dedica, Philips LatteGo, Saeco, Gaggia, Krups, Siemens, Melitta)"
    )
]


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def get_seasonal_profile():
    """Adatta automaticamente priorità e messaggi SEO in base al mese corrente."""
    month = datetime.now().month
    if month in (3, 4, 5, 6):
        return {
            "stagione": "Primavera / Estate",
            "focus_categoria": "robot-tagliaerba",
            "banner_seo": "Speciale Manutenzione Stagionale: preparazione robot tagliaerba, lavavetri, batterie e-bike e pulizia approfondita.",
            "keyword_boost": "manutenzione stagionale primavera estate autonomia massima"
        }
    if month in (7, 8):
        return {
            "stagione": "Estate",
            "focus_categoria": "batterie-ebike",
            "banner_seo": "Speciale Mobilità & Giardino: batterie e-bike 36V/48V, caricabatterie e lame di ricambio.",
            "keyword_boost": "lunga autonomia protezione termica alte temperature"
        }
    return {
        "stagione": "Autunno / Inverno",
        "focus_categoria": "robot-aspirapolvere",
        "banner_seo": "Speciale Casa & Caffè: filtri HEPA, panni rotanti, batterie robot aspirapolvere, lavavetri e guarnizioni macchine da caffè.",
        "keyword_boost": "manutenzione invernale prestazioni pari al nuovo ricambi certificati"
    }


def discover_models():
    preferred = [
        "models/gemini-flash-latest",
        "models/gemini-2.5-flash",
        "models/gemini-2.0-flash",
    ]
    if not GEMINI_API_KEY:
        return []
    url = "https" + f"://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        available = {
            m.get("name", "")
            for m in res.json().get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])
        }
        chosen = [m for m in preferred if m in available]
        return chosen if chosen else preferred
    except Exception:
        return preferred


def heal_and_optimize_database(db):
    """Pulisce duplicati, normalizza campi e corregge query difettose."""
    healed_count = 0
    seen_ids = set()
    seen_models = set()
    cleaned_db = []

    required_defaults = {
        "codice_oem_batteria": "OEM-STD-01",
        "specifiche_batteria": "Standard OEM Verificato",
        "dimensioni_mm": "Standard vano originale",
        "consumabili_inclusi": "Filtri HEPA e accessori di manutenzione",
        "fascia_prezzo_ricambio": "25€ - 49€",
    }

    for raw in db:
        if not isinstance(raw, dict):
            healed_count += 1
            continue
        marca = str(raw.get("marca", "")).strip()
        modello = str(raw.get("modello", "")).strip()
        categoria = str(raw.get("categoria", "Robot Aspirapolvere")).strip()
        if not marca or not modello:
            healed_count += 1
            continue

        model_key = f"{marca.lower()}::{modello.lower()}"
        if model_key in seen_models:
            healed_count += 1
            continue
        seen_models.add(model_key)

        item_id = slugify(raw.get("id") or f"{marca}-{modello}")
        if item_id in seen_ids:
            item_id = f"{item_id}-{len(seen_ids) + 1}"
            healed_count += 1
        seen_ids.add(item_id)

        item = dict(raw)
        item["id"] = item_id
        item["marca"] = marca
        item["modello"] = modello
        item["categoria"] = categoria

        for k, default_val in required_defaults.items():
            if not str(item.get(k, "")).strip():
                item[k] = default_val
                healed_count += 1

        clean_mod = modello.split("/")[0].split("(")[0].strip()
        if not str(item.get("query_amazon", "")).strip():
            item["query_amazon"] = f"ricambi {marca} {clean_mod} filtri batteria"
            healed_count += 1
        if not str(item.get("query_ebay", "")).strip():
            item["query_ebay"] = f"ricambi {marca} {clean_mod}"
            healed_count += 1

        for q_key in ("query_amazon", "query_ebay"):
            orig_q = item[q_key]
            fixed_q = re.sub(r"[()\[\]/]+", " ", orig_q)
            fixed_q = re.sub(r"\s+", " ", fixed_q).strip()
            if fixed_q != orig_q:
                item[q_key] = fixed_q
                healed_count += 1

        cleaned_db.append(item)

    return cleaned_db, healed_count


def expand_catalog_with_ai(db, candidate_models, target_new=8):
    """Chiede a Gemini AI nuovi modelli reali con sigle specifiche molto cercate in Italia."""
    if not GEMINI_API_KEY or not candidate_models:
        return db, []

    day_idx = datetime.now().timetuple().tm_yday % len(CATEGORIES_POOL)
    cat_name, cat_desc = CATEGORIES_POOL[day_idx]
    existing_for_cat = [f"{x['marca']} {x['modello']}" for x in db if x["categoria"].lower() == cat_name.lower()]
    existing_sample = ", ".join(existing_for_cat[-50:])

    prompt = f"""
    Sei un esperto di ricambi tecnici e manutenzione elettrodomestici in Italia.
    Genera esattamente {target_new} NUOVI modelli reali e molto venduti appartenenti alla categoria "{cat_name}" ({cat_desc}).
    Privilegia sigle commerciali precise che gli utenti cercano su Google (es. modello esatto o serie con codice sottovariante).
    NON ripetere nessuno di questi modelli già presenti: {existing_sample}.

    Restituisci ESCLUSAMENTE un array JSON valido di oggetti con queste chiavi esatte (nessun testo extra o markdown):
    [
      {{
        "id": "marca-modello-slug",
        "marca": "Nome Marca",
        "modello": "Nome Modello Esatto",
        "categoria": "{cat_name}",
        "codice_oem_batteria": "Codice OEM reale o sigla ricambio principale",
        "specifiche_batteria": "Voltaggio e mAh/Ah reali (oppure '230V AC - Componente' se a filo)",
        "dimensioni_mm": "Misure reali in mm (es. 135 x 74 x 40 mm)",
        "consumabili_inclusi": "Lista filtri, panni, spazzole, labbri tergivetro, lame o guarnizioni compatibili",
        "fascia_prezzo_ricambio": "Fascia prezzo media in Euro (es. 29€ - 49€)",
        "query_amazon": "ricambi Marca Modello parole chiave pulite",
        "query_ebay": "ricambi Marca Modello"
      }}
    ]
    """

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }

    existing_keys = {f"{x['marca'].lower()}::{x['modello'].lower()}" for x in db}
    existing_ids = {x["id"] for x in db}
    added_names = []

    for model_name in candidate_models:
        url = "https" + f"://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent?key={GEMINI_API_KEY}"
        try:
            res = requests.post(url, json=payload, timeout=18)
            if res.status_code in (404, 429) or res.status_code >= 500:
                continue
            res.raise_for_status()
            raw_text = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()
            new_items = json.loads(raw_text)
            if not isinstance(new_items, list):
                continue

            for entry in new_items:
                if not isinstance(entry, dict):
                    continue
                marca = str(entry.get("marca", "")).strip()
                modello = str(entry.get("modello", "")).strip()
                if not marca or not modello:
                    continue
                m_key = f"{marca.lower()}::{modello.lower()}"
                m_id = slugify(f"{marca}-{modello}")
                if m_key in existing_keys or m_id in existing_ids:
                    continue
                entry["id"] = m_id
                entry["categoria"] = cat_name
                db.append(entry)
                existing_keys.add(m_key)
                existing_ids.add(m_id)
                added_names.append(f"{marca} {modello}")
            break
        except Exception as e:
            print(f"[AutoPilot AI] Tentativo su {model_name} saltato: {e}")
            continue

    return db, added_names


def refresh_stale_seo_entries(db, candidate_models, max_refresh=3):
    """Rigenera periodicamente i testi SEO dei modelli più vecchi per intercettare ricerche reali."""
    if not GEMINI_API_KEY or not candidate_models:
        return db, 0

    seasonal = get_seasonal_profile()
    refreshed = 0
    for item in db:
        if refreshed >= max_refresh:
            break
        if item.get("ai_enriched") and not item.get("seo_v2_refreshed"):
            prompt = f"""
            Ottimizza i testi tecnici SEO in italiano per {item['marca']} {item['modello']} ({item['categoria']}, codice OEM {item['codice_oem_batteria']}).
            Integra naturalmente parole chiave di ricerca reale ({seasonal['keyword_boost']}, prezzo, compatibilità, sostituzione, sigle varianti).
            Restituisci SOLO un JSON valido:
            {{
              "nota_tecnica": "Paragrafo tecnico di 65 parole chiaro e autorevole.",
              "sintomo_guasto": "Frase di 20 parole sul sintomo principale di guasto o usura."
            }}
            """
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"}
            }
            for model_name in candidate_models:
                url = "https" + f"://[generativelanguage.googleapis.com/v1beta/](https://generativelanguage.googleapis.com/v1beta/){model_name}:generateContent?key={GEMINI_API_KEY}"
                try:
                    res = requests.post(url, json=payload, timeout=12)
                    if res.status_code != 200:
                        continue
                    raw = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if raw.startswith("```"):
                        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL).strip()
                    data = json.loads(raw)
                    if data.get("nota_tecnica") and data.get("sintomo_guasto"):
                        item["nota_tecnica_ai"] = data["nota_tecnica"]
                        item["sintomo_guasto_ai"] = data["sintomo_guasto"]
                        item["seo_v2_refreshed"] = True
                        refreshed += 1
                        time.sleep(3.5)
                    break
                except Exception:
                    continue
    return db, refreshed


def run_pre_build():
    print("[AutoPilot] Avvio fase PRE-BUILD (Backup, Auto-Riparazione, Espansione Catalogo & SEO)...")
    shutil.copyfile(DB_FILE, BACKUP_FILE)

    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)

    db, healed_count = heal_and_optimize_database(db)
    models = discover_models()
    db, added_models = expand_catalog_with_ai(db, models, target_new=8)
    db, seo_refreshed = refresh_stale_seo_entries(db, models, max_refresh=3)

    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    seasonal = get_seasonal_profile()
    seasonal["ultimo_aggiornamento"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    seasonal["totale_modelli"] = len(db)
    with open(THEME_FILE, "w", encoding="utf-8") as f:
        json.dump(seasonal, f, ensure_ascii=False, indent=2)

    summary = {
        "healed": healed_count,
        "added": added_models,
        "seo_refreshed": seo_refreshed,
        "total_models": len(db),
        "season": seasonal["stagione"]
    }
    with open(".autopilot_state.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False)

    print(f"[AutoPilot] Completato pre-build: +{len(added_models)} modelli, {healed_count} correzioni, {seo_refreshed} SEO ottimizzati.")


def run_post_build():
    print("[AutoPilot] Avvio fase POST-BUILD (Controllo Qualità HTML, Sitemap Index & Link Interni)...")
    required_files = [
        os.path.join(OUTPUT_DIR, "index.html"),
        os.path.join(OUTPUT_DIR, "sitemap.xml"),
        os.path.join(OUTPUT_DIR, "sitemap-pagine.xml"),
        os.path.join(OUTPUT_DIR, "sitemap-codici-oem.xml"),
        os.path.join(OUTPUT_DIR, "sitemap-modelli.xml"),
        os.path.join(OUTPUT_DIR, "sitemap-diagnosi-guide.xml"),
        os.path.join(OUTPUT_DIR, "robots.txt"),
        os.path.join(OUTPUT_DIR, "mappa-completa.html"),
        os.path.join(OUTPUT_DIR, "404.html"),
    ]
    for rf in required_files:
        if not os.path.exists(rf) or os.path.getsize(rf) < 20:
            print(f"[ERRORE CRITICO] File mancante o vuoto: {rf}. Ripristino backup!")
            if os.path.exists(BACKUP_FILE):
                shutil.copyfile(BACKUP_FILE, DB_FILE)
            sys.exit(1)

    broken_links = []
    checked_pages = 0
    href_pattern = re.compile(r'href="(/[^"#?]*)"')

    for root, _, files in os.walk(OUTPUT_DIR):
        for fname in files:
            if not fname.endswith(".html"):
                continue
            checked_pages += 1
            fpath = os.path.join(root, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            for match in href_pattern.findall(content):
                rel_target = "index.html" if match == "/" else match.lstrip("/")
                target_path = os.path.join(OUTPUT_DIR, rel_target)
                if not os.path.exists(target_path):
                    broken_links.append(f"{fname} -> {match}")

    if broken_links:
        print(f"[AVVISO QA] Rilevati {len(broken_links)} link interni non validi: {broken_links[:5]}")
    else:
        print(f"[QA OK] Verificate {checked_pages} pagine HTML e 5 Sitemap XML: 0 link interni rotti.")

    state = {}
    if os.path.exists(".autopilot_state.json"):
        with open(".autopilot_state.json", "r", encoding="utf-8") as f:
            state = json.load(f)
        os.remove(".autopilot_state.json")

    if os.path.exists(BACKUP_FILE):
        os.remove(BACKUP_FILE)

    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    added_list = ", ".join(state.get("added", [])) or "Nessuno (database già aggiornato)"
    log_entry = (
        f"### Aggiornamento Automatico del {now_str}\n"
        f"- **Modelli totali in archivio:** {state.get('total_models', 'N/D')} ({checked_pages} pagine HTML verificate)\n"
        f"- **Nuovi modelli aggiunti dall'IA:** {added_list}\n"
        f"- **Auto-riparazioni dati/query:** {state.get('healed', 0)}\n"
        f"- **Schede ottimizzate lato SEO:** {state.get('seo_refreshed', 0)} (Assetto: {state.get('season', 'Standard')})\n"
        f"- **Integrità link interni:** {'OK (0 errori)' if not broken_links else str(len(broken_links)) + ' avvisi'}\n\n"
    )

    old_log = ""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            old_log = f.read()
    header = "# Registro Evoluzione Automatica - RicambiRobot Check\n\n"
    old_body = old_log.replace(header, "")
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(header + log_entry + old_body[:15000])


if __name__ == "__main__":
    if "--post-build" in sys.argv:
        run_post_build()
    else:
        run_pre_build()
