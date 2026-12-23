from copy import deepcopy

from rag_engine import validate_framework


# --------------------------------------------------
# KNOWLEDGE BASE CONFIGURATION
# --------------------------------------------------

GUIDELINE_KNOWLEDGE_BASE_VERSION = "1.0"


GUIDELINE_SOURCES = {

    "CONSORT": {
        "version": "2025",
        "source_url": (
            "https://www.bmj.com/content/389/"
            "bmj-2024-081123"
        )
    },

    "STROBE": {
        "version": "2007",
        "source_url": (
            "https://www.strobe-statement.org/"
        )
    },

    "PRISMA": {
        "version": "2020",
        "source_url": (
            "https://www.prisma-statement.org/"
            "prisma-2020-checklist"
        )
    },

    "ARRIVE": {
        "version": "2.0 (2020)",
        "source_url": (
            "https://doi.org/10.1371/"
            "journal.pbio.3000411"
        )
    }
}


# --------------------------------------------------
# GUIDELINE RECORD CONSTRUCTION
# --------------------------------------------------

def build_guideline_record(
    framework,
    source_item,
    topic,
    recommendation
):

    source = GUIDELINE_SOURCES[framework]

    return {
        "guideline_id": (
            f"{framework}-{source_item}"
        ),
        "framework": framework,
        "guideline_version": source["version"],
        "topic": topic,
        "recommendation": recommendation,
        "source_url": source["source_url"],
        "source_item": source_item
    }


# --------------------------------------------------
# CONSORT 2025
# --------------------------------------------------

CONSORT_GUIDELINES = [

    build_guideline_record(
        "CONSORT",
        "1a",
        "study_design",
        "Identify the investigation as a "
        "randomized trial in the title."
    ),

    build_guideline_record(
        "CONSORT",
        "1b",
        "abstract_reporting",
        "Provide a structured abstract covering "
        "trial design, methodology, findings "
        "and conclusions."
    ),

    build_guideline_record(
        "CONSORT",
        "2",
        "trial_registration",
        "Report the registry name, registration "
        "identifier, registration date and "
        "associated registry link."
    ),

    build_guideline_record(
        "CONSORT",
        "3",
        "protocol_availability",
        "Indicate how readers can access the "
        "trial protocol and statistical "
        "analysis plan."
    ),

    build_guideline_record(
        "CONSORT",
        "4",
        "data_availability",
        "Explain access arrangements for "
        "de-identified participant data, "
        "data dictionaries, analytical code "
        "and supporting materials."
    ),

    build_guideline_record(
        "CONSORT",
        "5a",
        "funding_disclosure",
        "Identify financial and other support "
        "and explain the involvement of funders "
        "in the trial and its reporting."
    )
]


# --------------------------------------------------
# STROBE 2007
# --------------------------------------------------

STROBE_GUIDELINES = [

    build_guideline_record(
        "STROBE",
        "1a",
        "study_design",
        "Identify the observational study "
        "design in the title or abstract."
    ),

    build_guideline_record(
        "STROBE",
        "3",
        "study_objectives",
        "Describe the research objectives "
        "and any hypotheses established "
        "before the investigation."
    ),

    build_guideline_record(
        "STROBE",
        "4",
        "study_design_description",
        "Introduce the principal design "
        "features near the beginning "
        "of the manuscript."
    ),

    build_guideline_record(
        "STROBE",
        "5",
        "study_setting",
        "Describe the research locations "
        "and relevant periods of recruitment, "
        "exposure, follow-up and data collection."
    ),

    build_guideline_record(
        "STROBE",
        "6a",
        "participant_selection",
        "Explain participant eligibility "
        "and selection procedures appropriate "
        "to the observational study design."
    ),

    build_guideline_record(
        "STROBE",
        "10",
        "sample_size",
        "Explain the basis for determining "
        "the number of participants included "
        "in the investigation."
    )
]


# --------------------------------------------------
# PRISMA 2020
# --------------------------------------------------

PRISMA_GUIDELINES = [

    build_guideline_record(
        "PRISMA",
        "1",
        "study_design",
        "Identify the publication as a "
        "systematic review in its title."
    ),

    build_guideline_record(
        "PRISMA",
        "3",
        "review_rationale",
        "Explain why the review was conducted "
        "in relation to existing research."
    ),

    build_guideline_record(
        "PRISMA",
        "4",
        "review_objectives",
        "Clearly state the research questions "
        "or objectives addressed by the review."
    ),

    build_guideline_record(
        "PRISMA",
        "5",
        "eligibility_criteria",
        "Describe the criteria for including "
        "and excluding studies and explain "
        "their grouping for synthesis."
    ),

    build_guideline_record(
        "PRISMA",
        "6",
        "information_sources",
        "Identify the information sources "
        "consulted and the most recent "
        "search date for each source."
    ),

    build_guideline_record(
        "PRISMA",
        "8",
        "study_selection",
        "Explain how studies were screened, "
        "including reviewer numbers, independence "
        "and any automation used."
    )
]


# --------------------------------------------------
# ARRIVE 2.0
# --------------------------------------------------

ARRIVE_GUIDELINES = [

    build_guideline_record(
        "ARRIVE",
        "1",
        "study_design",
        "Describe experimental groups, "
        "comparators and experimental units. "
        "Justify the absence of controls "
        "where applicable."
    ),

    build_guideline_record(
        "ARRIVE",
        "2",
        "sample_size",
        "Report group-level and overall "
        "experimental unit counts, total "
        "animal numbers and the rationale "
        "for sample size determination."
    ),

    build_guideline_record(
        "ARRIVE",
        "3",
        "inclusion_exclusion",
        "Explain inclusion and exclusion "
        "criteria, whether they were predefined, "
        "any exclusions and the numbers analyzed."
    ),

    build_guideline_record(
        "ARRIVE",
        "4",
        "randomization",
        "Report whether randomized allocation "
        "was used, how it was performed and "
        "how potential confounding was addressed."
    ),

    build_guideline_record(
        "ARRIVE",
        "5",
        "blinding",
        "Identify who knew the group assignments "
        "during allocation, experimental conduct, "
        "outcome assessment and analysis."
    ),

    build_guideline_record(
        "ARRIVE",
        "6",
        "outcome_measures",
        "Define the measured outcomes and "
        "identify the primary outcome for "
        "hypothesis-testing experiments."
    )
]


# --------------------------------------------------
# COMBINED KNOWLEDGE BASE
# --------------------------------------------------

GUIDELINE_KNOWLEDGE_BASE = (

    CONSORT_GUIDELINES

    + STROBE_GUIDELINES

    + PRISMA_GUIDELINES

    + ARRIVE_GUIDELINES
)


# --------------------------------------------------
# KNOWLEDGE BASE RETRIEVAL
# --------------------------------------------------

def get_all_guidelines():

    return deepcopy(
        GUIDELINE_KNOWLEDGE_BASE
    )


def get_guidelines_by_framework(framework):

    framework = validate_framework(
        framework
    )

    return deepcopy([
        guideline
        for guideline in GUIDELINE_KNOWLEDGE_BASE
        if guideline["framework"] == framework
    ])


def get_guideline_by_id(guideline_id):

    if not isinstance(guideline_id, str):

        raise TypeError(
            "Guideline ID must be a string."
        )

    normalized_id = (
        guideline_id.strip().upper()
    )

    for guideline in GUIDELINE_KNOWLEDGE_BASE:

        if (
            guideline["guideline_id"].upper()
            == normalized_id
        ):

            return deepcopy(guideline)

    raise ValueError(
        f"Unknown guideline ID: {guideline_id}"
    )


# --------------------------------------------------
# KNOWLEDGE BASE METADATA
# --------------------------------------------------

def get_knowledge_base_metadata():

    framework_counts = {
        framework: 0
        for framework in GUIDELINE_SOURCES
    }

    for guideline in GUIDELINE_KNOWLEDGE_BASE:

        framework_counts[
            guideline["framework"]
        ] += 1

    return {
        "knowledge_base_version": (
            GUIDELINE_KNOWLEDGE_BASE_VERSION
        ),
        "framework_count": len(
            GUIDELINE_SOURCES
        ),
        "guideline_count": len(
            GUIDELINE_KNOWLEDGE_BASE
        ),
        "framework_counts": framework_counts,
        "sources": deepcopy(GUIDELINE_SOURCES),
        "content_type": (
            "Paraphrased reporting recommendations"
        ),
        "coverage": "PARTIAL",
        "editorial_verification_required": True
    }
