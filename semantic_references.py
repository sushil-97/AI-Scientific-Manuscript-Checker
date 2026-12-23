# --------------------------------------------------
# SCIENTIFIC SEMANTIC REFERENCE LIBRARY
# --------------------------------------------------

SEMANTIC_REFERENCE_VERSION = "1.0"


SEMANTIC_REFERENCES = {

    "ethics_approval": [

        "Ethics approval was obtained.",

        "The institutional review board approved "
        "the study protocol.",

        "The research was reviewed and approved "
        "by an ethics committee.",

        "Ethical clearance was granted by the "
        "responsible institutional authority.",

        "The research protocol received approval "
        "from the human research ethics committee."
    ],

    "informed_consent": [

        "Informed consent was obtained from "
        "all participants.",

        "Participants provided written "
        "informed consent.",

        "All patients agreed to participate "
        "after receiving information about "
        "the study.",

        "Participants voluntarily consented "
        "to participation in the research.",

        "Written permission to participate "
        "was obtained from each participant."
    ],

    "consent_waiver": [

        "The requirement for informed consent "
        "was waived.",

        "The ethics committee granted a waiver "
        "of informed consent.",

        "Individual participant consent was "
        "waived for this retrospective study.",

        "The institutional review board waived "
        "the requirement for participant consent.",

        "The responsible ethics authority "
        "approved a consent waiver."
    ],

    "ethics_exemption": [

        "Ethics approval was not required.",

        "The study was exempt from ethical review.",

        "The institutional review board determined "
        "that the research was exempt.",

        "Formal ethics committee approval "
        "was deemed unnecessary.",

        "The responsible authority confirmed "
        "that the study qualified for exemption "
        "from ethics review."
    ],

    "data_availability": [

        "The datasets are publicly available.",

        "Data supporting the findings of this "
        "study are available upon reasonable request.",

        "The research data have been deposited "
        "in a public repository.",

        "The datasets generated during this study "
        "are included in the supplementary materials.",

        "Access to the underlying research data "
        "is restricted due to privacy considerations."
    ],

    "clinical_trial_registration": [

        "The clinical trial was registered "
        "in a public trial registry.",

        "The study was registered with "
        "ClinicalTrials.gov.",

        "The randomized controlled trial "
        "was prospectively registered.",

        "A clinical trial registration number "
        "was assigned to the study.",

        "The trial protocol was registered "
        "before participant recruitment."
    ],

    "competing_interests": [

        "The authors declare no competing interests.",

        "The authors have no conflicts of interest "
        "to disclose.",

        "Potential financial conflicts of interest "
        "have been disclosed.",

        "The authors report relationships that "
        "may constitute competing interests.",

        "Relevant personal and professional "
        "conflicts of interest are declared."
    ],

    "funding_disclosure": [

        "This research was supported by "
        "external funding.",

        "The authors received financial support "
        "for this research.",

        "The study was funded by a research grant.",

        "No specific funding was received "
        "for this study.",

        "The funding organization had no role "
        "in the design or conduct of the study."
    ]
}


# --------------------------------------------------
# REFERENCE CATEGORY RETRIEVAL
# --------------------------------------------------

def get_semantic_categories():

    return sorted(
        SEMANTIC_REFERENCES.keys()
    )


# --------------------------------------------------
# REFERENCE STATEMENT RETRIEVAL
# --------------------------------------------------

def get_reference_statements(category):

    if not isinstance(category, str):

        raise TypeError(
            "Semantic category must be a string."
        )

    normalized_category = (
        category.strip().lower()
    )

    if normalized_category not in SEMANTIC_REFERENCES:

        raise ValueError(
            f"Unknown semantic category: {category}"
        )

    return list(
        SEMANTIC_REFERENCES[normalized_category]
    )


# --------------------------------------------------
# COMPLETE REFERENCE LIBRARY RETRIEVAL
# --------------------------------------------------

def get_all_semantic_references():

    return {
        category: list(statements)
        for category, statements
        in SEMANTIC_REFERENCES.items()
    }


# --------------------------------------------------
# REFERENCE LIBRARY METADATA
# --------------------------------------------------

def get_semantic_reference_metadata():

    return {
        "reference_version": (
            SEMANTIC_REFERENCE_VERSION
        ),

        "category_count": len(
            SEMANTIC_REFERENCES
        ),

        "statement_count": sum(
            len(statements)
            for statements
            in SEMANTIC_REFERENCES.values()
        ),

        "categories": get_semantic_categories()
    }
