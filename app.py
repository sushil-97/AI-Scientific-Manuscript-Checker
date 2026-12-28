import streamlit as st
import tempfile
import os
import hashlib
import json
from datetime import datetime, timezone
from manuscript_checker import analyze_manuscript
from llm_provider import resolve_llm_model

APP_VERSION = "1.1.0"

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Scientific Manuscript Checker",
    page_icon="🔬",
    layout="wide"
)

# ==========================================================
# MANUSCRIPT ANALYSIS MANAGEMENT
# ==========================================================

def calculate_manuscript_fingerprint(uploaded_file):

    return hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()


def reset_analysis_state():

    st.session_state["analysis_result"] = None

    st.session_state["analysis_completed"] = False

    st.session_state["uploaded_filename"] = None

    st.session_state["analysis_error"] = None

    st.session_state["analysis_settings"] = None

    st.session_state["manuscript_fingerprint"] = None


def reset_manuscript_authorization():

    st.session_state[
        "llm_upload_authorization"
    ] = False


def reset_llm_authorization():

    st.session_state[
        "llm_general_authorization"
    ] = False

    reset_manuscript_authorization()


def on_manuscript_upload_change():

    reset_analysis_state()

    reset_llm_authorization()

def run_manuscript_analysis(
    uploaded_file,
    settings
):

    temp_path = None

    try:

        file_extension = os.path.splitext(
            uploaded_file.name
        )[1].lower()

        if file_extension not in {
            ".pdf",
            ".docx",
            ".txt"
        }:

            raise ValueError(
                "Unsupported manuscript format."
            )

        if uploaded_file.size == 0:

            raise ValueError(
                "The uploaded manuscript is empty."
            )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension
        ) as temp_file:

            temp_path = temp_file.name

            temp_file.write(
                uploaded_file.getbuffer()
            )

        result = analyze_manuscript(
            temp_path,
            enable_semantic=settings[
                "enable_semantic"
            ],
            enable_rag=settings[
                "enable_rag"
            ],
            enable_llm=settings[
                "enable_llm"
            ],
            authorize_external_transmission=settings[
                "authorize_external_transmission"
            ],
            llm_model=settings[
                "llm_model"
            ]
        )

        return result

    finally:

        if (
            temp_path
            and os.path.exists(temp_path)
        ):

            os.remove(temp_path)
# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def format_name(value):
    """Convert internal variable names into readable labels."""
    return str(value).replace("_", " ").title()


def status_icon(status):
    """Return an icon based on screening status."""

    if status is None:

        return "○"

    status = str(status).strip().upper()

    # --------------------------------------------------
    # CONSISTENT OR SATISFACTORY SCREENING
    # --------------------------------------------------

    if status in {
        "PASS",
        "CONSISTENT"
    }:

        return "✅"

    # --------------------------------------------------
    # EDITORIAL REVIEW REQUIRED
    # --------------------------------------------------

    if status in {
        "REVIEW",
        "REVIEW_MISSING",
        "REVIEW_WAIVER",
        "REVIEW_EXEMPTION",
        "REVIEW_ANIMAL_ETHICS",
        "DISCREPANCY",
        "POTENTIAL_DISCREPANCY",
        "POTENTIAL_DURC",
        "POSSIBLE_RELEVANCE",
        "NOT_TRACEABLE"
    }:

        return "⚠️"

    # --------------------------------------------------
    # INFORMATIONAL OR CANDIDATE FINDINGS
    # --------------------------------------------------

    if status in {
        "PASS_CANDIDATE",
        "DETECTED",
        "CANDIDATE_EVIDENCE",
        "CANDIDATE_GUIDANCE",
        "INFORMATIONAL_ONLY",
        "COMPLETED"
    }:

        return "ℹ️"

    # --------------------------------------------------
    # NOT APPLICABLE OR NOT EVALUATED
    # --------------------------------------------------

    if status in {
        "NOT_TRIGGERED",
        "NOT_APPLICABLE",
        "NOT_DETECTED",
        "NOT_ASSESSABLE",
        "NOT_EVALUATED",
        "UNDETERMINED",
        "DISABLED"
    }:

        return "○"

    # --------------------------------------------------
    # EXECUTION OR CONFIGURATION ISSUES
    # --------------------------------------------------

    if status in {
        "BLOCKED",
        "CONFIGURATION_ERROR",
        "API_ERROR",
        "INVALID_RESPONSE"
    }:

        return "⚠️"

    return "ℹ️"


# ==========================================================
# DYNAMIC SCREENING MODULE SUMMARY
# ==========================================================

def get_screening_module_statuses(manuscript_report):

    editorial = manuscript_report.get(
        "editorial_screening",
        {}
    )

    discrepancies = manuscript_report.get(
        "discrepancy_checks",
        {}
    )

    reproducibility = manuscript_report.get(
        "reproducibility",
        {}
    )

    modules = {}

    ethics = editorial.get(
        "ethics_consent",
        {}
    )

    if "ethics_status" in ethics:

        modules["Ethics Approval"] = (
            ethics["ethics_status"]
        )

    if "consent_status" in ethics:

        modules["Informed Consent"] = (
            ethics["consent_status"]
        )

    editorial_mapping = {
        "data_availability": "Data Availability",
        "trial_registration": "Clinical Trial Registration",
        "center_screening": "Center Screening",
        "cam": "CAM",
        "durc": "DURC"
    }

    for key, label in editorial_mapping.items():

        module = editorial.get(key, {})

        if isinstance(module, dict):

            if "status" in module:

                modules[label] = module["status"]

    discrepancy_mapping = {
        "statistical_consistency": (
            "Statistical Consistency"
        ),
        "sample_size_consistency": (
            "Sample Size Consistency"
        )
    }

    for key, label in discrepancy_mapping.items():

        module = discrepancies.get(key, {})

        if isinstance(module, dict):

            if "status" in module:

                modules[label] = module["status"]

    if "status" in reproducibility:

        modules["Reproducibility"] = (
            reproducibility["status"]
        )

    return modules
    

def display_status_card(title, status, reason=None):
    """Display a simple module summary card."""

    icon = status_icon(status)

    st.markdown(
        f"### {icon} {title}"
    )

    st.markdown(
        f"**Status:** `{status}`"
    )

    if reason:
        st.write(reason)

# ==========================================================
# ETHICS EVIDENCE VISUALIZATION
# ==========================================================

def render_ethics_evidence(result):

    ethics = result.get(
        "ethics_screening",
        {}
    )

    best_evidence = ethics.get(
        "best_evidence",
        {}
    ) or {}

    evidence_categories = {
        "ethics": "Ethics Approval",
        "consent": "Informed Consent",
        "accordance": "Accordance Statement"
    }

    for key, label in evidence_categories.items():

        st.markdown(f"#### {label}")

        evidence = best_evidence.get(key)

        if isinstance(evidence, dict):

            st.caption(
                "Manuscript section: "
                + str(
                    evidence.get(
                        "section",
                        "Unknown"
                    )
                ).title()
            )

            if evidence.get("sentence"):

                st.info(
                    evidence["sentence"]
                )

            if evidence.get("keyword"):

                st.write(
                    "**Detected indicator:**",
                    evidence["keyword"]
                )

        else:

            st.caption(
                "No supporting statement was "
                "identified by this detector."
            )

    affiliation = ethics.get(
        "affiliation_check",
        {}
    ) or {}

    st.markdown(
        "#### Ethics Institution and Affiliation"
    )

    st.write(
        "**Matching status:**",
        affiliation.get(
            "status",
            "NOT_ASSESSABLE"
        )
    )

    institution_categories = {
        "ethics_institutions": (
            "Ethics Approval Institutions"
        ),
        "matched_institutions": (
            "Matched Author Affiliations"
        ),
        "unmatched_institutions": (
            "Unmatched Institutions"
        )
    }

    for key, label in (
        institution_categories.items()
    ):

        institutions = affiliation.get(
            key,
            []
        ) or []

        if institutions:

            st.write(f"**{label}:**")

            for institution in institutions:

                st.write(f"- {institution}")

    st.caption(
        "Statement detection and institutional "
        "matching do not independently verify "
        "ethics approval or informed consent."
    )

# ==========================================================
# STATISTICAL EVIDENCE VISUALIZATION
# ==========================================================

def render_statistical_evidence(result):

    statistical = result.get(
        "statistical_report",
        {}
    )

    st.markdown(
        "#### Statistical Consistency"
    )

    st.write(
        "**Screening status:**",
        statistical.get(
            "status",
            "NOT_EVALUATED"
        )
    )

    claim_checks = statistical.get(
        "claim_pvalue_checks",
        []
    ) or []

    st.metric(
        "Claim and P-value Comparisons",
        len(claim_checks)
    )

    if claim_checks:

        for index, check in enumerate(
            claim_checks,
            start=1
        ):

            st.markdown(
                f"**Statistical Comparison {index}**"
            )

            if isinstance(check, dict):

                for key, value in check.items():

                    if isinstance(
                        value,
                        (dict, list, tuple)
                    ):

                        st.write(
                            f"**{format_name(key)}**"
                        )

                        st.json(value)

                    else:

                        st.write(
                            f"**{format_name(key)}:**",
                            value
                        )

            else:

                st.write(check)

            st.divider()

    else:

        st.info(
            "No directly comparable statistical "
            "claims were identified."
        )

    st.caption(
        "Statistical screening findings require "
        "verification of the reported analysis, "
        "significance threshold and manuscript context."
    )

# ==========================================================
# PARTICIPANT FLOW VISUALIZATION
# ==========================================================

def render_participant_flow(
    title,
    first_label,
    first_count,
    second_label,
    second_count
):

    st.markdown(f"#### {title}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        first_label,
        first_count
    )

    col2.metric(
        second_label,
        second_count
    )

    difference = None

    if (
        isinstance(first_count, (int, float))
        and not isinstance(first_count, bool)
        and isinstance(second_count, (int, float))
        and not isinstance(second_count, bool)
    ):

        difference = first_count - second_count

    col3.metric(
        "Numerical Difference",
        difference
        if difference is not None
        else "Unknown"
    )

    if (
        difference is not None
        and first_count > 0
        and second_count >= 0
    ):

        maximum = max(
            first_count,
            second_count
        )

        st.write(
            f"**{first_label}: {first_count}**"
        )

        st.progress(
            min(
                1.0,
                float(first_count / maximum)
            )
        )

        st.write(
            f"**{second_label}: {second_count}**"
        )

        st.progress(
            min(
                1.0,
                float(second_count / maximum)
            )
        )

    st.caption(
        "The numerical difference does not "
        "automatically indicate a discrepancy. "
        "The participant populations and study "
        "context must be verified."
    )

# ==========================================================
# SAMPLE SIZE EVIDENCE VISUALIZATION
# ==========================================================

def render_sample_size_evidence(result):

    sample = result.get(
        "sample_size_screening",
        {}
    )

    st.markdown(
        "#### Sample Size Consistency"
    )

    st.write(
        "**Screening status:**",
        sample.get(
            "status",
            "NOT_EVALUATED"
        )
    )

    comparisons = sample.get(
        "same_role_comparisons",
        []
    ) or []

    st.metric(
        "Same-Role Comparisons",
        len(comparisons)
    )

    if comparisons:

        for index, comparison in enumerate(
            comparisons,
            start=1
        ):

            st.markdown(
                f"**Sample Size Comparison {index}**"
            )

            if isinstance(comparison, dict):

                for key, value in comparison.items():

                    if isinstance(
                        value,
                        (dict, list, tuple)
                    ):

                        st.write(
                            f"**{format_name(key)}**"
                        )

                        st.json(value)

                    else:

                        st.write(
                            f"**{format_name(key)}:**",
                            value
                        )

            else:

                st.write(comparison)

            st.divider()

    else:

        st.caption(
            "No same-role comparisons were identified."
        )

    # --------------------------------------------------
    # SCREENING TO RANDOMIZATION
    # --------------------------------------------------

    screening = sample.get(
        "screening_to_randomization"
    )

    if isinstance(screening, dict):

        render_participant_flow(
            title="Screening-to-Randomization Flow",
            first_label="Screened",
            first_count=screening.get("screened"),
            second_label="Randomized",
            second_count=screening.get("randomized")
        )

        evidence = screening.get(
            "evidence"
        )

        if isinstance(evidence, dict):

            st.caption(
                "Section: "
                + str(
                    evidence.get(
                        "section",
                        "Unknown"
                    )
                ).title()
            )

            if evidence.get("text"):

                st.info(evidence["text"])

        st.divider()

    # --------------------------------------------------
    # RANDOMIZATION TO ALLOCATION
    # --------------------------------------------------

    allocation = sample.get(
        "allocation_consistency"
    )

    if isinstance(allocation, dict):

        render_participant_flow(
            title="Randomization-to-Allocation Flow",
            first_label="Randomized",
            first_count=allocation.get(
                "randomized"
            ),
            second_label="Allocated Total",
            second_count=allocation.get(
                "allocated_total"
            )
        )

        allocation_status = allocation.get(
            "result",
            "NOT_EVALUATED"
        )

        st.write(
            f"{status_icon(allocation_status)} "
            f"**Allocation status:** "
            f"`{allocation_status}`"
        )

        st.write(
            "**Participants per arm:**",
            allocation.get(
                "allocated_per_arm",
                "Unknown"
            )
        )

        st.write(
            "**Number of arms:**",
            allocation.get(
                "number_of_arms",
                "Unknown"
            )
        )

        evidence = allocation.get(
            "evidence"
        )

        if isinstance(evidence, dict):

            st.caption(
                "Section: "
                + str(
                    evidence.get(
                        "section",
                        "Unknown"
                    )
                ).title()
            )

            if evidence.get("text"):

                st.info(evidence["text"])

    st.caption(
        "Sample size findings are candidate "
        "editorial observations and must be "
        "interpreted in the context of the study."
    )

# ==========================================================
# SCIENTIFIC EVIDENCE EXPLORER
# ==========================================================

def render_scientific_evidence_explorer(result):

    st.divider()

    st.header(
        "🔎 Scientific Evidence Explorer"
    )

    st.caption(
        "Inspect the supporting manuscript evidence "
        "and calculations used by the automated "
        "scientific screening modules."
    )

    ethics_tab, statistical_tab, sample_tab = (
        st.tabs([
            "Ethics & Consent",
            "Statistical Evidence",
            "Sample Size Evidence"
        ])
    )

    with ethics_tab:

        render_ethics_evidence(result)

    with statistical_tab:

        render_statistical_evidence(result)

    with sample_tab:

        render_sample_size_evidence(result)

    st.info(
        "All displayed evidence represents automated "
        "screening observations. Independent human "
        "editorial verification is required."
    )

# ==========================================================
# SEMANTIC AI RESULTS VISUALIZATION
# ==========================================================

def render_semantic_ai_results(result):

    semantic = result.get(
        "semantic_screening",
        {}
    ) or {}

    status = semantic.get(
        "status",
        "NOT_EVALUATED"
    )

    display_status_card(
        "Semantic AI Screening",
        status,
        semantic.get("reason")
    )

    if status != "COMPLETED":

        st.caption(
            "No completed semantic screening "
            "results are available."
        )

        return

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Sentences Analyzed",
        semantic.get(
            "sentences_analyzed",
            0
        )
    )

    col2.metric(
        "Candidate Findings",
        semantic.get(
            "candidate_count",
            0
        )
    )

    col3.metric(
        "Similarity Threshold",
        semantic.get(
            "similarity_threshold",
            "Unknown"
        )
    )

    findings = semantic.get(
        "findings",
        {}
    ) or {}

    if not any(findings.values()):

        st.info(
            "No candidate semantic evidence "
            "met the configured threshold."
        )

    for category, candidates in findings.items():

        if not candidates:

            continue

        st.markdown(
            f"### {format_name(category)}"
        )

        for index, candidate in enumerate(
            candidates,
            start=1
        ):

            st.markdown(
                f"**Candidate Evidence {index}**"
            )

            st.caption(
                "Section: "
                + str(
                    candidate.get(
                        "section",
                        "Unknown"
                    )
                ).title()
            )

            if candidate.get("sentence"):

                st.info(
                    candidate["sentence"]
                )

            similarity = candidate.get(
                "similarity"
            )

            if (
                isinstance(
                    similarity,
                    (int, float)
                )
                and not isinstance(
                    similarity,
                    bool
                )
                and -1 <= similarity <= 1
            ):

                st.write(
                    f"**Semantic similarity:** "
                    f"{similarity:.4f}"
                )

                st.progress(
                    float(max(0, similarity))
                )

            if candidate.get(
                "context_classification"
            ):

                st.write(
                    "**Context classification:**",
                    candidate[
                        "context_classification"
                    ]
                )

            if candidate.get(
                "reference_statement"
            ):

                with st.expander(
                    "View Reference Statement"
                ):

                    st.write(
                        candidate[
                            "reference_statement"
                        ]
                    )

            st.divider()

    st.caption(
        "Semantic similarity measures textual "
        "relatedness. It does not establish "
        "scientific correctness, policy compliance "
        "or the probability that a finding is valid."
    )

# ==========================================================
# RAG GUIDELINE RESULTS VISUALIZATION
# ==========================================================

def render_rag_guideline_results(result):

    rag = result.get(
        "rag_screening",
        {}
    ) or {}

    status = rag.get(
        "status",
        "NOT_EVALUATED"
    )

    display_status_card(
        "RAG Scientific Guideline Retrieval",
        status,
        rag.get("reason")
    )

    if status == "DISABLED":

        st.caption(
            "RAG guideline retrieval was "
            "not enabled for this analysis."
        )

        return

    frameworks = rag.get(
        "selected_frameworks",
        []
    ) or []

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Candidate Frameworks",
        len(frameworks)
    )

    col2.metric(
        "Retrieval Queries",
        rag.get(
            "queries_executed",
            0
        )
    )

    col3.metric(
        "Retrieved Guidelines",
        rag.get(
            "retrieved_count",
            0
        )
    )

    if frameworks:

        st.write(
            "**Candidate reporting frameworks:**",
            ", ".join(frameworks)
        )

    else:

        st.info(
            "No candidate reporting framework "
            "was identified."
        )

    st.write(
        "**Knowledge base version:**",
        rag.get(
            "knowledge_base_version",
            "Unknown"
        )
    )

    guidelines = rag.get(
        "retrieved_guidelines",
        []
    ) or []

    if not guidelines:

        st.caption(
            "No retrieved guideline records "
            "are available."
        )

    for guideline in guidelines:

        guideline_id = guideline.get(
            "guideline_id",
            "Unknown"
        )

        topic = format_name(
            guideline.get(
                "topic",
                "Unknown"
            )
        )

        with st.expander(
            f"{guideline_id} — {topic}"
        ):

            st.write(
                "**Framework:**",
                guideline.get(
                    "framework",
                    "Unknown"
                )
            )

            st.write(
                "**Guideline version:**",
                guideline.get(
                    "guideline_version",
                    "Unknown"
                )
            )

            st.write(
                "**Source item:**",
                guideline.get(
                    "source_item",
                    "Unknown"
                )
            )

            if guideline.get(
                "recommendation"
            ):

                st.markdown(
                    "**Reporting Recommendation**"
                )

                st.write(
                    guideline["recommendation"]
                )

            similarity = guideline.get(
                "similarity"
            )

            if (
                isinstance(
                    similarity,
                    (int, float)
                )
                and not isinstance(
                    similarity,
                    bool
                )
                and -1 <= similarity <= 1
            ):

                st.write(
                    f"**Retrieval similarity:** "
                    f"{similarity:.4f}"
                )

                st.progress(
                    float(max(0, similarity))
                )

            if guideline.get(
                "retrieval_query"
            ):

                st.write(
                    "**Retrieval query:**",
                    guideline["retrieval_query"]
                )

            source_url = guideline.get(
                "source_url"
            )

            if (
                isinstance(source_url, str)
                and source_url.startswith(
                    "https://"
                )
            ):

                st.link_button(
                    "View Original Guideline",
                    source_url
                )

            st.caption(
                "Candidate reporting guidance"
            )

    st.warning(
        "The guideline knowledge base has "
        "partial coverage. Retrieved recommendations "
        "do not establish manuscript compliance "
        "or noncompliance."
    )

# ==========================================================
# LLM EDITORIAL EXPLANATION VISUALIZATION
# ==========================================================

def render_llm_editorial_results(result):

    llm = result.get(
        "llm_screening",
        {}
    ) or {}

    status = llm.get(
        "status",
        "NOT_EVALUATED"
    )

    display_status_card(
        "LLM Editorial Explanations",
        status,
        llm.get("reason")
    )

    if status == "DISABLED":

        st.caption(
            "LLM editorial explanations were "
            "not enabled for this analysis."
        )

        return

    if status == "BLOCKED":

        st.warning(
            "External transmission was "
            "not authorized."
        )

        return

    if status == "NO_FINDINGS":

        st.info(
            "No supported structured editorial "
            "findings were available for explanation."
        )

        return

    if status != "COMPLETED":

        st.warning(
            "No completed LLM explanation "
            "is available."
        )

        if llm.get("error_type"):

            st.caption(
                "Error category: "
                + str(llm["error_type"])
            )

        return

    if not llm.get(
        "response_validation_passed",
        False
    ):

        st.warning(
            "The LLM response has not passed "
            "structural validation."
        )

        return

    st.write(
        "**AI provider:**",
        llm.get(
            "provider",
            "Unknown"
        )
    )

    st.write(
        "**Model:**",
        llm.get(
            "model",
            "Unknown"
        )
    )

    explanation = llm.get(
        "editorial_explanation",
        {}
    ) or {}

    st.subheader(
        "AI-generated Editorial Summary"
    )

    if explanation.get("summary"):

        st.text(
            explanation["summary"]
        )

    findings = explanation.get(
        "findings",
        []
    ) or []

    if findings:

        st.subheader(
            "Editorial Finding Explanations"
        )

        for finding in findings:

            finding_id = finding.get(
                "finding_id",
                "Unknown"
            )

            with st.expander(
                f"Editorial Finding {finding_id}",
                expanded=True
            ):

                st.markdown(
                    "**Explanation**"
                )

                st.text(
                    finding.get(
                        "explanation",
                        "Not available"
                    )
                )

                st.markdown(
                    "**Suggested Editorial Action**"
                )

                st.text(
                    finding.get(
                        "recommendation",
                        "Not available"
                    )
                )

    limitations = explanation.get(
        "limitations",
        []
    ) or []

    if limitations:

        st.subheader(
            "AI-generated Limitations"
        )

        for limitation in limitations:

            st.text(
                "• " + str(limitation)
            )

    st.divider()

    st.subheader(
        "Editorial Safeguards"
    )

    safeguards = {
        "External transmission attempted": (
            llm.get(
                "external_transmission_attempted",
                False
            )
        ),
        "Response structure validated": (
            llm.get(
                "response_validation_passed",
                False
            )
        ),
        "Scientific accuracy verified": (
            llm.get(
                "semantic_accuracy_verified",
                False
            )
        ),
        "Editorial decision modified": (
            llm.get(
                "editorial_decision_modified",
                False
            )
        ),
        "Human verification required": (
            llm.get(
                "human_verification_required",
                True
            )
        )
    }

    for label, value in safeguards.items():

        st.write(
            f"**{label}:**",
            "Yes" if value else "No"
        )

    st.warning(
        "AI-generated explanations may contain "
        "errors or unsupported interpretations. "
        "Structural response validation does not "
        "establish factual accuracy. All suggested "
        "editorial actions require human verification."
    )


# ==========================================================
# HYBRID AI RESULTS DASHBOARD
# ==========================================================

def render_hybrid_ai_dashboard(result):

    st.divider()

    st.header(
        "🧠 Hybrid AI Screening Results"
    )

    st.caption(
        "Optional semantic screening, scientific "
        "guideline retrieval and AI-generated "
        "editorial explanations."
    )

    ai_modules = {
        "Semantic AI": "semantic_screening",
        "RAG Retrieval": "rag_screening",
        "LLM Explanations": "llm_screening"
    }

    columns = st.columns(3)

    for column, (label, key) in zip(
        columns,
        ai_modules.items()
    ):

        module = result.get(
            key,
            {}
        ) or {}

        status = module.get(
            "status",
            "NOT_EVALUATED"
        )

        column.metric(
            label,
            status
        )

    semantic_tab, rag_tab, llm_tab = (
        st.tabs([
            "Semantic AI",
            "RAG Guidelines",
            "LLM Explanations"
        ])
    )

    with semantic_tab:

        render_semantic_ai_results(
            result
        )

    with rag_tab:

        render_rag_guideline_results(
            result
        )

    with llm_tab:

        render_llm_editorial_results(
            result
        )

    st.info(
        "Optional AI findings provide supplementary "
        "editorial decision support. They do not "
        "automatically override the rule-based "
        "screening outcome."
    )


# ==========================================================
# ENHANCED EDITORIAL TEXT REPORT
# ==========================================================

def build_enhanced_editorial_report(
    uploaded_filename,
    result
):

    manuscript_report = result["manuscript_report"]

    overall = result["overall_decision"]

    original_report = build_editorial_report(
        uploaded_filename,
        manuscript_report,
        overall
    )

    lines = [original_report, ""]

    lines.append("=" * 65)
    lines.append("EXTENDED SCIENTIFIC SCREENING")
    lines.append("=" * 65)

    lines.append(
        f"Application Version: {APP_VERSION}"
    )

    lines.append(
        "Exported At (UTC): "
        + datetime.now(timezone.utc).isoformat()
    )

    lines.append("")

    # --------------------------------------------------
    # CLINICAL TRIAL REGISTRATION
    # --------------------------------------------------

    lines.append("CLINICAL TRIAL REGISTRATION")
    lines.append("-" * 65)

    editorial = manuscript_report.get(
        "editorial_screening",
        {}
    )

    trial = editorial.get(
        "trial_registration",
        {}
    )

    lines.append(
        f"Status: "
        f"{trial.get('status', 'NOT_EVALUATED')}"
    )

    lines.append(
        f"Reason: "
        f"{trial.get('reason', 'Not available')}"
    )

    registration_ids = trial.get(
        "registration_ids",
        []
    ) or []

    current_study_ids = trial.get(
        "current_study_ids",
        []
    ) or []

    lines.append(
        "Detected Registration IDs: "
        + (
            ", ".join(registration_ids)
            if registration_ids
            else "None detected"
        )
    )

    lines.append(
        "Current Study Candidates: "
        + (
            ", ".join(current_study_ids)
            if current_study_ids
            else "None detected"
        )
    )

    lines.append(
        "Registration validity and timing require "
        "independent editorial verification."
    )

    lines.append("")

    # --------------------------------------------------
    # SEMANTIC AI SCREENING
    # --------------------------------------------------

    lines.append("SEMANTIC AI SCREENING")
    lines.append("-" * 65)

    semantic = result.get(
        "semantic_screening",
        {}
    ) or {}

    lines.append(
        f"Status: "
        f"{semantic.get('status', 'NOT_EVALUATED')}"
    )

    if semantic.get("reason"):

        lines.append(
            f"Reason: {semantic['reason']}"
        )

    if semantic.get("status") == "COMPLETED":

        lines.append(
            "Sentences Analyzed: "
            + str(
                semantic.get(
                    "sentences_analyzed",
                    0
                )
            )
        )

        lines.append(
            "Candidate Findings: "
            + str(
                semantic.get(
                    "candidate_count",
                    0
                )
            )
        )

        lines.append(
            "Similarity Threshold: "
            + str(
                semantic.get(
                    "similarity_threshold",
                    "Unknown"
                )
            )
        )

        findings = semantic.get(
            "findings",
            {}
        ) or {}

        for category, candidates in findings.items():

            if not candidates:

                continue

            lines.append("")
            lines.append(format_name(category))

            for candidate in candidates:

                lines.append(
                    "Section: "
                    + str(
                        candidate.get(
                            "section",
                            "Unknown"
                        )
                    )
                )

                lines.append(
                    "Similarity: "
                    + str(
                        candidate.get(
                            "similarity",
                            "Unknown"
                        )
                    )
                )

                lines.append(
                    "Evidence: "
                    + str(
                        candidate.get(
                            "sentence",
                            "Not available"
                        )
                    )
                )

                lines.append(
                    "Reference Statement: "
                    + str(
                        candidate.get(
                            "reference_statement",
                            "Not available"
                        )
                    )
                )

                lines.append("")

    lines.append(
        "Semantic similarity does not establish "
        "scientific correctness or policy compliance."
    )

    lines.append("")

    # --------------------------------------------------
    # RAG GUIDELINE RETRIEVAL
    # --------------------------------------------------

    lines.append("RAG GUIDELINE RETRIEVAL")
    lines.append("-" * 65)

    rag = result.get(
        "rag_screening",
        {}
    ) or {}

    lines.append(
        f"Status: "
        f"{rag.get('status', 'NOT_EVALUATED')}"
    )

    if rag.get("reason"):

        lines.append(
            f"Reason: {rag['reason']}"
        )

    frameworks = rag.get(
        "selected_frameworks",
        []
    ) or []

    lines.append(
        "Candidate Frameworks: "
        + (
            ", ".join(frameworks)
            if frameworks
            else "None"
        )
    )

    lines.append(
        "Knowledge Base Version: "
        + str(
            rag.get(
                "knowledge_base_version",
                "Not available"
            )
        )
    )

    guidelines = rag.get(
        "retrieved_guidelines",
        []
    ) or []

    lines.append(
        f"Retrieved Guidelines: {len(guidelines)}"
    )

    for guideline in guidelines:

        lines.append("")

        lines.append(
            f"Guideline ID: "
            f"{guideline.get('guideline_id', 'Unknown')}"
        )

        lines.append(
            f"Framework: "
            f"{guideline.get('framework', 'Unknown')}"
        )

        lines.append(
            f"Version: "
            f"{guideline.get('guideline_version', 'Unknown')}"
        )

        lines.append(
            f"Topic: "
            f"{format_name(guideline.get('topic', 'Unknown'))}"
        )

        lines.append(
            f"Recommendation: "
            f"{guideline.get('recommendation', 'Not available')}"
        )

        lines.append(
            f"Similarity: "
            f"{guideline.get('similarity', 'Unknown')}"
        )

        lines.append(
            f"Source: "
            f"{guideline.get('source_url', 'Not available')}"
        )

        lines.append(
            f"Source Item: "
            f"{guideline.get('source_item', 'Unknown')}"
        )

    lines.append("")

    lines.append(
        "Guideline coverage is partial. "
        "Manuscript compliance has not been assessed."
    )

    lines.append("")

    # --------------------------------------------------
    # LLM EDITORIAL EXPLANATIONS
    # --------------------------------------------------

    lines.append("LLM EDITORIAL EXPLANATIONS")
    lines.append("-" * 65)

    llm = result.get(
        "llm_screening",
        {}
    ) or {}

    lines.append(
        f"Status: "
        f"{llm.get('status', 'NOT_EVALUATED')}"
    )

    if llm.get("reason"):

        lines.append(
            f"Reason: {llm['reason']}"
        )

    if (
        llm.get("status") == "COMPLETED"
        and llm.get("response_validation_passed")
        is True
    ):

        lines.append(
            f"Provider: "
            f"{llm.get('provider', 'Unknown')}"
        )

        lines.append(
            f"Model: "
            f"{llm.get('model', 'Unknown')}"
        )

        explanation = llm.get(
            "editorial_explanation",
            {}
        ) or {}

        lines.append("")
        lines.append("AI-generated Summary:")

        lines.append(
            str(
                explanation.get(
                    "summary",
                    "Not available"
                )
            )
        )

        for finding in explanation.get(
            "findings",
            []
        ):

            lines.append("")

            lines.append(
                f"Finding ID: "
                f"{finding.get('finding_id', 'Unknown')}"
            )

            lines.append(
                f"Explanation: "
                f"{finding.get('explanation', 'Not available')}"
            )

            lines.append(
                f"Suggested Action: "
                f"{finding.get('recommendation', 'Not available')}"
            )

        lines.append("")
        lines.append("AI-generated Limitations:")

        for limitation in explanation.get(
            "limitations",
            []
        ):

            lines.append(
                f"- {limitation}"
            )

    lines.append("")

    safeguards = {
        "External Transmission Attempted": (
            llm.get(
                "external_transmission_attempted",
                False
            )
        ),
        "Response Structure Validated": (
            llm.get(
                "response_validation_passed",
                False
            )
        ),
        "Scientific Accuracy Verified": (
            llm.get(
                "semantic_accuracy_verified",
                False
            )
        ),
        "Editorial Decision Modified": (
            llm.get(
                "editorial_decision_modified",
                False
            )
        )
    }

    for label, value in safeguards.items():

        lines.append(
            f"{label}: "
            + ("Yes" if value else "No")
        )

    lines.append("")
    lines.append("=" * 65)
    lines.append("EDITORIAL DISCLAIMER")
    lines.append("=" * 65)

    lines.append(
        "This report contains automated scientific "
        "screening observations and candidate findings."
    )

    lines.append(
        "It does not establish scientific validity, "
        "research misconduct, guideline compliance "
        "or suitability for publication."
    )

    lines.append(
        "AI-generated explanations may contain errors."
    )

    lines.append(
        "Independent human editorial verification "
        "is required."
    )

    lines.append(
        "CONFIDENTIAL: This report may contain "
        "unpublished manuscript evidence."
    )

    return "\n".join(lines)


# ==========================================================
# STRUCTURED JSON REPORT GENERATION
# ==========================================================

def build_structured_json_report(
    uploaded_filename,
    result,
    analysis_settings=None,
    manuscript_fingerprint=None
):

    if analysis_settings is None:

        analysis_settings = {}

    report = {
        "metadata": {
            "report_schema_version": "1.0",
            "application_version": APP_VERSION,
            "application_name": (
                "AI Scientific Manuscript Checker"
            ),
            "exported_at_utc": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),
            "manuscript_filename": uploaded_filename,
            "manuscript_sha256": (
                manuscript_fingerprint
            ),
            "human_verification_required": True,
            "confidentiality_notice": (
                "This report may contain unpublished "
                "manuscript evidence."
            )
        },

        "analysis_configuration": {
            "enable_semantic": (
                analysis_settings.get(
                    "enable_semantic",
                    False
                )
            ),
            "enable_rag": (
                analysis_settings.get(
                    "enable_rag",
                    False
                )
            ),
            "enable_llm": (
                analysis_settings.get(
                    "enable_llm",
                    False
                )
            ),
            "authorize_external_transmission": (
                analysis_settings.get(
                    "authorize_external_transmission",
                    False
                )
            ),
            "llm_model": (
                analysis_settings.get(
                    "llm_model"
                )
            )
        },

        "overall_screening": result.get(
            "overall_decision",
            {}
        ),

        "manuscript_report": result.get(
            "manuscript_report",
            {}
        ),

        "scientific_evidence": {
            "ethics_screening": result.get(
                "ethics_screening",
                {}
            ),
            "trial_registration_screening": (
                result.get(
                    "trial_registration_screening",
                    {}
                )
            ),
            "statistical_report": result.get(
                "statistical_report",
                {}
            ),
            "sample_size_screening": result.get(
                "sample_size_screening",
                {}
            ),
            "reproducibility_report": result.get(
                "reproducibility_report",
                {}
            )
        },

        "hybrid_ai_screening": {
            "semantic_screening": result.get(
                "semantic_screening",
                {}
            ),
            "rag_screening": result.get(
                "rag_screening",
                {}
            ),
            "llm_screening": result.get(
                "llm_screening",
                {}
            )
        },

        "limitations": [
            (
                "Automated screening does not "
                "establish scientific validity."
            ),
            (
                "Candidate discrepancies do not "
                "establish research misconduct."
            ),
            (
                "Retrieved guidelines do not "
                "establish reporting compliance."
            ),
            (
                "AI-generated explanations require "
                "independent editorial verification."
            )
        ]
    }

    return json.dumps(
        report,
        indent=2,
        ensure_ascii=False,
        allow_nan=False
    )


    
def build_editorial_report(
    uploaded_filename,
    manuscript_report,
    overall
):
    """Create a downloadable editorial screening report."""

    lines = []

    lines.append(
        "AI SCIENTIFIC MANUSCRIPT QUALITY & DISCREPANCY CHECKER"
    )
    lines.append("=" * 65)
    lines.append("")

    lines.append(
        f"Manuscript: {uploaded_filename}"
    )

    lines.append(
        f"Overall Decision: {overall['overall_status']}"
    )

    lines.append(
        f"Review Flags: {overall['review_count']}"
    )

    lines.append("")

    # ------------------------------------------------------
    # REVIEW PRIORITIES
    # ------------------------------------------------------

    lines.append("EDITORIAL REVIEW PRIORITIES")
    lines.append("-" * 65)

    if overall["review_items"]:

        for item in overall["review_items"]:

            lines.append(
                f"{item['module']} — {item['status']}"
            )

            lines.append(
                f"Reason: {item['reason']}"
            )

            lines.append("")

    else:

        lines.append(
            "No review-level findings were detected."
        )

        lines.append("")


    # ------------------------------------------------------
    # EDITORIAL SCREENING
    # ------------------------------------------------------

    lines.append("EDITORIAL & POLICY SCREENING")
    lines.append("-" * 65)

    editorial = manuscript_report[
        "editorial_screening"
    ]

    ethics = editorial["ethics_consent"]

    lines.append(
        f"Ethics: {ethics.get('ethics_status', 'UNKNOWN')}"
    )

    lines.append(
        f"Consent: {ethics.get('consent_status', 'UNKNOWN')}"
    )

    lines.append(
        "Ethics Statement Detected: "
        + (
            "Yes"
            if ethics.get("ethics_statement_detected")
            else "No"
        )
    )

    lines.append(
        "Accordance Statement Detected: "
        + (
            "Yes"
            if ethics.get("accordance_statement_detected")
            else "No"
        )
    )

    lines.append("")


    data = editorial["data_availability"]

    lines.append(
        f"Data Availability: {data.get('status', 'UNKNOWN')}"
    )

    lines.append(
        f"Reason: {data.get('reason', 'Not available')}"
    )

    lines.append("")


    center = editorial["center_screening"]

    lines.append(
        f"Center Screening: {center.get('status', 'UNKNOWN')}"
    )

    lines.append(
        f"Classification: "
        f"{center.get('classification', 'UNKNOWN')}"
    )

    lines.append("")


    cam = editorial["cam"]

    lines.append(
        f"CAM: {cam.get('status', 'UNKNOWN')}"
    )

    lines.append("")


    durc = editorial["durc"]

    lines.append(
        f"DURC: {durc.get('status', 'UNKNOWN')}"
    )

    lines.append("")


    # ------------------------------------------------------
    # CONSISTENCY CHECKS
    # ------------------------------------------------------

    lines.append("CONSISTENCY & DISCREPANCY CHECKS")
    lines.append("-" * 65)

    discrepancies = manuscript_report[
        "discrepancy_checks"
    ]

    statistical = discrepancies[
        "statistical_consistency"
    ]

    lines.append(
        f"Statistical Consistency: "
        f"{statistical.get('status', 'UNKNOWN')}"
    )

    lines.append(
        f"Claim Consistency: "
        f"{statistical.get('claim_consistency', 'UNKNOWN')}"
    )

    lines.append(
        f"Numeric Traceability: "
        f"{statistical.get('numeric_traceability', 'UNKNOWN')}"
    )

    lines.append(
        f"Reason: {statistical.get('reason', 'Not available')}"
    )

    lines.append("")


    sample = discrepancies[
        "sample_size_consistency"
    ]

    lines.append(
        f"Sample Size Consistency: "
        f"{sample.get('status', 'UNKNOWN')}"
    )

    lines.append(
        f"Applicability: "
        f"{sample.get('applicability', 'UNKNOWN')}"
    )

    lines.append("")


    # ------------------------------------------------------
    # REPRODUCIBILITY
    # ------------------------------------------------------

    lines.append("REPRODUCIBILITY ASSESSMENT")
    lines.append("-" * 65)

    reproducibility = manuscript_report[
        "reproducibility"
    ]

    lines.append(
        f"Status: {reproducibility.get('status', 'UNKNOWN')}"
    )

    lines.append("")

    lines.append("Reported:")

    for item in reproducibility.get(
        "reported",
        []
    ):
        lines.append(
            f"  - {format_name(item)}"
        )

    lines.append("")

    lines.append("Explicitly Unavailable:")

    for item in reproducibility.get(
        "explicitly_unavailable",
        []
    ):
        lines.append(
            f"  - {format_name(item)}"
        )

    lines.append("")

    lines.append("Not Detected:")

    for item in reproducibility.get(
        "not_detected",
        []
    ):
        lines.append(
            f"  - {format_name(item)}"
        )

    lines.append("")
    lines.append("=" * 65)

    lines.append(
        "Automated screening result — human editorial "
        "verification is required."
    )

    return "\n".join(lines)

# ==========================================================
# TITLE
# ==========================================================

st.title(
    "🔬 AI Scientific Manuscript Quality & Discrepancy Checker"
)

st.write(
    "Automated editorial screening for scientific manuscripts, "
    "including policy checks, discrepancy detection, statistical "
    "consistency, and reproducibility assessment."
)

st.info(
    "This system is designed as an editorial decision-support tool. "
    "All findings should be verified by a human editor."
)

# ==========================================================
# HYBRID AI SCREENING CONFIGURATION
# ==========================================================

with st.sidebar:

    st.header("Screening Configuration")

    st.success(
        "Rule-based screening is always enabled."
    )

    enable_semantic = st.checkbox(
        "Enable Semantic AI Screening",
        value=False,
        help=(
            "Identify candidate scientific evidence "
            "using semantic similarity."
        )
    )

    enable_rag = st.checkbox(
        "Enable RAG Guideline Retrieval",
        value=False,
        help=(
            "Retrieve relevant scientific reporting "
            "guidelines from CONSORT, STROBE, "
            "PRISMA and ARRIVE."
        )
    )

    enable_llm = st.checkbox(
        "Enable LLM Editorial Explanations",
        value=False,
        key="llm_enabled",
        on_change=reset_llm_authorization,
        help=(
            "Generate editorial explanations using "
            "an external AI provider."
        )
    )

    authorize_external_transmission = False
    llm_model = None
    model_configuration_valid = True

    if enable_llm:

        st.warning(
            "Structured findings may contain confidential "
            "scientific information and may be transmitted "
            "to an external AI provider."
        )

        authorize_external_transmission = st.checkbox(
            "I am authorized to transmit these findings.",
            key="llm_general_authorization",
            on_change=reset_manuscript_authorization
        )

        model_input = st.text_input(
            "OpenAI Model",
            value="",
            help=(
                "Enter a model identifier, never an API key. "
                "Leave blank to use OPENAI_MODEL."
            )
        ).strip()

        if model_input:
            try:
                llm_model = resolve_llm_model(
                    model_input
                )

            except ValueError:
                model_configuration_valid = False

                st.error(
                    "Invalid OpenAI model identifier."
                )

    st.divider()

    st.subheader("Application Information")

    st.write(f"Version: {APP_VERSION}")

    st.caption(
        "All scientific findings require "
        "human editorial verification."
    )

    st.caption(
        "Optional AI screening settings are applied "
        "when manuscript analysis is initiated."
    )

# ==========================================================
# SESSION STATE INITIALIZATION
# ==========================================================

default_state = {
    "analysis_result": None,
    "analysis_completed": False,
    "uploaded_filename": None,
    "analysis_error": None,
    "manuscript_fingerprint": None,
    "analysis_settings": None
}

for key, value in default_state.items():

    if key not in st.session_state:

        st.session_state[key] = value

# ==========================================================
# FILE UPLOAD
# ==========================================================

st.header("Upload Manuscript")

st.warning(
    "Only upload manuscripts you are authorized "
    "to process. Do not upload confidential "
    "manuscripts to a public or unapproved "
    "deployment. Exported reports may contain "
    "unpublished evidence."
)

uploaded_file = st.file_uploader(
    "Upload a scientific manuscript",
    type=["pdf", "docx", "txt"],
    key="manuscript_upload",
    on_change=on_manuscript_upload_change
)

# ==========================================================
# ANALYSIS
# ==========================================================

if uploaded_file is None:

    reset_analysis_state()


if uploaded_file is not None:

    st.success(
        f"Manuscript ready for analysis: "
        f"{uploaded_file.name}"
    )

    show_debug = st.sidebar.checkbox(
        "Developer Debug Mode",
        value=False
    )

    current_fingerprint = (
        calculate_manuscript_fingerprint(
            uploaded_file
        )
    )

    if (
        st.session_state["manuscript_fingerprint"]
        != current_fingerprint
        or st.session_state["uploaded_filename"]
        != uploaded_file.name
    ):

        reset_analysis_state()

        st.session_state[
            "manuscript_fingerprint"
        ] = current_fingerprint

        st.session_state[
            "uploaded_filename"
        ] = uploaded_file.name

        st.session_state[
            "llm_upload_authorization"
        ] = False

    current_settings = {
        "enable_semantic": enable_semantic,
        "enable_rag": enable_rag,
        "enable_llm": enable_llm,
        "authorize_external_transmission": False,
        "llm_model": llm_model
    }

    if enable_llm:

        manuscript_authorized = st.checkbox(
            "Authorize external transmission "
            "for this specific manuscript",
            key="llm_upload_authorization"
        )

        current_settings[
            "authorize_external_transmission"
        ] = (
            authorize_external_transmission
            and manuscript_authorized
        )

    if st.button(
        "Analyze Manuscript",
        disabled=not model_configuration_valid,
        type="primary",
        use_container_width=True
    ):

        st.session_state["analysis_result"] = None

        st.session_state["analysis_completed"] = False

        st.session_state["analysis_error"] = None

        st.session_state["analysis_settings"] = None

        try:

            with st.spinner(
                "Analyzing manuscript..."
            ):

                result = run_manuscript_analysis(
                    uploaded_file,
                    current_settings
                )

            st.session_state[
                "analysis_result"
            ] = result

            st.session_state[
                "analysis_completed"
            ] = True

            st.session_state[
                "analysis_settings"
            ] = current_settings.copy()

        except Exception as error:

            st.session_state[
                "analysis_error"
            ] = type(error).__name__

    if st.session_state["analysis_error"]:

        st.error(
            "Manuscript analysis failed. "
            "Please verify the file and configuration."
        )

        if show_debug:

            st.caption(
                "Error type: "
                + st.session_state["analysis_error"]
            )

    if (
        st.session_state["analysis_completed"]
        and st.session_state["analysis_result"]
        is not None
    ):

        if (
            st.session_state["analysis_settings"]
            != current_settings
        ):

            st.warning(
                "Screening settings have changed. "
                "The displayed results belong to the "
                "previous analysis. Run the analysis "
                "again to apply the new settings."
            )

        try:

            result = st.session_state[
                "analysis_result"
            ]

            # --------------------------------------------------
            # DEVELOPER DEBUG OUTPUT
            # --------------------------------------------------

            if show_debug:

                st.divider()
            
                st.markdown(
                    """
                    ## 🛠️ Developer Diagnostics
            
                    Internal detection evidence and intermediate outputs used for
                    validation and troubleshooting. These results are not part of
                    the final editorial assessment.
                    """
                )
            
                # --------------------------------------------------
                # STUDY CLASSIFICATION
                # --------------------------------------------------
            
                with st.expander(
                    "🧬 Study Classification",
                    expanded=True
                ):
            
                    st.caption(
                        "Detected manuscript study types and supporting indicators."
                    )
            
                    st.json(
                        result["study_characters"]
                    )
            
                    st.markdown("**Computational Subtype**")
            
                    st.json(
                        result["computational_subtype"]
                    )


                # --------------------------------------------------
                # ETHICS, CONSENT & ACCORDANCE
                # --------------------------------------------------

                with st.expander(
                    "⚖️ Ethics, Consent & Accordance"
                ):
                
                    ethics_screening = result["ethics_screening"]
                
                    best_evidence = ethics_screening.get(
                        "best_evidence",
                        {}
                    )
                
                    # --------------------------------------------------
                    # ETHICS
                    # --------------------------------------------------
                
                    st.markdown("#### 🏛️ Ethics Approval")
                
                    st.write(
                        "**Status:**",
                        ethics_screening["ethics_status"]
                    )
                
                    ethics_statement = best_evidence.get(
                        "ethics"
                    )
                
                    if ethics_statement:
                
                        st.info(
                            ethics_statement["sentence"]
                        )
                
                        st.caption(
                            f"Section: {ethics_statement['section']} "
                            f"• Indicator: {ethics_statement['keyword']}"
                        )
                
                    else:
                
                        st.caption(
                            "No ethics approval statement detected."
                        )
                
                
                    # --------------------------------------------------
                    # CONSENT
                    # --------------------------------------------------
                
                    st.markdown("#### ✍️ Informed Consent")
                
                    st.write(
                        "**Status:**",
                        ethics_screening["consent_status"]
                    )
                
                    st.write(
                        "**Waiver Detected:**",
                        "Yes"
                        if ethics_screening[
                            "consent_waiver_detected"
                        ]
                        else "No"
                    )
                
                    consent_statement = best_evidence.get(
                        "consent"
                    )
                
                    if consent_statement:
                
                        st.info(
                            consent_statement["sentence"]
                        )
                
                        st.caption(
                            f"Section: {consent_statement['section']} "
                            f"• Indicator: {consent_statement['keyword']}"
                        )
                
                    else:
                
                        st.caption(
                            "No informed consent statement detected."
                        )
                
                
                    # --------------------------------------------------
                    # ACCORDANCE
                    # --------------------------------------------------
                
                    st.markdown("#### 📜 Accordance Statement")
                
                    st.write(
                        "**Detected:**",
                        "Yes"
                        if ethics_screening[
                            "accordance_statement_detected"
                        ]
                        else "No"
                    )
                
                    accordance_statement = best_evidence.get(
                        "accordance"
                    )
                
                    if accordance_statement:
                
                        st.info(
                            accordance_statement["sentence"]
                        )
                
                        st.caption(
                            f"Section: {accordance_statement['section']} "
                            f"• Indicator: {accordance_statement['keyword']}"
                        )
                
                    else:
                
                        st.caption(
                            "No accordance statement detected."
                        )
                                          
                                     
                    
                    affiliation_check = ethics_screening.get(
                        "affiliation_check",
                        {}
                    )
                    
                    st.markdown(
                        "#### 🏥 Ethics Institution / Affiliation Check"
                    )
                    
                    match_status = affiliation_check.get(
                        "status",
                        "NOT_ASSESSABLE"
                    )
                    
                    if match_status == "FULL_MATCH":
                    
                        st.success("FULL MATCH")
                    
                    elif match_status == "PARTIAL_MATCH":
                    
                        st.warning("PARTIAL MATCH")
                    
                    elif match_status == "NO_MATCH":
                    
                        st.warning("NO MATCH")
                    
                    else:
                    
                        st.info("NOT ASSESSABLE")
                    
                    
                    ethics_institutions = affiliation_check.get(
                        "ethics_institutions",
                        []
                    )
                    
                    if ethics_institutions:
                    
                        st.write(
                            "**Ethics Approval Institution(s):**"
                        )
                    
                        for institution in ethics_institutions:
                            st.write(f"- {institution}")
                    
                    
                    matched_institutions = affiliation_check.get(
                        "matched_institutions",
                        []
                    )
                    
                    if matched_institutions:
                    
                        st.write(
                            "**Matched Author Affiliation(s):**"
                        )
                    
                        for institution in matched_institutions:
                            st.write(f"- {institution}")
                    
                    
                    unmatched_institutions = affiliation_check.get(
                        "unmatched_institutions",
                        []
                    )
                    
                    if unmatched_institutions:
                    
                        st.write(
                            "**No Affiliation Match Found:**"
                        )
                    
                        for institution in unmatched_institutions:
                            st.write(f"- {institution}")

                    
            
                # --------------------------------------------------
                # CENTER DETECTION
                # --------------------------------------------------
            
                with st.expander(
                    "🏥 Center Detection"
                ):
            
                    st.caption(
                        "Evidence used to classify the manuscript as "
                        "single-center, multi-center, or undetermined."
                    )
            
                    st.json(
                        result["center_findings"]
                    )
            
            
                # --------------------------------------------------
                # SAMPLE SIZE
                # --------------------------------------------------
            
                with st.expander(
                    "👥 Sample Size Detection"
                ):
            
                    st.caption(
                        "Extracted participant counts, assigned roles, "
                        "and cross-section comparisons."
                    )
            
                    st.markdown("**Detected Counts**")
            
                    st.json(
                        result["sample_size_findings"]
                    )
            
                    st.markdown("**Same-Role Comparisons**")
            
                    st.json(
                        result[
                            "sample_size_screening"
                        ]["same_role_comparisons"]
                    )
                    st.markdown("**Randomization-to-Allocation Consistency**")

                    st.divider()

                    st.markdown("**Screening-to-Randomization Flow**")

                    screening = result["sample_size_screening"].get(
                        "screening_to_randomization"
                    )

                    if screening is not None:

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Screened",
                            screening["screened"]
                        )

                        col2.metric(
                            "Randomized",
                            screening["randomized"]
                        )

                        col3.metric(
                            "Difference",
                            screening["difference"]
                        )

                        st.write(
                            f"**Calculation:** "
                            f"{screening['screened']} − "
                            f"{screening['randomized']} = "
                            f"{screening['difference']}"
                        )

                        st.info(
                            "This is an informational participant-flow "
                            "calculation. The difference represents "
                            "participants screened but not randomized. "
                            "It does not automatically indicate a discrepancy."
                        )

                        evidence = screening.get("evidence")

                        if evidence:
                            st.markdown("**Manuscript Evidence**")

                            st.write(
                                f"**Section:** {evidence['section'].title()}"
                            )

                            st.info(evidence["text"])

                        with st.expander("View screening flow evidence (JSON)"):
                            st.json(screening)

                    else:
                        st.info(
                            "No directly comparable screening-to-randomization "
                            "relationship was detected."
                        )

                    allocation = result["sample_size_screening"].get(
                        "allocation_consistency"
                    )
                    
                    
                    if allocation is not None:
                    
                        col1, col2, col3 = st.columns(3)
                    
                        col1.metric(
                            "Randomized",
                            allocation["randomized"]
                        )
                    
                        col2.metric(
                            "Participants per Arm",
                            allocation["allocated_per_arm"]
                        )
                    
                        col3.metric(
                            "Allocated Total",
                            allocation["allocated_total"]
                        )
                    
                        st.write(
                            f"**Allocation calculation:** "
                            f"{allocation['allocated_per_arm']} × "
                            f"{allocation['number_of_arms']} = "
                            f"{allocation['allocated_total']}"
                        )
                    
                        if allocation["result"] == "CONSISTENT":
                            st.success(
                                "The reported allocation matches "
                                "the randomized participant total."
                            )
                    
                        elif allocation["result"] == "POTENTIAL_DISCREPANCY":
                            st.warning(
                                "Potential discrepancy: the allocated total "
                                "does not match the randomized participant count. "
                                "Editorial verification is recommended."
                            )
                            
                        # Display supporting manuscript evidence
                        evidence = allocation.get("evidence")
                        
                        if evidence:
                            st.markdown("**Manuscript Evidence**")
                        
                            st.write(
                                f"**Section:** {evidence['section'].title()}"
                            )
                        
                            st.info(evidence["text"])
                    
                        with st.expander("View allocation evidence (JSON)"):
                            st.json(allocation)

                    
                    else:
                        st.info(
                            "No directly comparable two-arm allocation "
                            "relationship was detected."
                        )
            
            
                # --------------------------------------------------
                # STATISTICAL CONSISTENCY
                # --------------------------------------------------
            
                with st.expander("📊 Statistical Consistency"):

                    st.caption(
                        "Detected p-values, significance thresholds, "
                        "and statistical consistency results."
                    )
                
                    st.markdown("**Statistical Report**")
                
                    st.json(
                        result["statistical_report"]
                    )
                
                    # NEW: Show individual claim vs p-value comparisons
                    st.markdown("### Statistical Comparison Details")
                
                    st.json(
                        result["statistical_report"].get(
                            "claim_pvalue_checks",
                            []
                        )
                    )
                
                    st.markdown("**Raw P-Value Findings**")
                
                    st.json(
                        result["pvalue_findings"]
                    )
            
            
                # --------------------------------------------------
                # REPRODUCIBILITY
                # --------------------------------------------------
            
                with st.expander(
                    "🔬 Reproducibility Detection"
                ):
            
                    st.caption(
                        "Raw reproducibility indicators and the resulting "
                        "computational reproducibility assessment."
                    )
            
                    st.markdown("**Detected Indicators**")
            
                    st.json(
                        result["reproducibility_results"]
                    )
            
                    st.markdown("**Assessment**")
            
                    st.json(
                        result["reproducibility_report"]
                    )
            
            
                st.caption(
                    "Developer diagnostics • Internal validation view"
                )
            
                st.divider()

            
                
            manuscript_report = result[
                "manuscript_report"
            ]

            overall = result[
                "overall_decision"
            ]
            
            editorial = manuscript_report[
                "editorial_screening"
            ]

            discrepancies = manuscript_report[
                "discrepancy_checks"
            ]

            reproducibility = manuscript_report[
                "reproducibility"
            ]


            # ==================================================
            # OVERALL SUMMARY
            # ==================================================

            st.divider()

            st.header(
                "Manuscript Screening Summary"
            )

            module_statuses = (
                get_screening_module_statuses(
                    manuscript_report
                )
            )

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                st.metric(
                    "Overall Screening Status",
                    overall["overall_status"]
                )

            with col2:

                st.metric(
                    "Review Flags",
                    overall["review_count"]
                )

            with col3:

                st.metric(
                    "Screening Modules",
                    len(module_statuses)
                )

            with col4:

                st.metric(
                    "Human Verification",
                    "Required"
                )


            if overall["overall_status"] == "REVIEW":

                st.warning(
                    "One or more findings require "
                    "editorial review."
                )

            elif overall.get("review_count") == 0:

                st.info(
                    "No review-level findings were "
                    "identified by the implemented "
                    "screening checks."
                )

            else:

                st.info(
                    "Review the individual screening "
                    "results before making an "
                    "editorial assessment."
                )

            st.caption(
                "The screening outcome does not "
                "establish scientific validity, "
                "research integrity, or suitability "
                "for publication."
            )

            with st.expander(
                "View Screening Module Summary",
                expanded=False
            ):

                for module, status in (
                    module_statuses.items()
                ):

                    st.write(
                        f"{status_icon(status)} "
                        f"**{module}:** `{status}`"
                    )


            # ==================================================
            # REVIEW PRIORITIES
            # ==================================================

            if overall["review_items"]:

                st.subheader(
                    "⚠️ Editorial Review Priorities"
                )

                for item in overall[
                    "review_items"
                ]:

                    with st.expander(
                        f"{item['module']} — {item['status']}",
                        expanded=True
                    ):

                        st.write(
                            item["reason"]
                        )


            # ==================================================
            # EDITORIAL & POLICY SCREENING
            # ==================================================

            st.divider()

            st.header(
                "Editorial & Policy Screening"
            )


            # --------------------------------------------------
            # ETHICS & CONSENT
            # --------------------------------------------------

            ethics = editorial[
                "ethics_consent"
            ]

            col1, col2 = st.columns(2)

            with col1:

                display_status_card(
                    "Ethics",
                    ethics.get(
                        "ethics_status",
                        "UNKNOWN"
                    )
                )

                st.write(
                    "Ethics statement detected:",
                    "Yes"
                    if ethics.get(
                        "ethics_statement_detected"
                    )
                    else "No"
                )

                st.write(
                    "Accordance statement detected:",
                    "Yes"
                    if ethics.get(
                        "accordance_statement_detected"
                    )
                    else "No"
                )

            with col2:

                display_status_card(
                    "Consent",
                    ethics.get(
                        "consent_status",
                        "UNKNOWN"
                    )
                )

                st.write(
                    "Consent statement detected:",
                    "Yes"
                    if ethics.get(
                        "consent_statement_detected"
                    )
                    else "No"
                )

                st.write(
                    "Consent waiver detected:",
                    "Yes"
                    if ethics.get(
                        "consent_waiver_detected"
                    )
                    else "No"
                )


            # --------------------------------------------------
            # DATA AVAILABILITY
            # --------------------------------------------------

            st.divider()

            data = editorial[
                "data_availability"
            ]

            display_status_card(
                "Data Availability",
                data.get(
                    "status",
                    "UNKNOWN"
                ),
                data.get("reason")
            )

            data_col1, data_col2 = st.columns(2)

            with data_col1:

                st.write(
                    "**Applicability:**",
                    data.get(
                        "applicability",
                        "Unknown"
                    )
                )

                st.write(
                    "**Statement detected:**",
                    "Yes"
                    if data.get(
                        "statement_detected"
                    )
                    else "No"
                )

            with data_col2:

                access_types = data.get(
                    "access_type",
                    []
                )

                st.write(
                    "**Access type:**",
                    ", ".join(access_types)
                    if access_types
                    else "Not identified"
                )

                repositories = data.get(
                    "repositories",
                    []
                )

                st.write(
                    "**Repositories:**",
                    ", ".join(repositories)
                    if repositories
                    else "None detected"
                )
                if result.get("das_text"):

                    st.markdown("#### 📄 Detected Data Availability Statement")
                
                    st.info(result["das_text"])
                
                
            # --------------------------------------------------
            # CLINICAL TRIAL REGISTRATION
            # --------------------------------------------------

            st.divider()

            trial_registration = editorial.get(
                "trial_registration",
                {}
            )

            display_status_card(
                "Clinical Trial Registration",
                trial_registration.get(
                    "status",
                    "NOT_EVALUATED"
                ),
                trial_registration.get("reason")
            )

            registration_ids = (
                trial_registration.get(
                    "registration_ids",
                    []
                ) or []
            )

            current_study_ids = (
                trial_registration.get(
                    "current_study_ids",
                    []
                ) or []
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Detected Registration IDs",
                    len(registration_ids)
                )

            with col2:

                st.metric(
                    "Current Study Candidates",
                    len(current_study_ids)
                )

            if registration_ids:

                st.markdown(
                    "**Detected Registration IDs**"
                )

                for registration_id in registration_ids:

                    st.write(registration_id)

            if current_study_ids:

                st.markdown(
                    "**Potential Current Study Registrations**"
                )

                for registration_id in current_study_ids:

                    st.write(registration_id)

            registration_evidence = (
                trial_registration.get(
                    "evidence",
                    []
                ) or []
            )

            if registration_evidence:

                with st.expander(
                    "View Trial Registration Evidence"
                ):

                    for evidence in registration_evidence:

                        st.write(
                            "**Registry:**",
                            evidence.get(
                                "registry",
                                "Unknown"
                            )
                        )

                        st.write(
                            "**Registration ID:**",
                            evidence.get(
                                "registration_id",
                                "Unknown"
                            )
                        )

                        st.write(
                            "**Section:**",
                            evidence.get(
                                "section",
                                "Unknown"
                            )
                        )

                        st.write(
                            "**Context Classification:**",
                            evidence.get(
                                "context_classification",
                                "UNCERTAIN"
                            )
                        )

                        if evidence.get("context"):

                            st.info(
                                evidence["context"]
                            )

                        st.divider()

            st.caption(
                "Detected registration identifiers "
                "and current-study associations are "
                "candidate findings. Registry validity, "
                "registration timing and protocol "
                "consistency require independent "
                "editorial verification."
            )

            # --------------------------------------------------
            # CENTER / CAM / DURC
            # --------------------------------------------------

            st.divider()

            col1, col2, col3 = st.columns(3)


            with col1:

                center = editorial[
                    "center_screening"
                ]

                display_status_card(
                    "Center Screening",
                    center.get(
                        "status",
                        "UNKNOWN"
                    ),
                    center.get("reason")
                )

                st.write(
                    "**Classification:**",
                    center.get(
                        "classification",
                        "Unknown"
                    )
                )


            with col2:

                cam = editorial[
                    "cam"
                ]

                display_status_card(
                    "CAM",
                    cam.get(
                        "status",
                        "UNKNOWN"
                    ),
                    cam.get("reason")
                )

                categories = cam.get(
                    "categories",
                    []
                )

                st.write(
                    "**Categories:**",
                    ", ".join(categories)
                    if categories
                    else "None detected"
                )


            with col3:

                durc = editorial[
                    "durc"
                ]

                display_status_card(
                    "DURC",
                    durc.get(
                        "status",
                        "UNKNOWN"
                    ),
                    durc.get("reason")
                )

                st.write(
                    "**Classification:**",
                    durc.get(
                        "classification",
                        "Unknown"
                    )
                )


            # ==================================================
            # DISCREPANCY CHECKS
            # ==================================================

            st.divider()

            st.header(
                "Consistency & Discrepancy Checks"
            )


            # --------------------------------------------------
            # STATISTICAL CONSISTENCY
            # --------------------------------------------------

            statistical = discrepancies[
                "statistical_consistency"
            ]

            display_status_card(
                "Statistical Consistency",
                statistical.get(
                    "status",
                    "UNKNOWN"
                ),
                statistical.get("reason")
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Claim Consistency",
                    statistical.get(
                        "claim_consistency",
                        "Unknown"
                    )
                )

            with col2:

                abstract_pvalues = statistical.get(
                    "abstract_pvalues",
                    []
                )

                st.metric(
                    "Abstract P-values",
                    len(abstract_pvalues)
                )

            with col3:

                st.metric(
                    "Numeric Traceability",
                    statistical.get(
                        "numeric_traceability",
                        "Unknown"
                    )
                )


            if abstract_pvalues:

                st.write(
                    "**Abstract p-values:**",
                    ", ".join(
                        str(value)
                        for value in abstract_pvalues
                    )
                )


            results_pvalues = statistical.get(
                "results_pvalues",
                []
            )

            st.write(
                "**Results p-values:**",
                ", ".join(
                    str(value)
                    for value in results_pvalues
                )
                if results_pvalues
                else "None detected"
            )


            # --------------------------------------------------
            # SAMPLE SIZE
            # --------------------------------------------------

            st.divider()

            sample = discrepancies[
                "sample_size_consistency"
            ]

            display_status_card(
                "Sample Size Consistency",
                sample.get(
                    "status",
                    "UNKNOWN"
                ),
                sample.get("reason")
            )

            st.write(
                "**Applicability:**",
                sample.get(
                    "applicability",
                    "Unknown"
                )
            )

            
            # ==================================================
            # REPRODUCIBILITY
            # ==================================================

            st.divider()

            st.header(
                "Reproducibility Assessment"
            )

            display_status_card(
                "Reproducibility",
                reproducibility.get(
                    "status",
                    "UNKNOWN"
                ),
                reproducibility.get(
                    "reason"
                )
            )


            reported = reproducibility.get(
                "reported",
                []
            )

            unavailable = reproducibility.get(
                "explicitly_unavailable",
                []
            )

            not_detected = reproducibility.get(
                "not_detected",
                []
            )


            col1, col2, col3 = st.columns(3)


            with col1:

                st.subheader(
                    "✅ Reported"
                )

                if reported:

                    for item in reported:

                        st.write(
                            f"• {format_name(item)}"
                        )

                else:

                    st.write(
                        "None identified"
                    )


            with col2:

                st.subheader(
                    "⚠️ Explicitly Unavailable"
                )

                if unavailable:

                    for item in unavailable:

                        st.write(
                            f"• {format_name(item)}"
                        )

                else:

                    st.write(
                        "None"
                    )


            with col3:

                st.subheader(
                    "○ Not Detected"
                )

                if not_detected:

                    for item in not_detected:

                        st.write(
                            f"• {format_name(item)}"
                        )

                else:

                    st.write(
                        "None"
                    )


            # ==================================================
            # SCIENTIFIC EVIDENCE EXPLORER
            # ==================================================

            render_scientific_evidence_explorer(
                result
            )
            
            # ==================================================
            # HYBRID AI RESULTS DASHBOARD
            # ==================================================

            render_hybrid_ai_dashboard(
                result
            )

            # ==========================================================
            # DOWNLOAD EDITORIAL REPORT
            # ==========================================================
            
            st.divider()
            
            st.header(
                "Download Editorial Reports"
            )

            st.caption(
                "Export the completed manuscript "
                "screening results for editorial "
                "review or structured analysis."
            )

            st.warning(
                "Downloaded reports may contain "
                "confidential manuscript evidence. "
                "Store and share them only through "
                "authorized channels."
            )

            base_filename = os.path.splitext(
                uploaded_file.name
            )[0]

            export_col1, export_col2 = (
                st.columns(2)
            )

            with export_col1:

                st.subheader(
                    "Editorial Text Report"
                )

                st.caption(
                    "Human-readable scientific "
                    "screening findings."
                )

                editorial_report_text = (
                    build_enhanced_editorial_report(
                        uploaded_file.name,
                        result
                    )
                )

                st.download_button(
                    label="📄 Download TXT Report",
                    data=editorial_report_text,
                    file_name=(
                        base_filename
                        + "_editorial_report.txt"
                    ),
                    mime="text/plain",
                    use_container_width=True,
                    key="download_editorial_txt"
                )

            with export_col2:

                st.subheader(
                    "Structured JSON Report"
                )

                st.caption(
                    "Machine-readable screening "
                    "results and evidence."
                )

                try:

                    structured_report = (
                        build_structured_json_report(
                            uploaded_filename=(
                                uploaded_file.name
                            ),
                            result=result,
                            analysis_settings=(
                                st.session_state[
                                    "analysis_settings"
                                ]
                            ),
                            manuscript_fingerprint=(
                                st.session_state[
                                    "manuscript_fingerprint"
                                ]
                            )
                        )
                    )

                    st.download_button(
                        label="📦 Download JSON Report",
                        data=structured_report,
                        file_name=(
                            base_filename
                            + "_editorial_report.json"
                        ),
                        mime="application/json",
                        use_container_width=True,
                        key="download_editorial_json"
                    )

                except (TypeError, ValueError):

                    st.warning(
                        "The structured report could "
                        "not be serialized."
                    )

            st.caption(
                "Reports reflect the settings used "
                "during the completed analysis, "
                "not subsequently modified settings."
            )
            # ==================================================
            # TECHNICAL DETAILS
            # ==================================================

            st.divider()

            with st.expander(
                "View Technical Analysis Details"
            ):

                st.write(
                    "### Editorial Screening"
                )

                st.json(
                    manuscript_report[
                        "editorial_screening"
                    ]
                )

                st.write(
                    "### Discrepancy Checks"
                )

                st.json(
                    manuscript_report[
                        "discrepancy_checks"
                    ]
                )

                st.write(
                    "### Reproducibility"
                )

                st.json(
                    manuscript_report[
                        "reproducibility"
                    ]
                )


        except Exception as error:

            st.error(
                "The manuscript analysis completed, "
                "but the results could not be displayed."
            )

            if show_debug:

                st.caption(
                    "Display error type: "
                    + type(error).__name__
                )
