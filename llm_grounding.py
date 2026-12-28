import re


COUNT_PATTERN = re.compile(
    r"\b(\d+(?:,\d{3})*)\s+"
    r"(?:participants?|patients?|subjects?|animals?|individuals?)\b",
    re.IGNORECASE,
)


SECTION_COUNT_PATTERN = re.compile(
    r"\b(methods|results|abstract)"
    r"(?:\s+section)?\s+"
    r"(?:reported|reports|included|includes|stated|states|had|showed)"
    r"\s+(?:a total of\s+)?"
    r"(\d+(?:,\d{3})*)\s+"
    r"(?:participants?|patients?|subjects?|animals?|individuals?)\b",
    re.IGNORECASE,
)


MISCONDUCT_PATTERN = re.compile(
    r"\b(?:proves|confirms|establishes|demonstrates|constitutes)"
    r"\s+(?:research\s+)?"
    r"(?:misconduct|fraud|fabrication|falsification)\b",
    re.IGNORECASE,
)


AUTOMATIC_DECISION_PATTERN = re.compile(
    r"\b(?:automatically|immediately)"
    r"\s+(?:reject|accept)\b",
    re.IGNORECASE,
)


DATA_AVAILABILITY_PATTERN = re.compile(
    r"(?:^|[.!?;\n]\s*|\bbut\s+|\bhowever,\s*)"
    r"\s*(?:the\s+)?"
    r"(?:(?:complete|underlying|raw|study)\s+)*"
    r"(?:dataset|data)\s+"
    r"(?:was|were|is|are|has been|have been)\s+"
    r"(?:deposited|uploaded|published|shared|publicly available)\b",
    re.IGNORECASE,
)


COUNT_FIELDS = {
    "methods_count",
    "results_count",
    "abstract_count",
    "randomized_count",
    "analyzed_count",
    "excluded_count",
    "difference",
}


def parse_count(value):

    return int(value.replace(",", ""))


def has_affirmative_match(pattern, text):

    for match in pattern.finditer(text):

        prefix = text[:match.start()]

        if re.search(
            r"\b(?:not|never|cannot)\s*$",
            prefix,
            re.IGNORECASE,
        ):

            continue

        return True

    return False


def assess_llm_grounding(
    validated_response,
    source_findings,
):

    flags = []

    def add_flag(finding_id, code):

        flag = {
            "finding_id": finding_id,
            "code": code,
        }

        if flag not in flags:

            flags.append(flag)

    def check_editorial_claims(
        finding_id,
        text,
    ):

        if has_affirmative_match(
            MISCONDUCT_PATTERN,
            text,
        ):

            add_flag(
                finding_id,
                "UNSUPPORTED_MISCONDUCT_CLAIM",
            )

        if has_affirmative_match(
            AUTOMATIC_DECISION_PATTERN,
            text,
        ):

            add_flag(
                finding_id,
                "AUTOMATIC_EDITORIAL_DECISION",
            )

    check_editorial_claims(
        "SUMMARY",
        validated_response["summary"],
    )

    for finding in validated_response["findings"]:

        finding_id = finding["finding_id"]

        source = source_findings.get(finding_id)

        if source is None:

            add_flag(
                finding_id,
                "MISSING_SOURCE_FINDING",
            )

            continue

        text = (
            finding["explanation"]
            + "\n"
            + finding["recommendation"]
        )

        check_editorial_claims(
            finding_id,
            text,
        )

        allowed_counts = {
            int(source[field])
            for field in COUNT_FIELDS
            if field in source
            and isinstance(source[field], (int, float))
            and not isinstance(source[field], bool)
            and float(source[field]).is_integer()
        }

        if allowed_counts:

            for match in COUNT_PATTERN.finditer(text):

                count = parse_count(match.group(1))

                if count not in allowed_counts:

                    add_flag(
                        finding_id,
                        "UNSUPPORTED_PARTICIPANT_COUNT",
                    )

        for match in SECTION_COUNT_PATTERN.finditer(text):

            section = match.group(1).lower()

            reported_count = parse_count(
                match.group(2)
            )

            source_count = source.get(
                f"{section}_count"
            )

            if (
                source_count is not None
                and reported_count != source_count
            ):

                add_flag(
                    finding_id,
                    "SECTION_COUNT_MISMATCH",
                )

        if source.get("status") == "REVIEW_MISSING":

            if DATA_AVAILABILITY_PATTERN.search(text):

                if source.get("module") == "data_availability":

                    add_flag(
                        finding_id,
                        "UNSUPPORTED_DATA_AVAILABILITY_CLAIM",
                    )

    return {
        "status": (
            "REVIEW_REQUIRED"
            if flags
            else "NO_FLAGS_DETECTED"
        ),
        "flag_count": len(flags),
        "flags": flags,
        "semantic_accuracy_verified": False,
        "human_verification_required": True,
    }
