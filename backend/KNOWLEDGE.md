# Local course retrieval

Run from backend in PowerShell with the existing Django PostgreSQL settings. Use the project's virtual environment. The initial setup requires network access for packages and the pinned public model. Keep the weights under the ignored .venv directory.

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from huggingface_hub import snapshot_download; from api.knowledge.embeddings import REVISION; snapshot_download('intfloat/multilingual-e5-small',revision=REVISION,local_dir='.venv/models/'+REVISION,allow_patterns=['*.json','sentencepiece.bpe.model','model.safetensors','1_Pooling/config.json'])"
.\.venv\Scripts\python.exe manage.py migrate
```

## After curriculum imports

```powershell
.\.venv\Scripts\python.exe manage.py index_knowledge --dry-run
.\.venv\Scripts\python.exe manage.py index_knowledge
.\.venv\Scripts\python.exe manage.py knowledge_stats
.\.venv\Scripts\python.exe manage.py evaluate_knowledge
```

Review dry-run counts and exclusions before publishing. Only include public fields approved in api/knowledge/sources.py. Review new schemas and reference solutions before enabling new examples. An advisory lock serializes writers. A failed preparation or publication leaves the previous snapshot available. Correct the cause and rerun. Avoid editing lessons during indexing. Restart workers after catalog or configuration changes. Run index_knowledge --rebuild to force full regeneration. Bump VERSION when embedding preprocessing changes.

## Runtime

Each worker lazily loads the CPU encoder and a normalized float32 matrix. The first query includes model loading time. PostgreSQL stores double precision arrays and a GIN-indexed text search vector. The latest completed run identifies the matrix cache. Exact cosine runs in batches of 512 rows. Rank fusion combines semantic and keyword candidates with title and topic matching. No user data enters the index. The generator receives only selected excerpts within the existing context budget. Only Django can issue clickable routes. A changed or retired source loses its link until cited again.

KNOWLEDGE_PROVIDER defaults to local-e5. Other values disable retrieval. KNOWLEDGE_SEMANTIC and KNOWLEDGE_KEYWORD default to 10 candidates each. KNOWLEDGE_RESULTS defaults to 5 and KNOWLEDGE_TOKENS to 2000. The evaluation uses warm local retrieval over a small calibration set. It excludes Gemini latency. Recheck thresholds and add independent test queries as the curriculum grows.

## Future pgvector cutover

Use a supported Windows x64 build matching PostgreSQL 18 with the Visual Studio C++ tools and administrator approval for server installation. Have the database administrator enable vector in AlgoSys. Add the Python pgvector adapter and a nullable VectorField(dimensions=384) in a new Django migration. Backfill compatible normalized arrays in batches, compare row counts, norms and cosine rankings against the current implementation, then switch storage.py to database cosine ordering. Move record loading to candidate-only queries. Keep the array path for rollback until parity is confirmed. Consider HNSW only after measuring recall and latency at larger scale.
