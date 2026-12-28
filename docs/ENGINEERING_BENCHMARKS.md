# Engineering Performance and Evaluation Report

## Project

AI Scientific Manuscript Quality & Discrepancy Checker

Release target: Version 1.1.0

## 1. Manuscript Processing Performance

Benchmarks were conducted on GitHub Actions runners
using synthetic manuscripts and the offline rule-based
screening pipeline.

| Words | Mean latency | Median peak memory |
|---:|---:|---:|
| 992 | 84.89 ms | 300.61 MiB |
| 5,012 | 360.64 ms | 300.92 MiB |
| 9,992 | 704.29 ms | 301.27 MiB |

### Memory utilization

| Words | Median peak memory growth |
|---:|---:|
| 992 | 4.78 MiB |
| 5,012 | 5.18 MiB |
| 9,992 | 5.30 MiB |

Memory measurements represent process-level resident
memory, including imported dependencies.
Peak memory growth is measured relative to the
pre-analysis process high-water mark.

## 2. Multi-format Processing Performance

Equivalent synthetic manuscript content was tested
across TXT, DOCX and PDF formats.

| Format | 5,012 words | 9,992 words |
|---|---:|---:|
| TXT | 374.39 ms | 730.28 ms |
| DOCX | 386.00 ms | 757.92 ms |
| PDF | 382.66 ms | 766.90 ms |

All three formats achieved sub-second mean processing
latency for approximately 10,000-word manuscripts.

Each format and manuscript size used ten measured
iterations and two warm-up runs.

## 3. RAG Retrieval Evaluation

The guideline knowledge base contains 24 records
representing four scientific reporting frameworks:

- CONSORT
- STROBE
- PRISMA
- ARRIVE

Initial evaluation dataset: 14 labelled queries.

| Metric | Result |
|---|---:|
| Precision@3 | 33.33% |
| Recall@3 | 89.29% |
| Hit Rate@1 | 78.57% |
| MRR@3 | 0.8571 |
| Retrieval coverage | 100% |

Precision@3 uses a fixed denominator of three.
The maximum possible precision under the initial
relevance labels is 38.10%.

### Similarity threshold experiment

A threshold of 0.45 achieved 96.43% Recall@3 on
the initial development dataset, compared with
89.29% at the existing threshold of 0.50.

### Held-out validation

The validation dataset contains 16 positive queries
and eight out-of-scope queries.

| Metric | Threshold 0.50 | Threshold 0.45 |
|---|---:|---:|
| Recall@3 | 87.50% | 87.50% |
| Hit Rate@1 | 81.25% | 81.25% |
| MRR@3 | 0.8333 | 0.8333 |
| False retrieval rate | 0% | 0% |

Engineering decision: retain the production threshold
of 0.50 because lowering it did not improve held-out
retrieval performance.

## 4. REST API Architecture

The FastAPI backend provides:

- GET /health
- POST /v1/analyze
- POST /v1/analyze/file
- OpenAPI documentation at /docs
- Pydantic request validation
- PDF, DOCX and TXT file processing
- Temporary file cleanup
- Structured error responses

API analysis uses the offline screening pipeline.
External LLM processing is disabled in these endpoints.

## 5. API Performance Benchmark

A 5,012-word synthetic manuscript was used for
90 measured HTTP requests through a single-worker
local FastAPI server.

| Concurrent clients | Mean latency | Throughput |
|---:|---:|---:|
| 1 | 468.14 ms | 2.14 req/s |
| 2 | 1,353.14 ms | 1.48 req/s |
| 4 | 5,246.85 ms | 0.75 req/s |

All 90 requests completed successfully.

## 6. Multi-process Worker Optimization

A separate controlled benchmark compared one and
two Uvicorn workers on the same GitHub Actions runner.

| Clients | 1 worker req/s | 2 workers req/s |
|---:|---:|---:|
| 1 | 1.66 | 1.66 |
| 2 | 1.09 | 3.29 |
| 4 | 0.55 | 1.61 |

| Clients | 1 worker mean | 2 workers mean |
|---:|---:|---:|
| 1 | 601 ms | 602 ms |
| 2 | 1,829 ms | 606 ms |
| 4 | 7,151 ms | 2,463 ms |

Engineering outcomes:

- 3.02x throughput improvement at two clients.
- 66.9% mean latency reduction at two clients.
- 180 out of 180 successful measured requests.

The API Docker configuration uses two workers.

These results apply to the tested runner and
synthetic workload. Four-client P95 latency remained
approximately 4.81 seconds with two workers.
Multi-worker memory usage was not measured.

## 7. FAISS Vector Search Evaluation

NumPy exact search and FAISS IndexFlatIP were compared
using normalized 384-dimensional embeddings.

| Vectors | NumPy mean | FAISS mean | Agreement |
|---:|---:|---:|---:|
| 24 | 4.581 us | 3.746 us | 100% |
| 1,000 | 65.249 us | 56.189 us | 100% |
| 10,000 | 568.677 us | 537.747 us | 100% |

The 1,000-vector and 10,000-vector datasets contain
synthetically generated additional vectors.

The benchmark excludes embedding generation time and
does not measure semantic relevance improvements.

Engineering decision: retain the existing retriever.
FAISS remains an experimental benchmark dependency
rather than a production dependency.

## 8. LLM Response Validation

Offline structural response validation achieved
10/10 correct results on simulated LLM responses.

The original structural validator accepted all five
deliberately unsupported semantic challenge responses.

Additional deterministic safeguards were implemented
to identify selected numeric inconsistencies,
unsupported claims and editorial policy violations.

### Grounding evaluation

| Metric | Initial held-out | Regression retest |
|---|---:|---:|
| Accuracy | 61.11% | 72.22% |
| Risk detection precision | 71.43% | 100% |
| Risk detection recall | 50% | 50% |
| False flag rate | 25% | 0% |

The regression retest followed an adjustment to
uncertainty handling on the same dataset.

Five of ten unsupported claims remained undetected.
These safeguards do not verify general semantic
accuracy or eliminate hallucinations.

The LLM feature remains optional, with explicit
authorization and mandatory human verification.

No live LLM generation was used in this evaluation.

## 9. Deployment and CI/CD

Engineering infrastructure includes:

- Dockerized Streamlit application
- Separate Docker Compose configuration for FastAPI
- Automated API health and deployment validation
- API integration tests
- GitHub Actions concurrency management
- Reproducible manual benchmark workflows
- JSON benchmark report artifacts

## 10. Reproducing the Benchmarks

Run the corresponding workflows from GitHub Actions:

| Workflow | Report directory |
|---|---|
| Manuscript Performance Benchmark | evaluation/reports/ |
| RAG Retrieval Benchmark | evaluation/reports/ |
| REST API Performance Benchmark | evaluation/reports/ |
| REST API Worker Scaling Benchmark | evaluation/reports/ |
| FAISS Vector Search Benchmark | evaluation/reports/ |
| LLM Response Validation Benchmark | evaluation/reports/ |

## 11. Limitations

- Processing benchmarks use synthetic manuscripts.
- Results are hardware and environment dependent.
- Retrieval datasets are small and internally labelled.
- The guideline knowledge base has limited coverage.
- Larger vector search datasets include synthetic vectors.
- LLM evaluation uses simulated responses.
- Grounding safeguards are limited pattern-based checks.
- API benchmarks are controlled local HTTP experiments,
  not production-scale load tests.
- Editorial findings require human verification.
- Public deployment with confidential manuscripts
  requires additional access and security controls.

## 12. Conclusion

Version 1.1 extends the original manuscript checking
application with quantitative performance evaluation,
REST API engineering, worker optimization, retrieval
evaluation, LLM safeguards and automated container
deployment validation.

Engineering decisions are supported by measured
benchmark results rather than unsupported claims.
