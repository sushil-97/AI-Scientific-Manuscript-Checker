import re

from guideline_knowledge_base import (
    get_guidelines_by_framework
)


# --------------------------------------------------
# STUDY DESIGN INDICATORS
# --------------------------------------------------

STUDY_DESIGN_PATTERNS = {

    "CONSORT": [
        r"\brandomi[sz]ed controlled trials?\b",
        r"\brandomi[sz]ed clinical trials?\b",
        r"\brandomi[sz]ed trials?\b",
        r"\brandomi[sz]ed controlled stud(?:y|ies)\b"
    ],

    "STROBE": [
        r"\bobservational stud(?:y|ies)\b",
        r"\bcohort stud(?:y|ies)\b",
        r"\bcase[- ]control stud(?:y|ies)\b",
        r"\bcross[- ]sectional stud(?:y|ies)\b",
        r"\bretrospective cohort\b",
        r"\bprospective cohort\b"
    ],

    "PRISMA": [
        r"\bsystematic reviews?\b",
        r"\bmeta[- ]analys(?:is|es)\b"
    ],

    "ARRIVE": [
        r"\bin vivo animal stud(?:y|ies)\b",
        r"\banimal experiments?\b",
        r"\bmurine models?\b",
        r"\brat models?\b",
        r"\bmouse models?\b",
        r"\banimal models?\b"
    ]
}


# --------------------------------------------------
# STUDY CHARACTERISTIC VALIDATION
# --------------------------------------------------

def is_study_type_detected(
    study_characters,
    study_type
):

    metadata = study_characters.get(
        study_type,
        {}
    )

    if not isinstance(metadata, dict):
        return False

    return metadata.get("detected") is True


# --------------------------------------------------
# STUDY DESIGN EVIDENCE EXTRACTION
# --------------------------------------------------

def extract_guideline_selection_evidence(
    sections
):

    if not isinstance(sections, dict):

        raise TypeError(
            "Manuscript sections must be a dictionary."
        )

    evidence = {
        framework: []
        for framework in STUDY_DESIGN_PATTERNS
    }

    preferred_sections = [
        "title",
        "abstract",
        "methods",
        "experiments"
    ]

    for section_name in preferred_sections:

        section_text = sections.get(
            section_name,
            ""
        )

        if not isinstance(section_text, str):
            continue

        section_text = re.sub(
            r"\s+",
            " ",
            section_text
        ).strip()

        if not section_text:
            continue

        sentences = re.split(
            r"(?<=[.!?])\s+",
            section_text
        )

        for sentence in sentences:

            for framework, patterns in (
                STUDY_DESIGN_PATTERNS.items()
            ):

                for pattern in patterns:

                    match = re.search(
                        pattern,
                        sentence,
                        flags=re.IGNORECASE
                    )

                    if match:

                        evidence[framework].append({
                            "section": section_name,
                            "matched_indicator": (
                                match.group()
                            ),
                            "sentence": sentence.strip()
                        })

                        break

    return evidence


# --------------------------------------------------
# REPORTING FRAMEWORK SELECTION
# --------------------------------------------------

def select_reporting_guidelines(
    study_characters,
    sections
):

    if not isinstance(study_characters, dict):

        raise TypeError(
            "Study characteristics must be a dictionary."
        )

    evidence = (
        extract_guideline_selection_evidence(
            sections
        )
    )

    selected_frameworks = []

    selection_reasons = {}

    # ----------------------------------------------
    # SYSTEMATIC REVIEW PRIORITY
    # ----------------------------------------------

    systematic_review = is_study_type_detected(
        study_characters,
        "systematic_review"
    )

    if systematic_review:

        selected_frameworks.append(
            "PRISMA"
        )

        selection_reasons["PRISMA"] = (
            "Systematic review or meta-analysis "
            "characteristics were detected."
        )

    else:

        # ------------------------------------------
        # RANDOMIZED CONTROLLED TRIALS
        # ------------------------------------------

        clinical_trial = is_study_type_detected(
            study_characters,
            "clinical_trial"
        )

        if clinical_trial and evidence["CONSORT"]:

            selected_frameworks.append(
                "CONSORT"
            )

            selection_reasons["CONSORT"] = (
                "Clinical trial characteristics "
                "and randomized trial indicators "
                "were detected."
            )

        # ------------------------------------------
        # OBSERVATIONAL STUDIES
        # ------------------------------------------

        human_study = is_study_type_detected(
            study_characters,
            "human_study"
        )

        if (
            human_study
            and evidence["STROBE"]
        ):

            selected_frameworks.append(
                "STROBE"
            )

            selection_reasons["STROBE"] = (
                "Human study characteristics "
                "and observational study indicators "
                "were detected."
            )

        # ------------------------------------------
        # ANIMAL RESEARCH
        # ------------------------------------------

        animal_study = is_study_type_detected(
            study_characters,
            "animal_study"
        )

        if animal_study and evidence["ARRIVE"]:

            selected_frameworks.append(
                "ARRIVE"
            )

            selection_reasons["ARRIVE"] = (
                "Animal study characteristics "
                "and animal research indicators "
                "were detected."
            )

    # ----------------------------------------------
    # SELECTION STATUS
    # ----------------------------------------------

    if not selected_frameworks:

        status = "UNDETERMINED"

        reason = (
            "Insufficient evidence to select "
            "a supported reporting framework."
        )

    elif len(selected_frameworks) > 1:

        status = "MULTIPLE_CANDIDATES"

        reason = (
            "Multiple reporting frameworks may "
            "be relevant. Editorial verification "
            "is required."
        )

    else:

        status = "CANDIDATE_SELECTED"

        reason = (
            "A potentially relevant reporting "
            "framework was identified."
        )

    # ----------------------------------------------
    # RETRIEVE SELECTED GUIDELINES
    # ----------------------------------------------

    selected_guidelines = []

    for framework in selected_frameworks:

        selected_guidelines.extend(
            get_guidelines_by_framework(
                framework
            )
        )

    return {
        "status": status,
        "reason": reason,
        "selected_frameworks": selected_frameworks,
        "framework_count": len(
            selected_frameworks
        ),
        "selection_reasons": selection_reasons,
        "selection_evidence": evidence,
        "guidelines": selected_guidelines,
        "guideline_count": len(
            selected_guidelines
        ),
        "editorial_verification_required": True
    }
