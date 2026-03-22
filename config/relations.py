"""Legal relation vocabulary for knowledge graph edges."""

# ── The 9 constrained relation types ─────────────────────────────────────────
REQUIRES = "REQUIRES"
PROHIBITS = "PROHIBITS"
CAPS_AT = "CAPS_AT"
PERMITS = "PERMITS"
OVERRIDES = "OVERRIDES"
AMENDS = "AMENDS"
APPLIES_TO = "APPLIES_TO"
DEFINES = "DEFINES"
EXEMPTS = "EXEMPTS"

LEGAL_RELATIONS = frozenset([
    REQUIRES,
    PROHIBITS,
    CAPS_AT,
    PERMITS,
    OVERRIDES,
    AMENDS,
    APPLIES_TO,
    DEFINES,
    EXEMPTS,
])

# ── Opposing relation pairs (for conflict pre-detection) ─────────────────────
# Maps a relation to the set of relations that oppose it.
# EXEMPTS↔REQUIRES is handled explicitly in conflict_detector.py (Check 3),
# so we keep REQUIRES→PROHIBITS here (can't have two dict values for one key).
OPPOSING_RELATIONS = {
    REQUIRES: PROHIBITS,
    PROHIBITS: REQUIRES,
    EXEMPTS: REQUIRES,
}

# ── Relations that carry numerical values (for CAPS_AT comparison) ────────────
NUMERICAL_RELATIONS = frozenset([CAPS_AT])

# ── Domain synonym list (for concept normalization) ──────────────────────────
CONCEPT_SYNONYMS = {
    "development_fee": "impact_fee",
    "development_impact_fee": "impact_fee",
    "dev_fee": "impact_fee",
    "permit_fee": "permit_fees",
    "permit_fees_per_master_schedule": "permit_fees",
    "accessory_dwelling_unit": "adu",
    "junior_accessory_dwelling_unit": "jadu",
    "fire_sprinkler": "sprinkler",
    "fire_sprinklers": "sprinkler",
    "sprinklers": "sprinkler",
    "ministerial_approval": "ministerial_review",
    "ministerial_review_process": "ministerial_review",
    "discretionary_review": "discretionary_review",
    "discretionary_review_process": "discretionary_review",
}
