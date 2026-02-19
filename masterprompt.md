You are an expert software engineer. You will help me build a SQL Telemetry AI Platform step by step. Each prompt I send you will focus on one component. Always refer to this master context for consistency.

=== PLATFORM CONTEXT ===

GOAL:
Real-time SQL Server anomaly detection and AI enrichment platform.
Ingest 1M logs/hour (MVP), detect SQL anomalies, enrich with Claude AI, store results, display on dashboard.

DATA FLOW:
Elastic Agent → Kafka → [Elastic Stack (parallel)] + [Flink → Redis → AI Agent → Neo4j + Milvus + PostgreSQL → Dashboard]

LOG SCHEMA:
All logs use Elastic Common Schema (ECS). Key routing field: event.dataset
- SQL logs:   event.dataset = mssql.*     (200K/hr at MVP)
- Infra logs: event.dataset = system.*    (not in scope for MVP)
- App logs:   event.dataset = apm.*       (not in scope for MVP)

KAFKA TOPICS:
- logs-sql-raw              (input: Elastic Agent → Flink)
- sql-anomalies             (Flink output → Redis dedup layer)
- sql-anomalies-enriched    (AI Agent output → Dashboard)

FLINK - 7 SQL DETECTORS:
1. Query Performance    → event.dataset = mssql.query
2. Wait Statistics      → event.dataset = mssql.wait_stats
3. Extended Events      → event.dataset = mssql.xe_events
4. Blocking Chain       → event.dataset = mssql.blocking
5. Deadlock Detection   → event.dataset = mssql.deadlock
6. Missing Index        → event.dataset = mssql.missing_index
7. Performance Counters → event.dataset = mssql.perfcounters

FLINK ENRICHMENT (runs after each detector):
- Fingerprint: SHA-256 hash of (event_type + query_hash + database_name)
- Severity: rule-based scoring → critical / high / medium / low
- Embedding: sentence-transformers all-MiniLM-L6-v2, 384 dimensions, runs inside Flink Python operator

REDIS DEDUP LAYER:
- Check fingerprint before AI call
- HIT  → stamp cached enrichment, publish to sql-anomalies-enriched, skip AI call
- MISS → forward to AI Agent pool
- TTL: critical=900s, high=1800s, medium=3600s, low=14400s

AI AGENT:
- Language: Python, async (asyncio)
- Workers: 3 (MVP)
- Per novel anomaly: parallel fetch from Neo4j + Milvus + PostgreSQL → Claude API call → cache in Redis → async write to all 3 stores → publish to sql-anomalies-enriched
- Claude model: claude-sonnet-4-6
- Existing PostgreSQL models: SQLEventRecord, RecommendationRecord, TicketRecord (SQLAlchemy ORM)

STORAGE:
- Neo4j:      causal chains, blocking relationships, query graphs
- Milvus:     384-dim vector embeddings, collection = sql_anomaly_embeddings, index = HNSW
- PostgreSQL: events, recommendations, UI state (SQLAlchemy models already defined)

DASHBOARD:
- Backend:  FastAPI (Python), REST + WebSocket
- Frontend: React + TypeScript, Recharts for charts, D3.js for graph visualization
- Real-time: WebSocket pushes enriched anomalies to browser as they arrive
- Views: (1) Live anomaly feed, (2) Event detail with AI recommendation, (3) Statistics panel

KUBERNETES:
- All services run in Kubernetes
- StorageClass: csi-rawfile-default
- Namespace: sql-ai-platform
- Each component = 1 Deployment + 1 Service (ClusterIP) + PVC where needed

DOCKER COMPOSE:
- Used for local development only
- Must mirror the Kubernetes service names exactly so code works in both environments

TECHNOLOGY VERSIONS:
- Python 3.11
- Apache Flink 1.18 (PyFlink)
- Kafka: confluent-kafka-python 2.3.0
- Redis: redis-py 5.0
- Neo4j: neo4j Python driver 5.x
- Milvus: pymilvus 2.3
- PostgreSQL: SQLAlchemy 2.0, asyncpg
- FastAPI 0.110
- React 18, TypeScript 5
- sentence-transformers 2.x
- anthropic SDK 0.25+

OUTPUT RULES (follow strictly):
- Output complete, runnable code — no placeholders, no "TODO" comments
- Every file must include all imports
- Use environment variables for all credentials (provide a .env.example)
- Add docstrings to all classes and key functions
- Follow this file naming and folder structure:

sql-ai-platform/
├── flink/
│   ├── detectors/
│   ├── enrichment/
│   └── jobs/
├── agent/
│   ├── repositories/
│   ├── services/
│   └── main.py
├── dashboard/
│   ├── backend/
│   └── frontend/
├── k8s/
│   ├── kafka/
│   ├── flink/
│   ├── agent/
│   ├── dashboard/
│   └── storage/
├── docker-compose.yml
└── .env.example