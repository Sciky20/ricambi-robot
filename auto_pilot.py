import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from difflib import SequenceMatcher
import requests

DB_FILE = "database.json"
NET_RETRIES = 3  # tentativi per modello in caso di errore di rete/JSON
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

STOPWORDS_DEVICE = {
    "robot", "aspirapolvere", "lavapavimenti", "scopa", "elettrica",
    "senza", "fili", "cordless", "ciclonica", "ricambi", "kit",
    "nuovo", "nuova", "versione", "serie", "bot", "vacuum", "cleaner", "mop"
}


def strip_accents(text):
    norm = unicodedata.normalize("NFD", str(text))
    return "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")


def slugify(text):
    clean = strip_accents(text).lower()
    return re.sub(r"[^a-z0-9]+", "-", clean).strip("-")


def normalize_brand(brand):
    b = strip_accents(brand).lower().split("/")[0].strip()
    return re.sub(r"[^a-z0-9]+", " ", b).strip()


def canonical_device_tokens(marca, modello):
    b_norm = normalize_brand(marca)
    m_clean = strip_accents(modello).lower()
    m_clean = re.sub(r"\([^)]*\)", " ", m_clean)
    raw_tokens = re.findall(r"[a-z0-9]+", m_clean)
    brand_parts = set(b_norm.split())
    tokens = [t for t in raw_tokens if t not in brand_parts and t not in STOPWORDS_DEVICE]
    return b_norm, tokens


def is_duplicate_device(candidate, existing_records):
    cand_id = slugify(candidate.get("id") or f"{candidate['marca']}-{candidate['modello']}")
    cand_brand, cand_tokens = canonical_device_tokens(candidate["marca"], candidate["modello"])
    cand_key = f"{cand_brand}::{' '.join(cand_tokens)}"
    cand_str = " ".join(cand_tokens)
    cand_set = set(cand_tokens)

    for rec in existing_records:
        if cand_id == rec["id"]:
            return True, f"ID identico ({cand_id})"
        if cand_key == rec["canonical_key"]:
            return True, f"Chiave canonica identica ({cand_key})"

        if cand_brand == rec["brand_norm"]:
            rec_str = rec["model_str"]
            rec_set = rec["model_set"]
            seq_ratio = SequenceMatcher(None, cand_str, rec_str).ratio()
            if seq_ratio >= 0.88:
                return True, f"Modello troppo simile ({cand_str} ~ {rec_str}, {seq_ratio:.2f})"
            if cand_set and rec_set and cand_set == rec_set:
                return True, f"Token identici ({cand_str})"

    return False, ""


def validate_device_specs(item):
    required_keys = {
        "marca", "modello", "categoria", "codice_oem",
        "spazzola_principale", "filtro_hepa", "sacchetti_panni",
        "batteria_specifiche", "avviso_compatibilita",
        "fascia_prezzo_kit", "fascia_prezzo_batteria"
    }
    if not isinstance(item, dict) or not required_keys.issubset(item.keys()):
        return False, "Campi obbligatori mancanti"

    for k in required_keys:
        if not isinstance(item[k], str) or len(item[k].strip()) < 2:
            return False, f"Campo vuoto o non valido: {k}"

    batt_str = item["batteria_specifiche"].strip()
    hepa_str = item["filtro_hepa"].strip()
    price_kit = item["fascia_prezzo_kit"].strip()

    if not re.search(r"(\d{2}(?:[.,]\d)?\s*V|\d{4,5}\s*mAh)", batt_str, re.IGNORECASE):
        return False, f"Specifiche batteria V/mAh non valide: {batt_str}"

    if not re.search(r"(hepa|e11|e12|h13|h14|lavabile|filtro)", hepa_str, re.IGNORECASE):
        return False, f"Specifica filtro HEPA non chiara: {hepa_str}"

    if "€" not in price_kit or not re.search(r"\d+", price_kit):
        return False, f"Fascia prezzo kit non valida: {price_kit}"

    return True, "OK"


def discover_models():
    preferred = ["models/gemini-flash-latest", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    if not GEMINI_API_KEY:
        return []
    url = "https" + "://generativelanguage.googleapis.com/v1beta/models"
    try:
        res = requests.get(url, headers={"x-goog-api-key": GEMINI_API_KEY}, timeout=10)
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


def fetch_batch(existing_names, candidate_models, focus_hint):
    if not GEMINI_API_KEY or not candidate_models:
        return []
    prompt = f"""
    Sei un tecnico esperto di ricambi per robot aspirapolvere e scope elettriche in Italia.
    Genera esattamente 6 NUOVI dispositivi ({focus_hint}) molto diffusi in Italia NON presenti in questo elenco:
    {', '.join(existing_names[-160:])}

    REGOLE TASSATIVE:
    - Non generare duplicati di modelli già elencati (mantieni però distinte varianti tecniche reali come Pro, Ultra, Max, Omni).
    - Nelle categorie usa solo una di queste: "Robot Aspirapolvere con Base Autosvuotante", "Robot Aspirapolvere e Lavapavimenti", "Scope Elettriche Senza Fili", "Lavapavimenti".
    - Restituisci SOLO un array JSON valido di 6 oggetti con queste chiavi esatte:
    [
      {{
        "id": "slug-marca-modello",
        "marca": "Marca",
        "modello": "Modello Esatto",
        "categoria": "Robot Aspirapolvere con Base Autosvuotante",
        "codice_oem": "Sigla scocca o serie",
        "spazzola_principale": "Rullo principale + spazzole laterali",
        "filtro_hepa": "Filtro HEPA E11 o H13 lavabile",
        "sacchetti_panni": "Sacchetti polvere base + panni in microfibra",
        "batteria_specifiche": "14.4V 5200mAh Li-Ion",
        "avviso_compatibilita": "Avviso tecnico specifico su varianti serie, collare sacchetto o attacco panni.",
        "fascia_prezzo_kit": "€19 - €34",
        "fascia_prezzo_batteria": "€34 - €56"
      }}
    ]
    """
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
    for model_name in candidate_models:
        url = "https" + f"://generativelanguage.googleapis.com/v1beta/{model_name}:generateContent"
        for attempt in range(1, NET_RETRIES + 1):
            try:
                res = requests.post(
                    url,
                    headers={"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"},
                    json=payload,
                    timeout=25
                )
                if res.status_code == 404:
                    break  # modello non disponibile: passa al successivo
                if res.status_code == 429 or res.status_code >= 500:
                    raise requests.RequestException(f"HTTP {res.status_code}")
                res.raise_for_status()
                data = parse_gemini_json(res.json())
                if data:
                    return data
                print(f"[AutoPilot] Risposta vuota o non valida da {model_name} (tentativo {attempt})")
            except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as e:
                print(f"[AutoPilot] Errore su {model_name} (tentativo {attempt}/{NET_RETRIES}): {e}")
            if attempt < NET_RETRIES:
                time.sleep(2 ** attempt)
    return []


def parse_gemini_json(payload):
    """Estrae una lista di dict dalla risposta Gemini; solleva ValueError se malformata."""
    parts = payload["candidates"][0]["content"]["parts"]
    raw = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL).strip()
    data = json.loads(raw)  # JSONDecodeError e' una ValueError
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                data = v
                break
    if not isinstance(data, list):
        raise ValueError("la risposta non contiene una lista di veicoli")
    return [x for x in data if isinstance(x, dict)]


def load_db():
    """Carica database.json; interrompe l'esecuzione se illeggibile o con struttura inattesa (mai sovrascriverlo)."""
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            db = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"[AutoPilot] database.json illeggibile ({e}): interrotto senza modifiche.")
    if not isinstance(db, list) or not all(isinstance(x, dict) for x in db):
        sys.exit("[AutoPilot] database.json con struttura inattesa: interrotto senza modifiche.")
    return db


def save_db_safely(db):
    """Valida il database, poi scrive in modo atomico (file temporaneo + replace) con backup .bak."""
    ids = [x["id"] for x in db if x.get("id")]
    if len(ids) != len(set(ids)):
        raise ValueError("ID duplicati nel database")
    payload = json.dumps(db, ensure_ascii=False, indent=2)
    json.loads(payload)  # round-trip
    shutil.copyfile(DB_FILE, DB_FILE + ".bak")
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(payload)
    os.replace(tmp, DB_FILE)


def build_and_audit(rebuild=True):
    """Rigenera il sito e lancia audit_site.py. Ritorna True se tutto e' pulito."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cmd in (([sys.executable, "build_site.py"] if rebuild else []), [sys.executable, "audit_site.py"]):
        if not cmd:
            continue
        r = subprocess.run(cmd, cwd=here)
        if r.returncode != 0:
            print(f"[AutoPilot] {' '.join(cmd[1:])} fallito (exit {r.returncode}).")
            return False
    try:
        import xml.etree.ElementTree as ET
        ET.parse(os.path.join(here, "public", "sitemap.xml"))
    except Exception as e:
        print(f"[AutoPilot] sitemap.xml non valida: {e}")
        return False
    return True


def build_existing_index(db):
    records = []
    for x in db:
        marca = x.get("marca", x.get("brand", "Robot"))
        modello = x.get("modello", x.get("model", ""))
        vid = x.get("id") or slugify(f"{marca}-{modello}")
        b_norm, toks = canonical_device_tokens(marca, modello)
        records.append({
            "id": vid,
            "brand_norm": b_norm,
            "canonical_key": f"{b_norm}::{' '.join(toks)}",
            "model_str": " ".join(toks),
            "model_set": set(toks),
        })
    return records


def main():
    if "--post-build" in sys.argv:  # compat. con vecchio workflow: solo controllo qualita'
        sys.exit(0 if build_and_audit(rebuild=False) else 1)
    db = load_db()

    existing_records = build_existing_index(db)
    existing_names = [f"{x.get('marca', '')} {x.get('modello', '')}".strip() for x in db]
    models = discover_models()

    added = 0
    skipped_dup = 0
    skipped_invalid = 0

    for hint in [
        "robot aspirapolvere e lavapavimenti Roborock, Dreame, Ecovacs, Narwal, Roomba, Xiaomi venduti in Italia",
        "scope elettriche senza fili e lavapavimenti Dyson, Tineco, Dreame H-series, Bissell, Rowenta, Hoover venduti in Italia"
    ]:
        try:
            batch = fetch_batch(existing_names, models, hint)
        except Exception as e:  # nessun errore imprevisto deve interrompere il run
            print(f"[AutoPilot] Batch saltato per errore imprevisto: {e}")
            batch = []
        for item in batch:
            try:
                is_valid, reason_val = validate_device_specs(item)
            except Exception as e:
                is_valid, reason_val = False, f"validazione fallita ({e})"
            if not is_valid:
                skipped_invalid += 1
                print(f"[Validatore] Scartato ({item.get('marca', '?')} {item.get('modello', '?')}): {reason_val}")
                continue

            vid = slugify(item.get("id") or f"{item['marca']}-{item['modello']}")
            if not vid:
                skipped_invalid += 1
                continue
            item["id"] = vid

            is_dup, reason_dup = is_duplicate_device(item, existing_records)
            if is_dup:
                skipped_dup += 1
                print(f"[Anti-Doppione] Bloccato: {reason_dup}")
                continue

            db.append(item)
            b_norm, toks = canonical_device_tokens(item["marca"], item["modello"])
            existing_records.append({
                "id": vid,
                "brand_norm": b_norm,
                "canonical_key": f"{b_norm}::{' '.join(toks)}",
                "model_str": " ".join(toks),
                "model_set": set(toks),
            })
            existing_names.append(f"{item['marca']} {item['modello']}")
            added += 1
        time.sleep(3.5)

    if added > 0:
        try:
            save_db_safely(db)
        except Exception as e:
            sys.exit(f"[AutoPilot] Scrittura database annullata ({e}): database.json invariato.")

    print(
        f"[AutoPilot Robot v3.0] Aggiunti: {added} | Doppioni bloccati: {skipped_dup} | "
        f"Errori tecnici scartati: {skipped_invalid} | Totale catalogo: {len(db)}."
    )

    if "--no-build" in sys.argv:
        return
    # Build + audit prima del commit: se falliscono si ripristina il database e si esce con errore (il workflow non committa).
    if not build_and_audit():
        if added > 0 and os.path.isfile(DB_FILE + ".bak"):
            shutil.copyfile(DB_FILE + ".bak", DB_FILE)
            print("[AutoPilot] database.json ripristinato dal backup.")
        sys.exit(1)
    print("[AutoPilot] Build e audit OK: pronto per il commit.")


if __name__ == "__main__":
    main()
