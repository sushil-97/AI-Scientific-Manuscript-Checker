# AI Scientific Manuscript Quality & Discrepancy Checker

## Version 1.0

An automated, hybrid AI-powered scientific manuscript screening
system designed to identify potential editorial, reporting,
statistical, methodological, and reproducibility issues in
scientific manuscripts.

The system is intended to support research integrity professionals,
scientific editors, reviewers, and researchers through structured,
transparent, and explainable manuscript assessments.

## Live Application

[Launch the Streamlit Application](https://sushil-97-ai-scientific-manuscript-checker-app-ncebc0.streamlit.app/)

Please use synthetic or non-confidential manuscripts for demonstration purposes.

## Scientific Screening Modules

- Study characteristic detection
- Ethics approval screening
- Informed consent screening
- Clinical trial registration screening
- Data availability screening
- Persistent identifier detection
- Single-center and multi-center screening
- Complementary and Alternative Medicine (CAM) screening
- Dual Use Research of Concern (DURC) screening
- Statistical consistency checking
- P-value consistency assessment
- Sample-size discrepancy detection
- Participant allocation consistency
- Screening and randomization flow assessment
- Contextual population identification
- Reproducibility assessment
- Explainable overall editorial decision

## Hybrid AI Architecture

The system combines four complementary screening approaches.

### 1. Rule-Based Scientific Screening

Uses deterministic rules, scientific terminology, contextual
analysis, and numerical comparisons to identify potential
manuscript discrepancies.

### 2. Semantic AI Screening

Uses semantic similarity and contextual evidence retrieval to
identify candidate scientific statements beyond exact keyword
matching.

### 3. Retrieval-Augmented Generation (RAG)

Retrieves relevant reporting guidance from a structured
knowledge base based on:

- CONSORT
- STROBE
- PRISMA
- ARRIVE

Retrieved guidance is presented as candidate evidence requiring
human verification, rather than definitive proof of compliance.

### 4. Optional LLM Editorial Explanations

Supports AI-generated explanations of structured editorial
findings through the OpenAI API.

External transmission requires explicit user authorization.

LLM explanations do not independently override deterministic
scientific findings or editorial decisions.

An OpenAI API key is not required for core manuscript screening.

## Supported Manuscript Formats

- PDF (.pdf)
- Microsoft Word (.docx)
- Plain text (.txt)

## Application Workflow

1. Upload a scientific manuscript.
2. Extract and identify manuscript sections.
3. Detect scientific study characteristics.
4. Perform rule-based scientific screening.
5. Perform optional semantic evidence screening.
6. Retrieve optional reporting guideline evidence.
7. Generate optional LLM editorial explanations.
8. Consolidate findings into a structured manuscript report.
9. Present an explainable editorial screening decision.

## Technology Stack

- Python 3.11
- Natural Language Processing (NLP)
- Rule-based scientific text analysis
- PyMuPDF
- NLTK
- python-docx
- Sentence Transformers
- PyTorch
- Retrieval-Augmented Generation
- OpenAI API (optional)
- Streamlit
- pytest
- Docker
- Docker Compose
- GitHub Actions

## Installation

Clone the repository:

```bash
git clone https://github.com/sushil-97/AI-Scientific-Manuscript-Checker.git
cd AI-Scientific-Manuscript-Checker
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
streamlit run app.py
```

## Docker Deployment

Build and launch the application:

```bash
docker compose up --build -d
```

Open the application in your browser:

```text
http://localhost:8501
```

Stop the application:

```bash
docker compose down
```

The default Docker Compose configuration restricts access
to the local computer.

## Optional OpenAI Configuration

The core application does not require paid API access.

To enable external LLM editorial explanations, configure
the following environment variables:

```text
OPENAI_API_KEY=
OPENAI_MODEL=
```

For Docker Compose, these can be configured in a local
.env file using the supplied .env.example template.

Never commit actual API credentials to the repository.

Semantic screening may require an initial model download.

## Evaluation and Validation

The project includes an automated evaluation framework for
assessing scientific discrepancy detection performance.

Evaluation measures include:

- True positives
- True negatives
- False positives
- False negatives
- Precision
- Recall
- F1-score
- Accuracy
- Evaluation coverage
- Abstention rate
- Detector-wise performance
- Applicability-aware evaluation

Run the evaluation framework from the repository root:

```bash
python -m evaluation.run_evaluation
```

Evaluation results must be interpreted in the context of the
available test cases, detector scope, and evaluation coverage.

## Automated Testing

The Version 1.0 validation milestone recorded:

| Metric | Result |
|---|---:|
| Passed tests | 970 |
| Failed tests | 0 |
| Warnings | 1 |
| Execution time | 45.19 seconds |

Automated testing covers scientific screening logic,
regression cases, evaluation metrics, application integration,
security safeguards, and deployment validation.

Run the test suite:

```bash
python -m pytest
```

Docker deployment validation also includes offline manuscript
processing using synthetic PDF, DOCX, and TXT files.

Passing software tests does not establish universal scientific
accuracy or independent real-world validation.

## Security and Confidentiality

The system includes:

- Explicit authorization for external LLM transmission
- Restricted structured LLM inputs
- Numeric input validation
- Temporary manuscript file cleanup
- API credential protection safeguards
- Removal of manuscript-content debugging logs
- Non-root Docker execution
- Local-only Docker Compose access by default

Users must ensure that they are authorized to process any
uploaded manuscript.

Exported reports may contain unpublished manuscript evidence
and must be handled confidentially.

Public or institutional deployment requires an appropriate
security review, authentication, and access controls.

## Scientific Limitations

- Automated findings require human editorial interpretation.
- Detection performance may vary across scientific disciplines.
- Complex manuscript structures may affect evidence extraction.
- Semantic matches may contain false positives.
- Retrieved guidelines do not establish definitive compliance.
- Statistically consistent results do not establish research validity.
- Potential discrepancies do not constitute evidence of misconduct.
- Live external LLM performance requires separate validation.
- The system does not replace scientific peer review.

## Future Development

Potential Version 2.0 enhancements include:

- Expanded scientific discrepancy detectors
- Multimodal scientific image screening
- Figure and table consistency assessment
- Advanced statistical validation
- Expanded reporting guideline coverage
- Local LLM integration
- Larger and independently validated evaluation datasets
- Institutional deployment and access management

## Disclaimer

This project is intended exclusively as an editorial
decision-support and research integrity screening tool.

All findings require human editorial verification and must
not be interpreted as definitive publication decisions,
proof of research misconduct, or substitutes for scientific
peer review.

## Version 1.1 Engineering Enhancements

Version 1.1 introduces quantitative performance
evaluation, REST API engineering, concurrent workload
optimization and enhanced LLM response safeguards.

### Measured Engineering Performance

| Metric | Result |
|---|---|
| 9,992-word TXT processing | 730 ms |
| 9,992-word DOCX processing | 758 ms |
| 9,992-word PDF processing | 767 ms |
| Median peak process memory (TXT) | 301.27 MiB |
| Initial RAG Recall@3 | 89.29% |
| Held-out RAG Recall@3 | 87.50% |
| API throughput improvement at two clients | 3.02x |
| API mean latency reduction at two clients | 66.9% |
| Vector search agreement with FAISS | 100% |

Results were obtained using controlled synthetic
benchmarks on GitHub Actions runners.

For detailed methodology, results and limitations,
see the [Engineering Benchmark Report](docs/ENGINEERING_BENCHMARKS.md).

### REST API

The project provides a FastAPI backend alongside
the existing Streamlit interface.

Supported endpoints:

- GET /health
- POST /v1/analyze
- POST /v1/analyze/file
- GET /docs

Run the API locally:

    python -m uvicorn api:app --host 127.0.0.1 --port 8000 --workers 2

Interactive API documentation:

http://127.0.0.1:8000/docs

### Dockerized API Deployment

    docker compose -f docker-compose.api.yml up --build -d

Stop the API container:

    docker compose -f docker-compose.api.yml down

### Live Streamlit Demo

https://sushil-97-ai-scientific-manuscript-checker-app-ncebc0.streamlit.app/

The FastAPI backend supports local and containerized
deployment. The Streamlit demo is a separate interface.

### Responsible AI and LLM Evaluation

Optional LLM explanations include structured response
validation, deterministic grounding risk detection
and mandatory human editorial verification.

The grounding safeguards detected 50% of unsupported
claims on the held-out simulated response dataset.
They do not guarantee factual correctness.

The core manuscript analysis pipeline does not require
a paid LLM API.

Confidential manuscripts must only be processed in
authorized deployment environments.
