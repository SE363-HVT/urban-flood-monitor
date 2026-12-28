"""Additional controlled name lookup. No geodesic or independent field accuracy claims."""
from pathlib import Path
import hashlib
import json
import os
import random
from scripts import evaluate_geolocation as geo

here = Path(__file__).resolve().parent
source = Path("data/hcmc_168_administrative_units.json")
data = json.loads(source.read_text(encoding="utf-8-sig"))
assert len(data) == len({r["name"] for r in data}) == 168
seed = 20261228
sample = random.Random(seed).sample(data, 150)
rows = [dict(id=r["id"], ward=r["name"], level="ward",
             text=f'Ghi nhận ngập sau mưa tại {r["name"]}, TP.HCM.') for r in sample]
evaluated = geo.evaluate(rows, Path(os.environ["RADINET_OSM_ROAD_INDEX"]))
matches = []
for expected, pred in zip(rows, evaluated["predictions"], strict=True):
    assert expected["id"] == pred["id"]
    matches.append(dict(**expected, prediction=pred, correct=(
        pred["level"] == "ward" and geo.name_key(pred["ward"]) == geo.name_key(expected["ward"])
    )))
result = dict(seed=seed, source=str(source), sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              population=len(data), scope="Synthetic template using the internal administrative list",
              level_and_name=geo.wilson_ci(sum(x["correct"] for x in matches), len(matches)),
              metrics=evaluated["metrics_95ci"], rows=matches)
print(result["level_and_name"], [x["ward"] for x in matches if not x["correct"]][:12])
dest = here / "places150.json"
if dest.exists():
    assert json.loads(dest.read_bytes()) == json.loads(json.dumps(result))
else:
    with dest.open("x", encoding="utf8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
