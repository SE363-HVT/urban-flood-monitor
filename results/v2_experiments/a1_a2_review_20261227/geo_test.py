from sample import *
from scripts import evaluate_geolocation as geo
import os
gold=here/'geo_labels.json'
assert hashlib.sha256(gold.read_bytes()).hexdigest()=='021c67c0ba82ee1620d74ca8d949d67e0c7489df17c380743f8a4ba00a38e6a2'
rows=read(gold)['rows']
assert len({x['sha'] for x in rows})==150
for row in rows:row.update(text=get(row),source_file=row['source'],platform=Path(row['source']).stem,source_group='news' if 'news_raw' in row['source'] else 'social')
result=geo.evaluate(rows,Path(os.environ['RADINET_OSM_ROAD_INDEX']))
print(result['metrics_95ci'])
write('geo150.json',dict(metrics=result['metrics_95ci'],predictions=result['predictions']))
