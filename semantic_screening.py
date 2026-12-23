import re
import math

from semantic_engine import (
    generate_embeddings,
    calculate_cosine_similarity
)

from semantic_references import (
    get_all_semantic_references,
    SEMANTIC_REFERENCE_VERSION
)

from ethics_context import classify_ethics_context


# --------------------------------------------------
# SEMANTIC SCREENING CONFIGURATION
# --------------------------------------------------

DEFAULT_SIMILARITY_THRESHOLD = 0.75

DEFAULT_TOP_K = 3


# --------------------------------------------------
# MANUSCRIPT SENTENCE EXTRACTION
# --------------------------------------------------

def extract_semantic_sentences(sections):

    sentences = []

    seen = set()

    for section_name, section_text in sections.items():

        if section_name.lower() == "references":
            continue

        if not isinstance(section_text, str):
            continue

        section_text = re.sub(
            r"\s+",
            " ",
            section_text
        ).strip()

        if not section_text:
            continue

        section_sentences = re.split(
            r"(?<=[.!?])\s+",
            section_text
        )

        for sentence in section_sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            key = (
                section_name,
                sentence
            )

            if key in seen:
                continue

            seen.add(key)

            sentences.append({
                "section": section_name,
                "sentence": sentence
            })

    return sentences


# --------------------------------------------------
# SEMANTIC EVIDENCE SCREENING
# --------------------------------------------------

def screen_semantic_evidence(
    sections,
    threshold=DEFAULT_SIMILARITY_THRESHOLD,
    top_k=DEFAULT_TOP_K
):

    if not isinstance(sections, dict):

        raise TypeError(
            "Manuscript sections must be a dictionary."
        )

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not math.isfinite(threshold)
        or not 0 <= threshold <= 1
    ):

        raise ValueError(
            "Similarity threshold must be between 0 and 1."
        )

    if (
        isinstance(top_k, bool)
        or not isinstance(top_k, int)
        or top_k < 1
    ):

        raise ValueError(
            "Top K must be a positive integer."
        )

    sentences = extract_semantic_sentences(
        sections
    )

    references = get_all_semantic_references()

    findings = {
        category: []
        for category in references
    }

    report = {
        "status": "COMPLETED",
        "reference_version": SEMANTIC_REFERENCE_VERSION,
        "similarity_threshold": threshold,
        "top_k": top_k,
        "sentences_analyzed": len(sentences),
        "candidate_count": 0,
        "findings": findings,
        "editorial_verification_required": True
    }

    if not sentences:
        return report

    reference_records = [
        {
            "category": category,
            "statement": statement
        }
        for category, statements in references.items()
        for statement in statements
    ]

    reference_embeddings = generate_embeddings([
        item["statement"]
        for item in reference_records
    ])

    sentence_embeddings = generate_embeddings([
        item["sentence"]
        for item in sentences
    ])

    for sentence_index, sentence_item in enumerate(
        sentences
    ):

        best_matches = {}

        for reference_index, reference_item in enumerate(
            reference_records
        ):

            score = calculate_cosine_similarity(
                sentence_embeddings[sentence_index],
                reference_embeddings[reference_index]
            )

            if score < threshold:
                continue

            category = reference_item["category"]

            previous_match = best_matches.get(
                category
            )

            if (
                previous_match is None
                or score > previous_match["similarity"]
            ):

                best_matches[category] = {
                    "section": sentence_item["section"],
                    "sentence": sentence_item["sentence"],
                    "reference_statement": (
                        reference_item["statement"]
                    ),
                    "similarity": score,
                    "status": "CANDIDATE_EVIDENCE"
                }

        for category, match in best_matches.items():

            if category in {
                "ethics_approval",
                "informed_consent",
                "consent_waiver",
                "ethics_exemption"
            }:

                match["context_classification"] = (
                    classify_ethics_context(
                        match["sentence"]
                    )
                )

            findings[category].append(match)

    for category in findings:

        findings[category] = sorted(
            findings[category],
            key=lambda item: item["similarity"],
            reverse=True
        )[:top_k]

    report["candidate_count"] = sum(
        len(matches)
        for matches in findings.values()
    )

    return report
