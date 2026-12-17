# RadiNet: HCMC Urban Flood Monitoring & Real-Time Data Pipeline

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-4.3%20KRaft-black.svg)](https://kafka.apache.org/)
[![Apache Spark](https://img.shields.io/badge/PySpark-Structured%20Streaming-E25A1C.svg)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta%20Lake-ACID%20MERGE-00ADD8.svg)](https://delta.io/)
[![Redis](https://img.shields.io/badge/Redis-Hot%20Serving%20Store-DC382D.svg)](https://redis.io/)
[![Dataset](https://img.shields.io/badge/Dataset-12%2C749%20Records%20(ASTE%20v4)-orange.svg)](data/processed/aste_v4_format/split_metadata.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An end-to-end real-time **Data Engineering & Urban Flood Monitoring** system built for **Ho Chi Minh City, Vietnam**. RadiNet ingests bursty flood reports from official portals and crowdsourced feeds, streams them through **Apache Kafka** and **PySpark Structured Streaming** into an idempotent **Delta Lake** lakehouse, resolves Vietnamese street/ward mentions via a local read-only **SQLite OpenStreetMap road index**, verifies reports against live weather and spatio-temporal consensus, and serves real-time heatmaps from **Redis** with automatic local failover.

---

## 1. Engineering Problem & Key Design Decisions

Monitoring tidal (*triều cường*) and heavy-rain urban flooding in Ho Chi Minh City from heterogeneous live feeds presents four core systems challenges:

1. **Bursty, Unreliable Ingestion & Duplicate Replay Risk**: Official feeds (Portal 1022, VOV) and social/news crawlers produce duplicate bursts and can outlive broker restarts.
   - *Design Choice*: Decoupled concurrent **16-worker** ingestion from stream processing via **Apache Kafka (KRaft)** using deterministic `canonical_id` keys, a Dead-Letter Queue (`social.flood.dlq`) for malformed payloads, and an atomic local JSONL spool fallback when Kafka is offline.
   - *Lakehouse Trade-off*: Used **Delta Lake ACID `MERGE`** on content-hashed `report_version` keys with **24-hour event-time watermarking** instead of raw appends/overwrites, trading slight merge overhead for idempotent mid-batch crash recovery and late-event handling.
2. **Low-Latency Map Reads vs. Cold Lakehouse Scans**: Serving real-time dashboard queries directly from Delta/Parquet causes unnecessary read latency and I/O contention.
   - *Design Choice*: Isolated the presentation tier (**CQRS read-only pattern**) onto **Redis** (Sorted Sets + GEO index, 24h TTL) backed by a 2-second in-memory snapshot cache and bounded `80 ms` socket probes that fail over automatically to atomic local JSON snapshots (`live_stream_state.json`) during Redis outages.
3. **External Geocoding Rate Limits & Administrative Reform**: Public geocoding APIs (e.g., Nominatim's 1 req/s policy) throttle real-time streams and fail under network outages, while legacy gazetteers miss Ho Chi Minh City's post-reform ward boundaries (Resolution 1685/NQ-UBTVQH15).
   - *Design Choice*: Replaced external geocoding calls on the hot path with a local read-only **SQLite OpenStreetMap road-network index** (`88,012` named road segments / `35,349` unique road names covering expanded HCMC — former HCMC, Bình Dương, Bà Rịa–Vũng Tàu, and Côn Đảo — alongside `168` official wards and `122` CSGT flood hotspots) performing offline bounding-box search, point-in-polygon admin checks, road-centerline snapping, and multi-tier `street -> ward -> city` fallback without concurrent write-lock contention.
4. **Noisy Crowdsourced Signals & Duplicate Alerts**: Social posts include spam, reposts of the same flooded corridor, and unverified claims.
   - *Design Choice*: Combined circuit-breaker polling, deterministic **400 m / 45-min spatio-temporal clustering**, and **Open-Meteo** rainfall cross-checks with shared in-flight request caching to suppress redundant external API calls and false alarms.

---

## 2. System Architecture

```text
Multi-Source Feeds (1022 Portal, VOV, YouTube, News RSS, Optional Apify / Simulation)
                                    │
                                    ▼
         [Concurrent 16-Worker Ingestion & Kafka Producer]
      (Schema validation -> DLQ | Durable local spool if Kafka offline)
                                    │
                                    ▼
                [Apache Kafka (KRaft, 3 Partitions)]
          Topics: social.live.raw | social.sim.raw | social.flood.dlq
                                    │
                                    ▼
                 [PySpark Structured Streaming Worker]
               (Checkpointed foreachBatch + 24h Watermark)
                     │                               │
                     ▼                               ▼
     [Offline Geo & Verification Engine]     [Delta Lake + Parquet Lakehouse]
     ├─ SQLite OSM Road Index (88,012 ways)  ├─ ACID MERGE (report_version hash)
     ├─ 168 Wards & 122 CSGT Hotspots        ├─ Hourly Rollup (24h Watermark)
     ├─ Open-Meteo Rain Check (Cached)       └─ Snappy Parquet Compaction Job
     └─ 400m/45m Spatio-Temporal Clusterer
                     │
                     ▼
        [Hot Serving Store: Redis 7.2] ──(Outage Failover)──> [Atomic Local JSON]
      (Sorted Sets + GEO + 24h TTL)                             (live_stream_state.json)
                     │
                     ▼
        [Read-Only Dashboard Server & Leaflet Heatmap (:8050)]
            (2s Snapshot Cache + Background Health Probes)
```

---

## 3. Verified Benchmarks & System Evaluation

All metrics below were measured directly on this repository's local Docker stack (**Kafka 4.3 KRaft**, **PySpark Structured Streaming + Delta Lake**, **Redis 7.2**) using reproducible scripts in `scripts/` and `tests/`:

| Benchmark / Verification | Scope & Workload | Measured Result | Reproducible Command |
| :--- | :--- | :--- | :--- |
| **Streaming Burst Load Test** | `10 events/s` for 120s + 30-event burst (`1,230` events, 3 Kafka partitions) merged into a `9,973`-row (`~10K`) Delta Lake table | **`1,230/1,230` unique events (`0` duplicates)**, **`10.87 s`** median batch, **`16.99 s`** P95 sink delay, **`21.67 s`** P95 checkpoint latency | `python scripts/pipeline/benchmark_structured_stream.py --seconds 120 --rate 10 --burst 30 --with-history` |
| **Crash-Replay & Redis Failover** | Fault injection before Delta & file sinks (uncommitted checkpoint), restart/replay, Redis stop -> file fallback -> Redis restore | **PASS** — `0` duplicate IDs across raw JSONL, normalized JSONL, Delta Lake, and Redis heatmap | `python scripts/pipeline/verify_stream_recovery.py` |
| **Dashboard Serving & Outage Failover** | 50 HTTP `GET /api/realtime-heatmap` requests (50 active events) + cold Redis-outage probes | **`2.77 ms`** median (`13.42 ms` P95) cached; **`7.25 ms`** median uncached Redis; **`98.65 ms`** median (`126.75 ms` max) failover to local JSON | `dashboard/server.py` (`/api/realtime-heatmap`) |
| **Offline OSM SQLite Geolocation** | Curated 16-report review sample + 8-report additional sample; 120 uncached offline SQLite lookups (`88,012` named ways) | **`18.63 ms`** median (`39.11 ms` P95) offline lookup; location level improved **`81.3% -> 100%`** on the 16-report review sample (`16/16`; `8/8` on additional sample) with **`0.0 m`** OSM polyline projection error | `python -m scripts.evaluate_geolocation data/processed/geolocation_review_sample.jsonl --index data/osm_named_roads.sqlite3 --baseline-results data/processed/geolocation_review_results.json` |
| **Automated Test Suite** | Pipeline unit tests, Spark 24h watermark integration test, and ASTE dataset integrity tests | **`70/70` PASS** (`47` pipeline/integration tests + `23` data-audit tests) | `SE363_RUN_SPARK_INTEGRATION=1 python -m unittest discover -s tests -v && python -m unittest scripts/test_aste_audit.py -v` |

> **Geolocation Scope Note**: The `16/16` (`81.3% -> 100%`) score and `0.0 m` centerline projection error apply specifically to the curated 16-report review benchmark against OSM road geometry. On unconstrained live social media posts, informal abbreviations (e.g., `NTMK`, `NVC`), long arterial roads lacking intersection/ward context, or newly built unnamed roads cannot always be pinpointed to an exact flooded segment; in those cases the resolver degrades safely to `ward` or `city` granularity and flags `resolution_reason = "road_unverified"` rather than placing a misleading pin.

---

## 4. Curated Vietnamese Flood Dataset (ASTE v4)

To support downstream Vietnamese flood location–severity extraction and alerting, an automated validation, normalization, and audit pipeline curates raw social and news corpora into **ASTE v4** (`data/processed/aste_v4_format/`):

| Metric | Value | Details |
| :--- | :--- | :--- |
| **Total Records** | **12,749** | Curated Vietnamese flood-event sentences (`master_v4_12k7_triplets.txt`) |
| **Total Structured Triplets** | **15,618** | Location / aspect–severity–polarity triplets (`1.23` triplets/record) |
| **Polarity Distribution** | `NEG`: **8,695** (55.7%) \| `POS`: **4,108** (26.3%) \| `NEU`: **2,815** (18.0%) | Balanced across active inundation, recovery signals, and hydrological alerts |
| **Stratified Splits (80/10/10)** | Train: **10,199** (`12,497` triplets) \| Dev: **1,275** (`1,562`) \| Test: **1,275** (`1,559`) | Seed `42`; verified **`0`** cross-split normalized-text or parent-ID overlap (`split_metadata.json`) |
| **Geospatial Grounding** | **168** official wards & **122** CSGT flood hotspots | Compliant with Resolution 1685/NQ-UBTVQH15 |

---

## 5. Quick Start & Reproducibility Guide

### 1. Environment Setup
Prerequisites: **Python 3.10+** and **Docker Desktop** (for Kafka KRaft + Redis).

```bash
# Clone the repository
git clone https://github.com/ThuanTran161/hcmc-urban-flood-monitor.git
cd hcmc-urban-flood-monitor

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

### 2. Start Infrastructure (Kafka KRaft & Redis)

```bash
docker compose -f bigdata/docker-compose.yml up -d
```

### 3. Run the Real-Time Pipeline

#### Option A: Simulation Mode (Offline Historical Flood Replay)
Replays verified historical flood episodes through Kafka, PySpark Structured Streaming, Delta Lake, Redis, and the dashboard:

```bash
python bigdata/run_streaming_pipeline.py --mode simulation
```

#### Option B: Live Streaming Mode
Starts the concurrent 16-worker free-source crawler (1022, VOV, YouTube, news RSS), Kafka, PySpark Structured Streaming, Redis, and the dashboard. Pass `--enable-ai` to start the optional AI microservice (`:8001`) or `--enable-apify` to enable optional Apify sources:

```bash
python bigdata/run_streaming_pipeline.py --mode live
```

Open the interactive real-time dashboard at **`http://localhost:8050`**.

### 4. Run Automated Tests & Benchmarks

```bash
# Run full pipeline test suite (including Spark 24h watermark integration test)
SE363_RUN_SPARK_INTEGRATION=1 python -m unittest discover -s tests -v

# Run ASTE v4 dataset validation & audit tests
python -m unittest scripts/test_aste_audit.py -v

# Run crash-recovery & Redis failover verification
python scripts/pipeline/verify_stream_recovery.py

# Run isolated Kafka -> Spark -> Delta burst load benchmark
python scripts/pipeline/benchmark_structured_stream.py --seconds 120 --rate 10 --burst 30 --with-history
```

---

## 6. Offline OpenStreetMap Road Location Resolution

Live and Simulation default to `data/osm_named_roads.sqlite3`, a local read-only SQLite database that Git ignores. Installations can set `RADINET_OSM_ROAD_INDEX` to a shared replacement path. Startup and `/api/metrics/system-health` report the index status, extract filename, and SHA-256 checksums for both the source PBF and SQLite database.

- **Reviewed OSM release**: `vietnam-261121.osm.pbf` (source SHA-256: `7c1eb2a9d37ba3bce4220c69da59f2c0affff12350168da8a86a02b80edb1ee2`; `88,012` named road ways / `35,349` unique names across expanded HCMC, Bình Dương, Bà Rịa–Vũng Tàu, and Côn Đảo).
- **Resolution hierarchy**: Representative pin snapped to the named OSM road centerline -> ward/commune representative point -> city reference. Without ward or reference context, the resolver falls back to a broader location when same-named OSM ways form geographically separate groups.
- **Simulation pin safety**: Simulation looks for its historical road among resolved mentions and retains the historical pin if the road cannot be verified or would move by more than `150 m`.
- **Rebuilding & evaluating the index**:
  ```bash
  # Build candidate SQLite index from Geofabrik Vietnam PBF extract (requires optional `osmium`)
  python -m scripts.build_osm_road_index path/to/vietnam-latest.osm.pbf --output candidate.sqlite3

  # Evaluate against manually labeled benchmark and baseline release
  python -m scripts.evaluate_geolocation data/processed/geolocation_review_sample.jsonl \
      --index candidate.sqlite3 \
      --baseline-results data/processed/geolocation_review_results.json
  ```
- **Optional Nominatim override**: Set `RADINET_NOMINATIM_SEARCH_URL` to a self-hosted Nominatim `/search` endpoint if continuous online geocoding is desired. When unconfigured or unreachable, the offline SQLite index, curated gazetteer, and administrative fallbacks operate with zero network dependency.
- Map data © OpenStreetMap contributors under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright) via [Geofabrik Vietnam](https://download.geofabrik.de/asia/vietnam/index.html). Public Nominatim restrictions are documented in the [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/).

---

## 7. Repository Structure

```text
hcmc-urban-flood-monitor/
├── bigdata/
│   ├── docker-compose.yml              # Kafka 4.3 KRaft, Kafka-UI, Redis 7.2
│   ├── run_streaming_pipeline.py       # End-to-end streaming orchestrator
│   ├── producers/
│   │   └── social_producer.py          # Data-contract Kafka producer + DLQ + local spool fallback
│   ├── streaming/
│   │   ├── structured_flood_stream.py  # PySpark Structured Streaming job (checkpointed foreachBatch)
│   │   ├── spark_flood_processor.py    # SHA-256 fingerprinting, verification, Redis & JSONL sinks
│   │   ├── hourly_report_counts.py     # Stateful 1-hour UTC rollup with 24h watermark
│   │   └── stream_storage.py           # Atomic file handoff & spool utilities (os.replace + fsync)
│   └── lakehouse/
│       ├── delta_reports.py            # Delta Lake ACID MERGE on report_version
│       └── compaction_job.py           # Snappy Parquet compaction + malformed JSONL quarantine
├── core/
│   ├── config.py                       # Global pipeline & crawler configuration
│   ├── gazetteer.py                    # 168-ward & 122-hotspot geospatial resolver
│   └── road_geometry.py                # Offline SQLite OSM bounding-box, polygon & centerline engine
├── pipeline/
│   ├── live_free_crawler.py            # 16-worker zero-cost multi-source crawler + circuit breakers
│   ├── event_processor.py              # Sanitization, freshness tiering & spam filtering
│   ├── spatio_temporal_clusterer.py    # Deterministic 400m / 45-min incident clustering
│   └── veracity_checker.py             # Multi-tier verification & cached Open-Meteo rain cross-check
├── dashboard/
│   ├── server.py                       # Read-only HTTP API server (Redis + 2s cache + JSON fallback)
│   └── index.html                      # Interactive real-time Leaflet heatmap & operations panel
├── data/
│   ├── csgt_122_flood_hotspots.json    # Verified coordinates for 122 HCMC flood hotspots
│   └── processed/
│       ├── aste_v4_format/             # Curated 12,749-record ASTE v4 dataset & zero-leakage splits
│       └── geolocation_review_sample.jsonl
├── scripts/
│   ├── build_osm_road_index.py         # Offline OSM PBF -> SQLite index builder
│   ├── evaluate_geolocation.py         # Geolocation accuracy & centerline error evaluator
│   ├── test_aste_audit.py              # 23 automated dataset integrity & schema audit tests
│   └── pipeline/
│       ├── benchmark_structured_stream.py  # Isolated Kafka -> Spark -> Delta load benchmark
│       └── verify_stream_recovery.py       # Crash-replay & Redis failover integration test
├── tests/                              # 47 automated pipeline, API, geo & Spark watermark tests
└── requirements.txt
```

---

## 8. Authors & Acknowledgments

- **Lead Data Engineer & Maintainer**: Tran Minh Thuan ([GitHub](https://github.com/ThuanTran161) · `tranminhthuan161@gmail.com`)
- **Research Group**: SE363 Research Team — University of Information Technology (UIT – VNU-HCM)
