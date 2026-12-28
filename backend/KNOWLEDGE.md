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

Set KNOWLEDGE_PROVIDER and restart the worker. All modes share the canonical source checks, PostgreSQL search, topic resolution, public fields and token budget. A completed publication changes the cache key. The snapshot lock prevents concurrent cold loads. Ranking limits KNOWLEDGE_SEMANTIC and KNOWLEDGE_KEYWORD default to 10, KNOWLEDGE_RESULTS to 5 and KNOWLEDGE_TOKENS to 2000.

| Provider | Install from backend | Behavior |
| --- | --- | --- |
| local-e5 | `pip install -r requirements.txt` | Development default. Full PyTorch hybrid search and the only index publisher. |
| onnx-e5 | `pip install -r requirements-onnx.txt` | Optional hybrid CPU inference on a larger host. On missing or invalid artifacts, logs a sanitized warning and uses keywords. Evaluation fails if a hybrid query falls back. |
| keyword-only | `pip install -r requirements-base.txt` | Production default. Uses public metadata, PostgreSQL search ranks and lexical scoring. Never selects the embedding column or initializes a model. |

The hybrid modes lazily fill one read-only float32 matrix per worker (2.74 MiB at 1870 × 384) and compute exact dot products. Keep the original E5 passage index. Changing the model, prefix or tokenizer requires fresh compatibility testing. Indexing is intentionally blocked on both lightweight profiles.

## Optional portable ONNX build

Use a separate build environment with Python 3.12, from backend. Run `pip install onnxruntime==1.32.0 onnx==1.24.0 numpy==2.5.5 protobuf==7.37.1` and `python provision_e5.py` before starting the service. Copy only the resulting e5-cache directory alongside the application in a private build artifact. Neither this export toolchain nor the model belongs in the free blueprint or Git.

The [official pinned repository](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx) provides FP32, O4 and a quantized AVX512 VNNI variant. We export from FP32 with [ONNX Runtime dynamic unsigned 8-bit quantization](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html) for Gather and MatMul. No AVX512 requirement is assumed. Windows x64 was tested. Other CPU builds and OS targets need independent verification.

Cold provisioning downloads 470,268,510 bytes of graph and 17,082,730 bytes of tokenizer (464.8 MiB total). The final graph is 118,101,128 bytes, or 128.9 MiB with tokenizer. SHA-256 pins cover both downloads and the generated graph. A different build hash requires review. Two local exports matched. The build deletes its intermediate graph after validation. Runtime uses a locked lazy CPU session, one thread, the original tokenizer, 512-token limit including prefixes and special tokens, masked mean pooling and L2 normalization. No request downloads artifacts.

## Future pgvector cutover

Use a supported Windows x64 build matching PostgreSQL 18 with the Visual Studio C++ tools and administrator approval for server installation. Have the database administrator enable vector in AlgoSys. Add the Python pgvector adapter and a nullable VectorField(dimensions=384) in a new Django migration. Backfill compatible normalized arrays in batches, compare row counts, norms and cosine rankings against the current implementation, then switch storage.py to database cosine ordering. Move record loading to candidate-only queries. Keep the array path for rollback until parity is confirmed. Consider HNSW only after measuring recall and latency at larger scale.

## Step 5 measurements

Windows x64, Python 3.12, local PostgreSQL, 811 public documents and 1,870 existing vectors. Run `python manage.py evaluate_knowledge` then `python benchmark_memory.py` from backend with the selected environment, a local database and the benchmark-only dependency `psutil==7.2.2`. Use fresh processes and a read-only database role or PGOPTIONS=-c default_transaction_read_only=on. Keep Django in development mode for localhost HTTP. The original column used the retrieval package from commit 3db0356. The updated local-e5 mode retained the same quality, with a 1,097.9 MiB tree peak.

| Measurement | Original PyTorch | ONNX | Keyword only |
| --- | ---: | ---: | ---: |
| WSGI and URL startup seconds | 3.29 | 2.95 | 2.60 |
| Startup idle MiB | 118.5 | 118.5 | 117.7 |
| After health MiB | 119.8 | 119.8 | 118.9 |
| Model and tokenizer load seconds, separate run | 15.09 | 2.22 | none |
| First question ms | 16933 | 1876 | 317 |
| Second question ms | 134 | 28 | 29 |
| First / second MiB | 1058.6 / 1061.2 | 543.6 / 545.1 | 132.9 / 134.1 |
| 20 sequential mean ms | 127.7 | 30.0 | 22.2 |
| After 20 sequential MiB | 1064.4 | 547.6 | 135.0 |
| Four concurrent peak MiB | 1070.3 | 548.9 | 135.2 |
| Stream / Code Mentor / quiz peak MiB | 1069.7 / 1069.8 / 1069.8 | 548.7 / 548.8 / 548.8 | 135.2 / 135.3 / 135.3 |
| Python judge tree peak MiB | 1077.8 | 558.6 | 145.1 |
| JavaScript judge and overall tree peak MiB | 1117.1 | 602.0 | 184.6 |
| Peak children MiB | 46.0 | 51.9 | 48.0 |
| Python site-packages MiB excluding bytecode and psutil | 795.1 | 225.8 | 112.8 |
| Additional model files MiB | 470.0 | 128.9 | 0 |
| Evaluation mean ms | 45.3 | 19.0 | 11.2 |
| Hit@3 / MRR@5 | .943 / .840 | .971 / .862 | 1.000 / .833 |
| English (20) | 1.000 / .883 | 1.000 / .908 | 1.000 / .892 |
| Hindi (5) | .800 / .750 | 1.000 / .900 | 1.000 / .800 |
| Marathi (5) | 1.000 / .900 | 1.000 / .900 | 1.000 / .700 |
| Romanized Marathi (5) | .800 / .700 | .800 / .600 | 1.000 / .767 |
| Irrelevant returns | 0/10 | 0/10 | 0/10 |

The 35 resolved positive queries encoded individually with both models gave 384-dimensional unit vectors (mean cosine .9944, minimum .9909). ONNX worked with the unchanged passage index. Both hybrids preferred a practice source over the expected lesson for the Romanized sorted-array query. Keyword-only returned an acceptable source within three results for every positive, with weaker first-place ranking in Marathi. These are calibration cases including two follow-ups. They cannot establish general multilingual accuracy.

Tree figures sample summed RSS roughly every 10 ms, including transient judge processes. Brief spikes can be missed and shared pages counted twice. Startup excludes interpreter launch. Timings vary with disk cache and other workloads. Streaming, analysis and quiz generation exercised application functions with offline provider fixtures, without measuring real network calls, generated content or full authenticated HTTP sessions. The judges executed actual synthetic cases. No OOM occurred on this unconstrained host. No Docker or installed WSL distribution was available. Linux, Gunicorn master overhead, cgroup enforcement, sustained growth and Render Free operation remain unverified. Use keyword-only for the next constrained test.
