
import os, json, hashlib, uuid, datetime, random
from typing import Dict
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
TAXONOMY = json.load(open(os.path.join(DATA_DIR, "taxonomy.json"), "r"))

# load simple alias map
_alias_map = {}
_dish_map = {}
for d in TAXONOMY["dishes"]:
    _dish_map[d["id"]] = d
    _alias_map[d["name"].lower()] = d["id"]
    for a in d.get("aliases", []):
        _alias_map[a.lower()] = d["id"]

def find_canonical(raw_name: str):
    if not raw_name: 
        return None
    key = raw_name.strip().lower()
    dish_id = _alias_map.get(key)
    if dish_id:
        return _dish_map[dish_id]
    # simple fuzzy fallback: substring match
    for name, did in _alias_map.items():
        if key in name:
            return _dish_map[did]
    return None

def scale_macros(macros_per_100: Dict[str, float], grams: int):
    scaled = {}
    for k,v in macros_per_100.items():
        scaled[k] = round(v * grams / 100.0, 1)
    return scaled

def save_upload_file(file_bytes: bytes, filename: str):
    # create uploads/YYYY/MM
    now = datetime.datetime.utcnow()
    folder = os.path.join(os.path.dirname(__file__), "..", "uploads", f"{now.year}", f"{now.month:02d}")
    os.makedirs(folder, exist_ok=True)
    # hashed filename to avoid collisions
    h = hashlib.sha256(file_bytes).hexdigest()[:16]
    ext = os.path.splitext(filename)[1] or ".jpg"
    safe_name = f"{h}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(folder, safe_name)
    with open(path, "wb") as f:
        f.write(file_bytes)
    return path

def simulate_vision(image_bytes: bytes):
    # Return 1-2 random items from taxonomy with heuristics for grams
    dishes = TAXONOMY["dishes"]
    count = random.choice([1,1,2])
    picks = random.sample(dishes, k=count)
    res = []
    for d in picks:
        grams = random.randint(120, 400)
        confidence = round(random.uniform(0.6, 0.98), 2)
        tags = []
        if "salad" in d["name"].lower():
            tags.append("salad")
        res.append({
            "name": d["name"],
            "grams": grams,
            "confidence": confidence,
            "tags": tags
        })
    telemetry = {
        "time_ms": round(random.uniform(80, 250),1),
        "portion_source": "heuristic",
        "depth_coverage_pct": 0.0
    }
    return res, telemetry
