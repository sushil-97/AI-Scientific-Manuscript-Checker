# Changelog

All notable changes to the AI Scientific Manuscript Quality
& Discrepancy Checker will be documented in this file.

# Changelog

## [1.1.0] - Unreleased

### Added

- Manuscript processing latency benchmarks.
- Process-level memory utilization benchmarks.
- PDF, DOCX and TXT performance benchmarks.
- Quantitative RAG retrieval evaluation.
- Similarity threshold sensitivity analysis.
- Held-out retrieval validation.
- FastAPI REST backend.
- Pydantic request and response validation.
- Multi-format manuscript file upload endpoints.
- API concurrency and throughput benchmarks.
- Multi-process worker scaling evaluation.
- Separate Docker Compose API deployment.
- Automated API deployment validation.
- FAISS vector search evaluation.
- LLM structural response evaluation.
- Deterministic LLM grounding safeguards.
- Held-out grounding risk evaluation.
- Consolidated engineering benchmark documentation.

### Improved

- Concurrent API throughput through two-worker
  deployment configuration.
- CI/CD efficiency through automatic cancellation
  of superseded validation runs.
- LLM handling of uncertainty in data availability
  explanations.
- Automated regression and integration testing.

### Engineering Decisions

- Retained the existing RAG similarity threshold
  following held-out evaluation.
- Retained the existing production retriever after
  comparing NumPy and FAISS.
- Kept external LLM processing optional.
- Preserved mandatory human editorial verification.

### Known Limitations

- Performance results are based on synthetic workloads.
- Guideline retrieval coverage remains limited.
- LLM grounding safeguards cannot detect every
  unsupported claim.
- Public API deployment requires additional security
  and access controls.

## [1.0.0] - 2026-12-25

### Added

- Deterministic scientific manuscript screening engine.
- Ethics and informed consent screening.
- Clinical trial registration screening.
- Data availability and persistent identifier detection.
- Statistical and sample-size discrepancy detection.
- Participant allocation and screening flow assessment.
- Reproducibility screening.
- Semantic AI evidence retrieval.
- RAG-based reporting guideline retrieval.
- Optional LLM-powered editorial explanations.
- Structured and explainable editorial reports.
- Streamlit manuscript screening application.
- Quantitative evaluation framework.
- Detector-wise and applicability-aware evaluation.
- Manuscript confidentiality safeguards.
- Docker containerization.
- Docker Compose deployment configuration.
- Automated testing and deployment validation.

### Validation

- 970 automated tests passed.
- Zero failed tests.
- One warning.
- Docker build validation passed.
- Docker deployment validation passed.
- Offline PDF, DOCX, and TXT manuscript validation passed.

### Known Limitations

- Human editorial verification remains mandatory.
- Scientific screening performance requires further
  independent evaluation.
- Live external LLM performance requires separate validation.
- Advanced scientific image screening is reserved for
  future development.
