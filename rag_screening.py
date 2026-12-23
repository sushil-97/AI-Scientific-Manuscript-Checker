from guideline_selection import (
    select_reporting_guidelines
)

from guideline_knowledge_base import (
    GUIDELINE_KNOWLEDGE_BASE_VERSION
)

from rag_engine import (
    retrieve_guidelines,
    validate_retrieval_parameters,
    DEFAULT_RAG_TOP_K,
    DEFAULT_RAG_SIMILARITY_THRESHOLD
)


# --------------------------------------------------
# STUDY-SPECIFIC RETRIEVAL QUERIES
# --------------------------------------------------

FRAMEWORK_RETRIEVAL_QUERIES = {

    "CONSORT": [
        "Randomized trial study design and abstract reporting.",
        "Clinical trial registration and protocol availability.",
        "Data availability and funding disclosure."
    ],

    "STROBE": [
        "Observational study design and research objectives.",
        "Study setting and participant selection.",
        "Sample size determination and justification."
    ],

    "PRISMA": [
        "Systematic review identification and rationale.",
        "Review objectives and eligibility criteria.",
        "Information sources and study selection."
    ],

    "ARRIVE": [
        "Animal experimental design and sample size.",
        "Inclusion exclusion criteria and randomization.",
        "Blinding and outcome measures."
    ]
}


# --------------------------------------------------
# MANUSCRIPT RAG SCREENING
# --------------------------------------------------

def build_rag_screening_report(
    study_characters,
    sections,
    top_k=DEFAULT_RAG_TOP_K,
    threshold=DEFAULT_RAG_SIMILARITY_THRESHOLD
):

    parameters = validate_retrieval_parameters(
        top_k=top_k,
        threshold=threshold
    )

    selection = select_reporting_guidelines(
        study_characters,
        sections
    )

    selected_frameworks = selection[
        "selected_frameworks"
    ]

    report = {

        "status": "UNDETERMINED",

        "knowledge_base_version": (
            GUIDELINE_KNOWLEDGE_BASE_VERSION
        ),

        "framework_selection": selection,

        "selected_frameworks": (
            selected_frameworks
        ),

        "top_k_per_query": parameters["top_k"],

        "similarity_threshold": (
            parameters["threshold"]
        ),

        "queries_executed": 0,

        "retrieved_count": 0,

        "retrieval_reports": [],

        "retrieved_guidelines": [],

        "editorial_verification_required": True,

        "compliance_assessed": False
    }

    # ----------------------------------------------
    # NO SUPPORTED FRAMEWORK
    # ----------------------------------------------

    if not selected_frameworks:

        return report

    # ----------------------------------------------
    # RETRIEVE FRAMEWORK-SPECIFIC GUIDANCE
    # ----------------------------------------------

    unique_guidelines = {}

    for framework in selected_frameworks:

        queries = FRAMEWORK_RETRIEVAL_QUERIES[
            framework
        ]

        for query in queries:

            retrieval = retrieve_guidelines(

                query=query,

                frameworks=[framework],

                top_k=parameters["top_k"],

                threshold=parameters["threshold"]
            )

            report["retrieval_reports"].append(
                retrieval
            )

            report["queries_executed"] += 1

            # --------------------------------------
            # REMOVE DUPLICATE GUIDELINES
            # --------------------------------------

            for guideline in retrieval["results"]:

                guideline_id = guideline[
                    "guideline_id"
                ]

                existing = unique_guidelines.get(
                    guideline_id
                )

                if (
                    existing is None
                    or guideline["similarity"]
                    > existing["similarity"]
                ):

                    unique_guidelines[
                        guideline_id
                    ] = {

                        **guideline,

                        "retrieval_query": query
                    }

    # ----------------------------------------------
    # RANK UNIQUE GUIDELINES
    # ----------------------------------------------

    ranked_guidelines = sorted(

        unique_guidelines.values(),

        key=lambda item: (
            -item["similarity"],
            item["guideline_id"]
        )
    )

    report["retrieved_guidelines"] = (
        ranked_guidelines
    )

    report["retrieved_count"] = len(
        ranked_guidelines
    )

    # ----------------------------------------------
    # FINAL SCREENING STATUS
    # ----------------------------------------------

    if ranked_guidelines:

        report["status"] = "COMPLETED"

    else:

        report["status"] = "NO_MATCHES"

    return report
