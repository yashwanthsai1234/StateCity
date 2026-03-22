# Compliance Analysis Report
## SB 543 vs. Mountain View, CA Municipal Code

**Analysis Date:** 2026-03-20
**Pipeline Version:** 1.0.0
**Total Findings:** 120

---

## Executive Summary

This report identifies **39 conflicts** (31 hard, 8 soft) between California Senate Bill 543 (SB 543) and the City of Mountain View's municipal code. SB 543 establishes statewide standards for Accessory Dwelling Units (ADUs) and Junior Accessory Dwelling Units (JADUs), mandating ministerial approval processes, prohibiting discretionary review, setting development standard minimums, restricting fees, and providing protections for unpermitted units.

The analysis also identified 17 ambiguous findings (including 5 classification failures), 8 partial compliance findings, and 56 sections in full compliance.

### Classification Breakdown

| Classification | Count | Description |
|---|---|---|
| HARD_CONFLICT | 31 | Direct contradiction — code explicitly violates bill mandate |
| SOFT_CONFLICT | 8 | Indirect or conditional conflict — code may violate depending on application |
| AMBIGUOUS | 17 | Insufficient information or unclear applicability |
| PARTIAL_COMPLIANCE | 8 | Code addresses some but not all bill requirements |
| FULL_COMPLIANCE | 56 | No conflict — code section is compatible with bill provision |
| **TOTAL** | **120** | |

---

## Key Conflict Themes

- **ADU Ministerial Permit Process (Section 3 / GC 66317)** (8 conflicts)
  - Findings: F-001, F-002, F-003, F-004, F-005, F-006, F-007, F-008
  - Affected code sections: SEC_36.46.90, SEC_36.13.50, SEC_28.13.10, SEC_37.10, SEC_36.44.10, SEC_8.16.35, SEC_36.44.65, SEC_36.56.45
- **ADU Processing Without Ordinance (Section 4 / GC 66320)** (3 conflicts)
  - Findings: F-009, F-010, F-011
  - Affected code sections: SEC_36.24.75, SEC_36.46.90, SEC_36.50.20
- **ADU Development Standards (Section 5 / GC 66321)** (5 conflicts)
  - Findings: F-012, F-013, F-014, F-015, F-016
  - Affected code sections: SEC_36.12.50, SEC_36.20.40 (Floor Area Ratio provisions), SEC_36.18.45, SEC_36.10.25 (Height limits section), SEC_36.12.85
- **ADU/JADU Ministerial Approval Criteria (Section 6 / GC 66323)** (2 conflicts)
  - Findings: F-017, F-018
  - Affected code sections: SEC_36.12.75(d), SEC_36.10.35
- **Impact Fee Restrictions (Section 7 / GC 66311.5)** (2 conflicts)
  - Findings: F-019, F-020
  - Affected code sections: SEC_43.10, SEC_43.5.b.1
- **Unpermitted ADU/JADU Protections (Section 9 / GC 66311.7)** (2 conflicts)
  - Findings: F-021, F-022
  - Affected code sections: SEC_25.204, SEC_36.12.110
- **JADU Ministerial Permit Process (Section 11 / GC 66335)** (6 conflicts)
  - Findings: F-023, F-024, F-025, F-026, F-027, F-028
  - Affected code sections: SEC_36.46.90, SEC_36.13.50, SEC_36.06.50(a), SEC_36.44.65, SEC_3.18.14, SEC_36.50.50
- **JADU Processing Without Ordinance (Section 12 / GC 66335.5)** (3 conflicts)
  - Findings: F-029, F-030, F-031
  - Affected code sections: SEC_37.10, SEC_36.24.75, SEC_36.50.90

---

## Hard Conflicts (31 findings)

These represent direct, measurable contradictions between SB 543 mandates and Mountain View municipal code provisions. Each requires code amendment to achieve compliance.

### F-001: Section 3 (Government Code Section 66317) vs SEC_36.46.90

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.46.90.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV5PLUNDEPE_S36.46.90HEAC)

**Analysis:**

1. The bill provision (Section 3, subsection a(1)) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing, notwithstanding...local ordinance regulating variance or special use permit issuance.' It explicitly prohibits discretionary review processes.

2. The code section SEC_36.46.90 requires that PUD permit applications undergo a 'duly noticed public hearing' and be 'reviewed in accordance with the zoning administrator authority and development review process.' This is a discretionary review process with mandatory public hearing components.

3. The pre-extracted triples confirm: (SB543_SEC3, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC3, REQUIRES, adu_permit_application_considered_ministerially). The code triples show (SEC_36.46.90, REQUIRES, zoning_administrator_hold_public_hearing) and (SEC_36.46.90, REQUIRES, review_in_accordance_with_division_2_article_xvi).

4. This is a direct, measurable contradiction. The bill explicitly prohibits discretionary review and public hearings for ADU permits; the code explicitly requires them for PUD permits. The conflict is not interpretive—it is structural and procedural.

5. The critical issue: If an ADU application is submitted for a property subject to PUD requirements, the code's mandatory public hearing and discretionary review process directly violates the bill's ministerial approval mandate. The bill's subsection (c) states 'No local ordinance, policy, or regulation...shall be the basis for the delay or denial of a building permit or a use permit under this section,' which would preempt the code's PUD hearing requirements when applied to ADUs.

**Recommended Remediation:** Amend SEC_36.46.90 to explicitly exempt ADU permit applications from the public hearing and discretionary review requirements. Add language: 'The requirements of this section shall not apply to accessory dwelling unit (ADU) permit applications, which shall be processed ministerially in accordance with Government Code Section 66317.'

### F-002: Section 3 vs SEC_36.13.50

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.13.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV11DUUROPHO_S36.13.50FIDE)

**Analysis:**

1. The bill provision (Section 3) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review' and explicitly prohibits local ordinances from being 'the basis for the delay or denial of a building permit or a use permit under this section' except for ADU ordinances consistent with the article.

2. The code section (SEC_36.13.50) allows the city to deny applications based on a 'specific, adverse impact' determination by the chief building official, using a discretionary 'preponderance of the evidence' standard. This is a discretionary denial authority.

3. The pre-extracted triples confirm: (SB543_SEC3, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC3, PROHIBITS, local_ordinance_policy_regulation_basis_for_delay_or_denial_except_adu_ordinance). The code section's 'specific adverse impact' standard is not an ADU ordinance—it is a general dual urban opportunity development provision that applies discretionary judgment.

4. This is a direct conflict. The bill explicitly prohibits discretionary review and denial based on local ordinances (except ADU ordinances). The code explicitly permits discretionary denial based on the chief building official's written finding of specific adverse impact—a quintessential discretionary determination.

5. The code section allows denial authority that the bill prohibits. The 'specific adverse impact' standard, while referencing Government Code Section 65589.5(d)(2), is applied here as a general denial basis outside the ministerial ADU approval process mandated by the bill.

**Recommended Remediation:** SEC_36.13.50 must be amended to exclude ADU applications from the discretionary 'specific adverse impact' denial authority, or clarify that ADU applications are subject only to ministerial approval under Government Code Section 66317 and cannot be denied under this section's discretionary standards.

### F-003: Section 3 (Government Code Section 66317) vs SEC_28.13.10

- **Confidence:** 0.95
- **Code Section Title:** SEC. 28.13.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH28SU_ARTVIIICOINCOCO_S28.13.10PE)

**Analysis:**

1. The bill provision (Section 3, subsection (a)(1)) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing, notwithstanding...local ordinance regulating variance or special use permit issuance.' It explicitly prohibits discretionary review processes.

2. The code section SEC_28.13.10 requires a 'development review permit in accordance with Section 36.52 or a planned community permit in accordance with Section 36.68' for certain conversions. While this section addresses condominium conversions rather than ADUs specifically, the bill's language in subsection (c) states: 'No local ordinance, policy, or regulation, other than an accessory dwelling unit ordinance consistent with this article shall be the basis for the delay or denial of a building permit or a use permit under this section.'

3. The pre-extracted triples confirm: (SB543_SEC3, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC3, OVERRIDES, local_ordinance_regulating_variance_or_special_use_permit). The code section requires discretionary permits (development review permit, planned community permit) which are inherently discretionary.

4. The conflict is direct and measurable: The bill prohibits local ordinances from requiring discretionary review/permits for ADU applications, while SEC_28.13.10 requires discretionary permits. If an ADU application involves conversion of nonresidential space to condominiums, the code would require a development review permit or planned community permit—both discretionary processes that the state bill explicitly prohibits.

5. The specific conflict arises when an ADU application falls within the scope of SEC_28.13.10 (conversion of commercial/industrial/nonresidential space). The code's requirement for discretionary permits directly contradicts the bill's ministerial approval mandate.

**Recommended Remediation:** Amend SEC_28.13.10 to exempt ADU applications from the development review permit and planned community permit requirements, or add language clarifying that ADU applications are processed ministerially in accordance with state law, notwithstanding the discretionary permit requirements of this section.

### F-004: Section 3 vs SEC_37.10

- **Confidence:** 0.95
- **Code Section Title:** SEC. 37.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH37VISECO_S37.10PE)

**Analysis:**

1. The bill provision (Section 3) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing' and explicitly prohibits local ordinances from being 'the basis for the delay or denial of a building permit' except for ADU ordinances consistent with the article. It establishes a 60-day approval/denial timeline with deemed approval if not decided within that period.

2. SEC_37.10 applies to state franchise holders and requires compliance with 'all applicable laws and regulations, including...all city administrative rules and regulations, and all applicable requirements of Division 13 of the California Public Resources Code, Section 21000, et seq. (CEQA).' It requires the director to approve or deny within 60 days but does not establish ministerial review or prohibit discretionary requirements.

3. The pre-extracted triples confirm the bill PROHIBITS discretionary review and PROHIBITS local ordinances (other than ADU ordinances) from delaying/denying permits. SEC_37.10 requires compliance with city administrative rules and CEQA, which are discretionary review mechanisms.

4. This is a direct conflict: The bill explicitly prohibits discretionary review and local ordinance-based delays for ADU permits. SEC_37.10 requires compliance with city administrative rules and CEQA environmental review—both discretionary processes that can delay or deny permits.

5. SEC_37.10 would need to be amended to exempt ADU applications from CEQA review requirements and city administrative rules compliance, or to clarify that ADU permits are processed ministerially without discretionary review, consistent with Government Code Section 66317.

**Recommended Remediation:** Amend SEC_37.10 to explicitly exempt accessory dwelling unit permit applications from discretionary review requirements, CEQA compliance mandates, and city administrative rules that would delay or deny ADU permits. Alternatively, add language clarifying that ADU applications are processed ministerially in accordance with Government Code Section 66317, notwithstanding other provisions of this section.

### F-005: Section 3 (Government Code Section 66317) vs SEC_36.44.10

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.44.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV1AULAUSZODE_S36.44.10REAU)

**Analysis:**

1. The bill provision (Government Code Section 66317) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing' and explicitly prohibits discretionary review. It further prohibits using local ordinances regulating variance or special use permits as a basis for delay or denial of ADU permits.

2. The municipal code Section 36.44.10 establishes a review authority table that designates various decision-making bodies for different permit types. Notably, the table includes 'Ministerial housing approvals' with a footnote (2) stating 'State-mandated housing approvals,' assigned to the Community Development Director with 'F' (Final decision-making authority).

3. However, the code section does not explicitly carve out ADU permits from other discretionary review processes. The table shows that 'Conditional use permits,' 'Variances,' and other discretionary permits are reviewed by the Zoning Administrator (F) and appealed to the City Council (A). The code does not establish a separate, streamlined ministerial process specifically for ADU applications that would comply with the bill's requirements for: (a) no discretionary review, (b) 15-business-day completeness determination, (c) 60-day approval/denial timeline with deemed approval, and (d) limited appeal rights.

4. The conflict is direct and measurable. The bill explicitly requires ministerial processing with specific timelines and prohibits discretionary review. The code's general framework does not demonstrate compliance with these specific procedural requirements for ADUs. The code references 'state-mandated housing approvals' but does not detail the ministerial process required by the bill.

5. The code fails to establish the mandatory ministerial approval process, the specific 15-business-day and 60-day timelines, the deemed approval provisions, and the restricted appeal process that the bill requires.

**Recommended Remediation:** The municipal code must be amended to: (1) explicitly establish a ministerial ADU permit approval process separate from discretionary review procedures; (2) incorporate the 15-business-day completeness determination deadline; (3) implement the 60-day approval/denial timeline with deemed approval if not acted upon; (4) prohibit requiring items not listed in the original incomplete notice; (5) establish the limited appeal process capped at 60 business days; and (6) ensure no local ordinance other than an ADU ordinance consistent with state law can delay or deny ADU permits. Consider adding a new section specifically addressing ADU ministerial approvals or amending SEC_36.44.10 to include detailed ADU procedures that comply with Government Code Section 66317.

### F-006: Section 3 (Government Code Section 66317) vs SEC_8.16.35

- **Confidence:** 0.95
- **Code Section Title:** SEC. 8.16.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH8BU_ARTIIGERE_DIV4PEPRSMREROSOENSY_S8.16.35PEREINRE)

**Analysis:**

1. The bill provision (Government Code Section 66317) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing' and prohibits local ordinances from being 'the basis for the delay or denial of a building permit or a use permit under this section.' It also requires approval/denial within 60 days for existing dwellings, with deemed approval if the deadline is missed.

2. The code section (SEC_8.16.35) governs small residential rooftop solar energy systems, not ADUs. However, the critical conflict lies in subsection (f): it grants the chief building official discretionary authority to 'deny an application for a permit if they make written findings based upon substantive evidence in the record that the proposed installation would have a specific, adverse impact upon public health or safety.' This is discretionary review and denial authority.

3. The pre-extracted triples confirm the bill PROHIBITS discretionary review and REQUIRES ministerial consideration. The code explicitly permits discretionary denial based on subjective findings of 'adverse impact.'

4. The conflict is direct and measurable: the bill prohibits discretionary review/denial for ADU permits; the code authorizes discretionary denial. The bill requires deemed approval if timelines are missed; the code contains no such automatic approval mechanism. The bill prohibits local ordinances from delaying/denying permits; the code allows conditions and denials based on local determinations of health/safety impact.

5. Note: SEC_8.16.35 appears to address solar systems, not ADUs. If this code section is intended to apply to ADU permits, it directly violates the state mandate. If it applies only to solar systems, there is no conflict. However, the analysis assumes the code section is being evaluated for potential application to ADU permits or represents the municipality's general permitting framework that would apply to ADUs.

**Recommended Remediation:** If SEC_8.16.35 applies to ADU permits: (1) Remove or modify subsection (f) to eliminate discretionary denial authority for ADU applications; (2) Add automatic deemed-approval provision if decision not issued within 60 days; (3) Clarify that subsection (f) discretionary review does not apply to ADU permits, which must be processed ministerially; (4) Ensure no conditions can be imposed that delay or deny ADU permits except those consistent with state ADU ordinance requirements. If SEC_8.16.35 applies only to solar systems: Clarify scope and create separate ADU-specific procedures compliant with Government Code Section 66317.

### F-007: Section 3 (Government Code Section 66317) vs SEC_36.44.65

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.44.65.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV2DEREPR_S36.44.65DEREPR)

**Analysis:**

1. The bill provision (Government Code Section 66317) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing, notwithstanding Sections 65901, 65906, or local ordinance regulating variance or special use permit issuance.' It explicitly prohibits discretionary review and requires ministerial approval within 60 days with deemed approval if timelines are missed.

2. The municipal code section (SEC_36.44.65) establishes a three-tiered development review process: (a) administrative procedures, (b) zoning administrator procedures with discretionary authority, and (c) city council review. Critically, subsection (b) grants the zoning administrator authority to conduct discretionary development review, make recommendations, and take final action on variances and conditional use permits. The code also states 'The zoning administrator or community development director may require that any application be reviewed through the more formal development review process, including design review.'

3. The pre-extracted triples confirm: (SB543_SEC3, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC3, REQUIRES, adu_permit_application_considered_ministerially). The code's discretionary review authority directly contradicts the bill's ministerial mandate.

4. This is a direct, measurable contradiction. The bill explicitly prohibits discretionary review and hearing for ADU applications; the code explicitly permits and authorizes discretionary zoning administrator review and the ability to require more formal (discretionary) development review processes.

5. The code does not carve out ADU applications from its discretionary development review procedures. There is no exemption stating that ADU applications bypass the zoning administrator procedures and administrative review levels.

**Recommended Remediation:** Add explicit exemption language to SEC_36.44.65 stating: 'Notwithstanding any other provision of this section, accessory dwelling unit (ADU) applications shall be processed ministerially without discretionary review, hearing, or zoning administrator discretion, in compliance with Government Code Section 66317. ADU applications shall not be subject to the zoning administrator procedures in subsection (b) or required to proceed through more formal development review processes.'

### F-008: Section 3 (Government Code Section 66317) vs SEC_36.56.45

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.56.45.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV16APHEAP_S36.56.45EFDA)

**Analysis:**

1. The bill provision (Section 3) mandates that ADU permit applications be 'considered and approved ministerially without discretionary review or hearing' and establishes strict timelines: 15 business days for completeness determination, 60 days for approval/denial of completed applications, and automatic deemed approval if timelines are missed. It explicitly prohibits local ordinances from being 'the basis for the delay or denial' except for ADU-specific ordinances.

2. The code section (SEC_36.56.45) establishes a 10-day effectiveness period for various discretionary permits (variances, conditional use permits, planned unit development permits, etc.) and a 30-day period for amendments and agreements. Critically, this section does not distinguish ADU permits from other discretionary permits and does not reference ministerial processing or the compressed timelines mandated by the state bill.

3. The pre-extracted triples confirm the bill PROHIBITS 'discretionary_review_or_hearing_for_adu_permit' and OVERRIDES 'local_ordinance_regulating_variance_or_special_use_permit.' The code section makes no exception for ADUs and treats all permits uniformly under discretionary review frameworks with effectiveness-date requirements that are independent of the state's mandatory approval/denial timelines.

4. This is a direct, measurable conflict. The bill requires ministerial (non-discretionary) processing with specific approval/denial deadlines and automatic deemed approval. The code section's framework contemplates discretionary review with post-decision effectiveness periods. An ADU permit cannot simultaneously be processed ministerially under the 60-day state timeline AND be subject to the code's discretionary permit framework with 10-day effectiveness periods.

5. The code section does not explicitly reference ADUs or carve out an exception for ministerial ADU processing. This creates a direct contradiction: the code's discretionary permit structure and effectiveness-date requirements are incompatible with the bill's mandatory ministerial processing and approval/denial timelines.

**Recommended Remediation:** Amend SEC_36.56.45 to explicitly exclude ADU permits from the discretionary permit framework and effectiveness-date requirements. Add language: 'Accessory dwelling unit (ADU) permits are not subject to this section and shall be processed ministerially in accordance with Government Code Section 66317, including all timelines and deemed approval provisions therein.' Alternatively, create a separate ADU permit section that references and incorporates the state's ministerial processing requirements and timelines.

### F-009: Section 4 (Gov. Code § 66320) vs SEC_36.24.75

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.24.75.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVIIIOTZOOVDI_DIV2PUFAPFZODIST_S36.24.75DEREAP)

**Analysis:**

1. The bill provision (Section 4, Gov. Code § 66320) mandates that local agencies WITHOUT an ADU ordinance MUST approve or disapprove ADU permit applications ministerially WITHOUT discretionary review. It explicitly PROHIBITS discretionary review.

2. The code section (SEC_36.24.75) REQUIRES development review approval and PERMITS special city council review for projects deemed appropriate by council. This establishes a discretionary review pathway.

3. The pre-extracted triples confirm: Bill PROHIBITS discretionary_review_of_adu_permit_application; Code PERMITS special_city_council_review and REQUIRES development_review_approval.

4. This is a direct, explicit contradiction. The bill says 'no discretionary review' for ADU permits (when no ADU ordinance exists). The code says discretionary review (development review and council review) shall be required or may be substituted. These cannot both be true simultaneously for ADU permit applications.

5. The conflict is not interpretive—it is structural and measurable. The bill's ministerial-only mandate directly contradicts the code's discretionary review requirement.

**Recommended Remediation:** SEC_36.24.75 must be amended to exempt ADU permit applications from development review approval requirements and to prohibit special city council review substitution for ADU permits, ensuring ministerial approval-only processing as mandated by state law for agencies without ADU ordinances.

### F-010: Section 4 (Government Code 66320) vs SEC_36.46.90

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.46.90.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV5PLUNDEPE_S36.46.90HEAC)

**Analysis:**

1. The bill provision (Section 4, Government Code 66320) mandates that local agencies WITHOUT an ADU ordinance MUST approve or disapprove ADU permit applications ministerially WITHOUT discretionary review.

2. The code section (SEC_36.46.90) governs PUD (Planned Unit Development) permits, which are distinct from ADU permits. However, the code requires: (a) public hearings per Division 16, (b) discretionary design guideline review per Division 2 of Article XVI, (c) zoning administrator authority and development review process, and (d) for 5+ lots, city council review with final authority.

3. The pre-extracted triples confirm: Bill PROHIBITS discretionary_review_of_adu_permit_application, while Code REQUIRES pud_permit_application_reviewed_per_design_guidelines, review_in_accordance_with_division_2_article_xvi, and zoning_administrator_hold_public_hearing.

4. The conflict is DIRECT and MEASURABLE: The bill explicitly prohibits discretionary review for ADU applications at agencies without ADU ordinances. The code explicitly requires discretionary design guideline review, public hearings, and development review processes. These are fundamentally incompatible procedural requirements.

5. The conflict applies if PUD permits can include or overlap with ADU applications, or if this municipality lacks an ADU ordinance and applies SEC_36.46.90 to ADU applications. The code's discretionary review requirements directly contradict the bill's ministerial-only mandate.

**Recommended Remediation:** Add explicit exemption to SEC_36.46.90 stating: 'This section does not apply to ADU permit applications. ADU permit applications shall be processed ministerially without discretionary review in accordance with Government Code Section 66320 for agencies without an ADU ordinance.' Alternatively, adopt a compliant ADU ordinance per Government Code Section 66314 to trigger different state law provisions.

### F-011: Section 4 (Government Code Section 66320) vs SEC_36.50.20

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.50.20.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV9SPDEPE_S36.50.20HEAC)

**Analysis:**

1. The bill provision (Section 4/GC 66320) mandates that local agencies WITHOUT an ADU ordinance MUST approve or disapprove ADU permit applications ministerially WITHOUT discretionary review. This explicitly prohibits discretionary review processes for ADU applications.

2. The code section (SEC_36.50.20) requires special design permits to be reviewed and approved 'in accordance with the development review process' (Section 36.44.45), which inherently involves discretionary review. When combined with other permits (variances, conditional use permits, subdivisions), it requires concurrent review with those discretionary processes.

3. The pre-extracted triples confirm: Bill PROHIBITS discretionary_review_of_adu_permit_application, while Code REQUIRES special_design_permit_review_and_approval through development_review_process and REQUIRES concurrent_review_with_other_permits (which are inherently discretionary).

4. This is a direct, measurable contradiction. If an ADU permit application is subject to SEC_36.50.20's special design permit requirement, the code mandates discretionary review through the development review process—directly violating the bill's prohibition of discretionary review for ADU applications in jurisdictions without ADU ordinances.

5. The conflict is explicit and not dependent on interpretation: ministerial approval (bill) vs. discretionary development review (code) are mutually exclusive procedural standards.

**Recommended Remediation:** SEC_36.50.20 must be amended to exempt ADU permit applications from the special design permit review requirement and discretionary development review process, or to provide that ADU applications are processed ministerially without discretionary review, consistent with GC 66320.

### F-012: Section 5 (Gov. Code § 66321) vs SEC_36.12.50

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.12.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV9REACUSST_S36.12.50DESTDESTR1R2ZODI)

**Analysis:**

1. The bill provision (Gov. Code § 66321) prohibits local agencies from establishing maximum square footage requirements less than 850 sq ft for efficiency ADUs and 1,000 sq ft for multi-bedroom ADUs. It also prohibits height limitations less than 16 feet for detached ADUs on lots with single-family or multifamily dwellings, and prohibits lot coverage requirements that prevent ADUs with 800 sq ft interior livable space and four-foot side/rear setbacks.

2. The municipal code SEC_36.12.50 applies to 'detached accessory structures' in R1 and R2 zoning districts. It establishes: (c) maximum size of 500 square feet; (e) maximum height of 16 feet with one-story limit; (b) maximum lot coverage of 30 percent of required rear yard; (g) side setback of zero feet only if within rear yard, otherwise 7 feet minimum; (h) rear setback minimum of 7 feet (reducible to zero under specific width conditions).

3. The pre-extracted triples confirm multiple prohibitions that directly conflict with the code's numerical thresholds: maximum square footage (500 sq ft vs. required 850-1,000 sq ft minimum), lot coverage restrictions (30% vs. bill's prohibition on lot coverage preventing 800 sq ft ADUs), and setback requirements (7-foot minimums vs. bill's requirement allowing 4-foot setbacks).

4. The conflicts are direct and measurable: 500 sq ft maximum < 850 sq ft minimum; 30% lot coverage cap may prevent 800 sq ft ADU construction; 7-foot setback minimums exceed the 4-foot threshold the bill requires be permitted.

5. The code section does not explicitly reference ADUs or distinguish between general accessory structures and ADUs. However, if ADUs are treated as 'detached accessory structures' under this section, the numerical thresholds create direct conflicts with state law mandates.

**Recommended Remediation:** Amend SEC_36.12.50 to: (1) increase maximum size to at least 850 sq ft for efficiency ADUs and 1,000 sq ft for multi-bedroom ADUs; (2) modify lot coverage restrictions to permit 800 sq ft ADUs with four-foot side and rear setbacks; (3) reduce minimum setback requirements to four feet for side and rear yards for ADUs; (4) clarify that height, size, and setback standards for ADUs comply with Gov. Code § 66321 minimums. Alternatively, create a separate ADU section that explicitly exempts ADUs from SEC_36.12.50 accessory structure standards and applies state-mandated minimums instead.

### F-013: Section 5, subdivision (b)(3) vs SEC_36.20.40 (Floor Area Ratio provisions)

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.20.40.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVIINZO_DIV6GEINMMZODIST_S36.20.40MMZODEST)

**Analysis:**

1. The bill provision (Gov. Code § 66321) explicitly prohibits local agencies from establishing floor area ratio (FAR) requirements that prevent construction of ADUs with at least 800 square feet of interior livable space with four-foot side and rear yard setbacks.

2. SEC_36.20.40 applies to the MM Zone and establishes mandatory floor area ratio caps: 0.35 maximum for industrial/office/warehouse retail, 0.45 for warehousing, and 0.55 for personal storage facilities. These FAR limitations apply to 'new land uses and structures' without explicit exemption for ADUs.

3. The pre-extracted triples confirm: (SB543_SEC5, PROHIBITS, local_agency_establish_floor_area_ratio_requirement_preventing_adu_with_800_square_feet_interior_livable_space) directly contradicts (SEC_36.20.40, CAPS_AT, floor_area_ratio_industrial_office_warehouse_retail:035) and related FAR caps.

4. This is a direct, measurable conflict. The bill prohibits FAR requirements that block 800 sq ft ADUs; the code mandates specific FAR caps that could mathematically prevent such ADU construction depending on lot size and existing development. The conflict is numerical and explicit, not interpretive.

5. Additionally, SEC_36.20.40 requires a 25-foot minimum front setback, which conflicts with the bill's prohibition on front setback requirements that prevent ADU construction with four-foot side/rear setbacks (though the bill does not explicitly mandate front setback allowances for ADUs).

The FAR conflict is the primary hard conflict.

**Recommended Remediation:** Add explicit exemption to SEC_36.20.40 stating: 'Floor area ratio requirements shall not apply to or shall be waived for accessory dwelling units (ADUs) as defined by state law, to the extent necessary to permit ADU construction with at least 800 square feet of interior livable space.' Alternatively, establish ADU-specific development standards that comply with Gov. Code § 66321 requirements.

### F-014: Section 5 (Gov. Code § 66321) vs SEC_36.18.45

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.18.45.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVCOZO_DIV6CORETECRZODIST_S36.18.45CRZODEST)

**Analysis:**

1. The bill provision (Gov. Code § 66321) explicitly prohibits local agencies from establishing floor area ratio (FAR) requirements that prevent construction of ADUs with at least 800 square feet of interior livable space with 4-foot side and rear yard setbacks.

2. The municipal code SEC_36.18.45 establishes a Floor Area Ratio of 0.35 for offices and R&D uses, and 1.35 for mixed-use in the CRA Zone. These FAR caps apply to 'new land uses and structures' without explicit exemption for ADUs.

3. The pre-extracted triples confirm the bill prohibits 'local_agency_establish_floor_area_ratio_requirement_preventing_adu_with_800_square_feet_interior_livable_space.' The code's FAR requirements of 0.35-1.35 could mathematically prevent ADU construction on smaller lots, creating a direct numerical conflict.

4. This is a direct conflict: the bill's prohibition on FAR requirements that block 800 sq ft ADUs is measurable and specific. The code's FAR caps are explicit numerical thresholds that may prevent ADU development depending on lot size.

5. Additionally, the code's side and rear setback requirements (10 ft. minimum on any street side; equal to building height/10 ft. minimum next to residential; 10 ft. landscaping next to residential) exceed the bill's mandate allowing 4-foot side and rear yard setbacks for ADUs, creating a secondary hard conflict on setback standards.

6. The code's 45 ft. height limit and 3-story maximum also conflicts with the bill's requirement allowing 16-18 feet for detached ADUs and 25 feet (or local zoning height, whichever is lower) for attached ADUs.

**Recommended Remediation:** Amend SEC_36.18.45 to: (1) explicitly exempt ADUs from FAR requirements or establish FAR calculations that permit 800+ sq ft ADUs with 4-foot setbacks; (2) reduce side and rear setback requirements to 4 feet for ADUs; (3) increase height limits to minimum 16 feet for detached ADUs and 25 feet for attached ADUs (or tie to primary dwelling height per bill); (4) clarify that ADU development standards supersede general CRA zone standards per state law.

### F-015: Section 5 (Gov. Code § 66321(b)(4)) vs SEC_36.10.25 (Height limits section)

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.10.25.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV3SIMIR1ZODIST_S36.10.25R1ZODEST)

**Analysis:**

1. The bill provision (Gov. Code § 66321) prohibits local agencies from establishing height limitations that prevent ADUs from meeting specified minimum heights: 16 feet for detached ADUs on single-family/multifamily lots, 18 feet for detached ADUs near transit, and 25 feet (or local zoning height limit, whichever is lower) for attached ADUs up to two stories.

2. The municipal code SEC_36.10.25 establishes maximum building heights for the R1 zone: 24 feet for 1-story structures and 28 feet for 2-story structures. Additionally, it caps first-floor wall height at 15 feet and second-floor wall height at 22 feet.

3. The pre-extracted triples confirm multiple prohibitions against height limitations that would prevent ADU construction at specified minimum heights (16, 18, 20, and 25 feet thresholds).

4. The conflict is direct and measurable: The code's 24-foot maximum for 1-story structures and 28-foot maximum for 2-story structures appear facially compliant with the 16-18 foot detached ADU minimums and 25-foot attached ADU cap. However, the code's wall height restrictions (15 ft. first floor, 22 ft. second floor) create a direct conflict. A 2-story structure with a 15-foot first-floor wall and 22-foot second-floor wall height would result in a total building height of approximately 37 feet (15 ft + 22 ft), which exceeds the stated 28-foot maximum. More critically, the code's prescriptive wall height limits may prevent construction of ADUs meeting the bill's minimum height requirements when combined with roof pitch and other structural elements.

5. The specific numerical conflict: The bill requires allowance for attached ADUs up to 25 feet (or local zoning height, whichever lower), but the code caps 2-story structures at 28 feet total while limiting second-floor wall height to 22 feet, creating ambiguity about whether an attached ADU can achieve the bill's required heights within the code's constraints.

**Recommended Remediation:** Amend SEC_36.10.25 height limits to explicitly permit: (A) detached ADUs up to 16 feet on standard lots; (B) detached ADUs up to 18 feet (plus 2 feet for roof pitch) within half-mile of transit; (C) attached ADUs up to 25 feet or the primary dwelling's zoning height limit (whichever is lower), up to 2 stories. Revise wall height restrictions to accommodate these ADU height minimums or add explicit ADU exemption language.

### F-016: Section 5, Gov. Code § 66321(b)(4)(A) vs SEC_36.12.85

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.12.85.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.85PRAPMUMIACDWUN)

**Analysis:**

1. The bill provision (Gov. Code § 66321(b)(4)(A)) mandates that local agencies SHALL NOT establish height limitations less than 16 feet for detached ADUs on lots with existing or proposed single-family or multifamily dwellings.

2. The municipal code (SEC_36.12.85) caps detached unit height at 28 feet maximum for 1- or 2-story structures. While 28 feet exceeds the 16-foot minimum, this is not the conflict.

3. The critical conflict: The bill's section (b)(4)(A) applies to detached ADUs on lots with 'existing or proposed single-family or multifamily dwelling.' The code section SEC_36.12.85 explicitly applies ONLY to 'multi-family residential site[s]' and does not address detached ADUs on single-family residential lots at all.

4. More directly: The bill prohibits height limitations that prevent 16-foot detached ADUs on single-family lots. The code provides no standards for detached ADUs on single-family residential sites, meaning such ADUs would fall back to underlying zoning district requirements, which may impose height restrictions below 16 feet—directly violating the bill's prohibition.

5. The pre-extracted triples confirm: Bill prohibits 'height_limitation_less_than_16_feet_for_detached_adu_on_lot_with_single_family_multifamily_dwelling,' but the code only addresses multi-family sites and caps height at 28 feet without establishing a minimum floor for single-family contexts.

6. This is a direct, measurable contradiction: The bill mandates minimum 16-foot height allowance for detached ADUs on single-family lots; the code provides no such protection for single-family residential contexts.

**Recommended Remediation:** Add provisions to SEC_36.12.85 (or create a companion section) establishing detached ADU standards for single-family residential sites, including a minimum height limit of 16 feet for detached ADUs, consistent with Gov. Code § 66321(b)(4)(A). Alternatively, clarify that detached ADUs on single-family lots are governed by separate standards that comply with state minimums.

### F-017: Section 6, subsection (a)(4)(A)(ii) vs SEC_36.12.75(d)

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.12.75.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.75MANUUN)

**Analysis:**

1. The bill provision (Section 6, subsection (a)(4)(A)(ii)) mandates that on a lot with an EXISTING multifamily dwelling, local agencies shall ministerially approve 'not more than eight detached ADUs' with the clarification that 'Number shall not exceed existing units on lot.' This establishes a maximum threshold of 8 detached ADUs (or existing units, whichever is lower) for existing multifamily properties.

2. The municipal code section (SEC_36.12.75(d)) explicitly limits detached ADUs on lots with existing multifamily dwellings to 'Not more than two (2) accessory dwelling units.' This is a hard numerical cap of 2 units.

3. The pre-extracted triples confirm the bill requires ministerial approval but do not capture the specific numerical conflict, which is evident from direct textual comparison.

4. This is a direct, measurable contradiction. The bill permits up to 8 detached ADUs (or existing units) on existing multifamily lots; the code permits only 2. There is no ambiguity—both provisions use explicit numerical thresholds that directly conflict.

5. The code's reference to 'Government Code Section 65852.2(A)' in subsection (a) is outdated; the bill provision references Section 66323, which supersedes prior law. The code has not been updated to reflect the new state mandate allowing 8 detached ADUs on existing multifamily lots.

**Recommended Remediation:** Amend SEC_36.12.75(d) to read: 'Not more than eight (8) detached accessory dwelling units (or the number of existing units on the lot, whichever is less) that are located on a lot that has an existing multi-family dwelling are allowed to be detached from that multi-family dwelling subject to a height limit in compliance with Section 36.12.85 and four (4) foot rear yard and side setbacks.' Additionally, update all references from Government Code Section 65852.2 to Section 66323 to reflect current state law.

### F-018: Section 6 (Gov. Code § 66323) vs SEC_36.10.35

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.10.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV3SIMIR1ZODIST_S36.10.35SUR1ZOCRPAWIREFRPUST)

**Analysis:**

1. The bill provision (Gov. Code § 66323) mandates ministerial approval of ADU/JADU applications meeting specified criteria. Section 6(a)(1) explicitly allows one ADU and one JADU per lot with a single-family dwelling. Section 6(b) prohibits local agencies from imposing objective development or design standards not authorized by the state section.

2. The municipal code SEC_36.10.35(c) states: 'A flag lot or other lot without the required frontage on a public street may contain one (1) single-family dwelling, one (1) accessory dwelling unit and one (1) junior accessory dwelling unit.' This appears facially compliant with the bill's allowance of one ADU and one JADU.

3. However, SEC_36.10.35 requires that flag lot subdivisions undergo a planned unit development (PUD) permit approval process (stated in the opening paragraph: 'shall require approval of a planned unit development permit'). This is a discretionary approval process, not ministerial approval.

4. The conflict is direct and measurable: The bill mandates ministerial approval for ADU/JADU applications meeting state criteria. The code requires discretionary PUD approval for flag lots (which commonly lack required street frontage). When an ADU/JADU application involves a flag lot subdivision, the code's PUD requirement directly contradicts the bill's ministerial approval mandate. The bill explicitly prohibits imposing standards 'not authorized by this section' (§6(b)), and a PUD permit requirement is not authorized by the state statute.

5. The pre-extracted obligations confirm the bill requires ministerial approval; the code's silence on obligations reflects its discretionary framework, which is the contradiction.

**Recommended Remediation:** Amend SEC_36.10.35 to exempt ADU/JADU applications that comply with Government Code § 66323 from the planned unit development permit requirement, allowing them to proceed through ministerial approval as mandated by state law. Alternatively, clarify that PUD approval for flag lot subdivisions does not apply to ADU/JADU applications meeting state criteria.

### F-019: Section 7, subsection (c)(1) and (c)(2) vs SEC_43.10

- **Confidence:** 0.95
- **Code Section Title:** SEC. 43.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH43CITRIMFE_S43.10ACUSFU)

**Analysis:**

1. The bill provision (Section 7, subsection c(1)) explicitly PROHIBITS local agencies from imposing impact fees on ADUs with 750 square feet or less of interior livable space. It further defines 'impact fee' in subsection (c)(2) to include fees as defined in Government Code Section 66000(b), including Section 66477 fees, but excludes connection or capacity charges.

2. The municipal code section (SEC_43.10) establishes a citywide transportation impact fee fund and REQUIRES that 'all transportation impact fees collected under this chapter shall be deposited into this fund' and that 'the use of the fees shall be designated solely for transportation improvements.' This code creates a mechanism to collect and use transportation impact fees without any exemption for ADUs of 750 square feet or less.

3. The pre-extracted triples confirm: (SB543_SEC7, PROHIBITS, local_agency_special_district_water_corporation_imposing_impact_fee_on_adu_750_sq_ft_or_less) and (SEC_43.10, REQUIRES, transportation_impact_fees_deposit_into_fund). These directly contradict.

4. This is a direct, measurable contradiction. The bill explicitly prohibits impact fees on small ADUs; the code requires collection of transportation impact fees without carving out an ADU exemption. A transportation impact fee is an 'impact fee' under the bill's definition.

5. The code must be amended to exempt ADUs of 750 square feet or less (and JADUs of 500 square feet or less) from the transportation impact fee requirement, consistent with Government Code Section 66311.5(c)(1).

**Recommended Remediation:** Amend SEC_43.10 to add an exemption: 'Notwithstanding the above, transportation impact fees shall not be imposed on accessory dwelling units (ADUs) with 750 square feet or less of interior livable space, or junior accessory dwelling units (JADUs) with 500 square feet or less of interior livable space, in accordance with Government Code Section 66311.5(c)(1).'

### F-020: Section 7 (Government Code Section 66311.5) vs SEC_43.5.b.1

- **Confidence:** 0.95
- **Code Section Title:** SEC. 43.5.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH43CITRIMFE_S43.5FERE)

**Analysis:**

1. The bill provision (SB543 Section 7) explicitly PROHIBITS local agencies from imposing impact fees on ADUs with 750 square feet or less interior livable space, and requires that impact fees for ADUs exceeding 750 square feet be charged proportionately to primary dwelling square footage. It defines 'impact fee' to include fees under Government Code Section 66000(b) and Section 66477.

2. The municipal code section (SEC_43.5) establishes a citywide transportation impact fee imposed on 'traffic-generating development' including residential uses. Section 43.5.b.1 explicitly states: 'Residential (single-family and multi-family). Fee shall be charged for each new dwelling unit.' This applies a per-unit fee structure to all new dwelling units without exception for ADUs or size-based thresholds.

3. The pre-extracted triples confirm the bill's prohibition: (SB543_SEC7, PROHIBITS, local_agency_special_district_water_corporation_imposing_impact_fee_on_adu_750_sq_ft_or_less) and (SB543_SEC7, REQUIRES, impact_fees_for_adu_exceeding_750_sq_ft_charged_proportionately_to_primary_dwelling_square_footage).

4. This is a direct, measurable contradiction. The bill prohibits impact fees on ADUs ≤750 sq ft; the code imposes a per-dwelling-unit transportation impact fee with no ADU exemption or size-based reduction. The code's definition of 'residential' dwelling units would include ADUs, triggering the prohibited fee.

5. The conflict is explicit and numerical: the bill sets a 750 sq ft threshold with proportional charging above that; the code applies uniform per-unit fees regardless of size or ADU status.

**Recommended Remediation:** Amend SEC_43.5.b.1 to add: 'Accessory Dwelling Units (ADUs) with 750 square feet or less interior livable space are exempt from this transportation impact fee. ADUs exceeding 750 square feet shall be charged a proportionate fee based on the ratio of ADU square footage to primary dwelling square footage, consistent with Government Code Section 66311.5(c).'

### F-021: Section 9 (Government Code Section 66311.7) vs SEC_25.204

- **Confidence:** 0.95
- **Code Section Title:** SEC. 25.204.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH25NEPR_ARTVCOCOINPE_S25.204SCPE)

**Analysis:**

1. The bill provision (Section 9) mandates that local agencies SHALL NOT deny permits for unpermitted ADUs/JADUs constructed before January 1, 2020, except in narrow circumstances (Health and Safety Code Section 17920.3 violations). It further REQUIRES that local agencies approve necessary permits to correct noncompliance found during inspection.

2. The code section (SEC_25.204) broadly PROHIBITS code compliance inspection permits and building permits for nonconforming structures, including prohibitions on: (a) permits for unauthorized construction/repair/maintenance, (b) reconstruction of nonconforming structures, (c) major system reinstallation/replacement, and (d) any permit that would extend the life of nonconforming structures or uses.

3. The pre-extracted triples confirm direct contradictions: The bill PROHIBITS denial of permits for unpermitted ADUs/JADUs (pre-2020) and REQUIRES approval of necessary permits for corrections. The code PROHIBITS permits for nonconforming structure reconstruction, major system replacement, and anything extending structure life.

4. This is a direct, measurable contradiction. An unpermitted ADU/JADU constructed before 2020 would likely be classified as a nonconforming structure under the municipal code. The bill mandates permit approval (with limited exceptions); the code mandates permit denial for such structures. These are irreconcilable without amendment.

5. The bill's mandate to approve permits for correcting noncompliance in pre-2020 unpermitted ADUs/JADUs directly conflicts with the code's blanket prohibition on permits for nonconforming structures, reconstruction, and system replacement.

**Recommended Remediation:** SEC_25.204 must be amended to add an exception for unpermitted ADUs/JADUs constructed before January 1, 2020, allowing code compliance inspection permits and building permits for health and safety corrections as mandated by state law, notwithstanding the general prohibitions on nonconforming structure permits.

### F-022: Section 9 (Government Code Section 66311.7) vs SEC_36.12.110

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.12.110.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.110CONOCOVI)

**Analysis:**

1. The bill provision (Section 9) PROHIBITS local agencies from denying permits for unpermitted ADUs/JADUs constructed before January 1, 2020, due to violations of building standards (66311.7(a)(1)) or noncompliance with ADU/JADU articles or local ordinances (66311.7(a)(2)). The only exception is when correction is necessary to comply with Health and Safety Code Section 17920.3 standards (66311.7(b)). Additionally, 66311.7(f) REQUIRES that when noncompliance is found, the local agency SHALL NOT penalize the applicant and SHALL approve necessary permits for correction.

2. The code section (SEC_36.12.110) PROHIBITS correction of nonconforming zoning conditions, building code violations, or unpermitted structures for ADUs UNLESS: (a) they present a threat to public health and safety, OR (b) correction is necessary to the primary dwelling unit to protect health and safety. This creates a broader exception than the bill allows.

3. The pre-extracted triples confirm the conflict: The bill PROHIBITS denial based on building code violations and noncompliance (with narrow exceptions), while the code PROHIBITS correction requirements (with broader exceptions tied to 'threat to public health and safety' rather than the specific Health and Safety Code Section 17920.3 standard).

4. This is a DIRECT conflict. The bill uses 'shall not deny permit' language tied to specific statutory standards (Health and Safety Code 17920.3), while the code uses 'shall not be required' language tied to a broader, undefined standard ('threat to public health and safety'). The code's standard is more permissive in allowing corrections but creates ambiguity about what constitutes a qualifying threat.

5. The core conflict: The bill mandates a specific, narrow exception (Health and Safety Code 17920.3 compliance), but the code allows corrections based on a broader 'threat to public health and safety' standard that is not defined by reference to the state statute. This could allow the municipality to require corrections beyond what the state bill permits.

**Recommended Remediation:** Amend SEC_36.12.110 to explicitly reference Health and Safety Code Section 17920.3 as the sole standard for requiring corrections to unpermitted ADUs/JADUs constructed before January 1, 2020. Replace 'threat to public health and safety' with 'conditions that would render the building substandard under Health and Safety Code Section 17920.3.' This aligns the municipal code with the state bill's specific statutory reference and narrow exception framework.

### F-023: Section 11, subsections (a)(1), (a)(4), (d) vs SEC_36.46.90

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.46.90.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV5PLUNDEPE_S36.46.90HEAC)

**Analysis:**

1. The bill provision (Section 11) mandates that JADU permit applications be 'considered ministerially without discretionary review or hearing, notwithstanding Sections 65901, 65906, or local ordinance regulating variance or special use permit issuance' (subsection a(1)). It explicitly PROHIBITS discretionary review or hearing for JADU applications.

2. The code section SEC_36.46.90 requires that 'Upon receipt of a complete PUD permit application in proper form, the zoning administrator shall hold a duly noticed public hearing in accordance with Division 16' and that applications 'shall be reviewed in accordance with the zoning administrator authority and development review process.' This mandates discretionary review and a public hearing.

3. The pre-extracted triples confirm: Bill PROHIBITS 'discretionary_review_or_hearing_for_adu_permit' while Code REQUIRES 'zoning_administrator_hold_public_hearing' and 'review_in_accordance_with_division_2_article_xvi' (discretionary development review).

4. This is a direct, explicit contradiction. The bill's language 'notwithstanding...local ordinance' at subsection (d) further reinforces that local ordinances cannot impose discretionary review or hearing requirements that conflict with the ministerial JADU process.

5. The conflict is not dependent on interpretation—the bill explicitly prohibits what the code explicitly requires. A JADU cannot simultaneously be processed ministerially without discretionary review AND be subject to a public hearing and development review process.

**Recommended Remediation:** SEC_36.46.90 must be amended to exempt JADU applications from the public hearing and discretionary development review requirements. Specifically: (1) Add language stating that JADU applications are processed ministerially without public hearing or discretionary review, notwithstanding other provisions of this section; (2) Clarify that the 60-day ministerial approval timeline in Government Code Section 66335 supersedes any hearing or review timelines in Division 16 and Division 2 of Article XVI; (3) Ensure JADU applications are not subject to the concurrent subdivision review and approval/disapproval linkage requirements when processed as standalone applications.

### F-024: Section 11 (Government Code Section 66335) vs SEC_36.13.50

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.13.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV11DUUROPHO_S36.13.50FIDE)

**Analysis:**

1. The bill provision (Government Code Section 66335) mandates that JADU permit applications be 'considered ministerially without discretionary review or hearing' (subsection a(1)) and explicitly prohibits local ordinances from being 'the basis for the delay or denial of a building permit or a use permit under this section' (subsection d).

2. The municipal code section (SEC_36.13.50) allows the city to deny a 'dual urban opportunity development' (DUOD) application based on discretionary findings by the chief building official regarding 'specific, adverse impact' on public health, safety, or the physical environment. This creates a discretionary denial pathway.

3. The pre-extracted triples confirm: (SB543_SEC11, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC11, PROHIBITS, local_ordinance_policy_regulation_other_than_jadu_ordinance_basis_for_delay_or_denial). The code section directly contradicts both prohibitions by establishing a discretionary review standard.

4. This is a direct, measurable conflict. The bill explicitly prohibits discretionary review and denial based on local ordinances (except JADU-specific ordinances). The code explicitly permits discretionary denial based on the chief building official's written findings—a classic discretionary determination.

5. The code's reference to 'specific adverse impact' standards does not cure the conflict because: (a) the determination is made by the chief building official using discretionary judgment ('makes a written finding'), (b) the standard itself ('preponderance of the evidence') is discretionary, and (c) the code allows denial for reasons beyond JADU-specific ordinances, violating subsection (d) of the bill.

**Recommended Remediation:** Remove or substantially revise SEC_36.13.50 to eliminate the discretionary denial pathway for JADU/DUOD applications. If the city intends to retain any denial authority, it must be limited to objective, non-discretionary criteria contained in a JADU-specific ordinance consistent with Government Code Section 66335, and must not reference 'specific adverse impact' standards that require discretionary judgment by the chief building official. Alternatively, clarify that SEC_36.13.50 applies only to non-JADU development and does not apply to junior accessory dwelling unit applications.

### F-025: Section 11 (Government Code Section 66335) vs SEC_36.06.50(a)

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.06.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIIIGERESPPREXIN_DIV2ALLAUSPERE_S36.06.50EXZOPERE)

**Analysis:**

1. The bill (Government Code Section 66335) mandates that JADU permit applications be 'considered ministerially without discretionary review or hearing, notwithstanding Sections 65901, 65906, or local ordinance regulating variance or special use permit issuance' (subsection a(1)). It further prohibits 'local ordinance, policy, or regulation, other than a junior accessory dwelling unit ordinance consistent with this article' from being 'the basis for the delay or denial of a building permit or a use permit' (subsection d).

2. The code section SEC_36.06.50(a) exempts 'Accessory dwelling units and junior accessory dwelling units' from zoning permit requirements, but requires them to be 'designed in compliance with Section 36.12.60 through Section 36.12.120.' This creates a conditional exemption rather than a ministerial approval process.

3. The pre-extracted triples confirm the bill REQUIRES ministerial consideration and PROHIBITS discretionary review. The code's reference to design compliance with Sections 36.12.60-36.12.120 (not provided but referenced) suggests design review requirements that could constitute discretionary review.

4. This is a direct conflict: The bill explicitly prohibits discretionary review and mandates ministerial processing with specific timelines (15 business days for completeness determination, 60 days for approval/denial). The code's language requiring compliance with design standards in other sections creates potential for discretionary design review, which the bill explicitly prohibits.

5. The code does not establish the ministerial approval process, timelines, or completeness determination procedures mandated by the bill. It merely exempts JADUs from zoning permits while potentially subjecting them to design review standards.

**Recommended Remediation:** Amend SEC_36.06.50(a) to explicitly establish a ministerial JADU approval process with: (1) 15 business day completeness determination timeline; (2) 60 day approval/denial timeline for existing single-family dwellings; (3) prohibition on discretionary design review; (4) specific incomplete items procedures with cure rights; (5) deemed-complete provisions if timelines are missed; (6) appeal procedures capped at 60 business days. Remove or clarify that design compliance requirements in Sections 36.12.60-36.12.120 are objective, non-discretionary standards applied ministerially, not subject to design review discretion.

### F-026: Section 11 vs SEC_36.44.65

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.44.65.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV2DEREPR_S36.44.65DEREPR)

**Analysis:**

1. The bill (Section 11) mandates that JADU permit applications be 'considered ministerially without discretionary review or hearing' and explicitly prohibits local ordinances from being 'the basis for the delay or denial' of JADU permits. It also overrides Sections 65901, 65906, or local ordinance regulating variance or special use permit issuance.

2. The code section (SEC_36.44.65) establishes a multi-tiered development review process with three levels of evaluation: administrative, zoning administrator public hearings, and city council public hearings. Critically, subsection (b) grants the zoning administrator authority to conduct development review on applications including variances and conditional use permits, with appeal rights to city council. The code also permits the zoning administrator or community development director to 'require that any application be reviewed through the more formal development review process, including design review.'

3. The pre-extracted triples confirm: (SB543_SEC11, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC11, OVERRIDES, sections_65901_65906_or_local_ordinance_variance_special_use_permit). These directly contradict the code's discretionary hearing procedures.

4. This is a direct, measurable contradiction. The bill explicitly prohibits discretionary review and hearings for JADU applications, while the code explicitly provides for zoning administrator hearings, design review, and city council appeals as standard procedures that can be applied to any application.

5. The code's reference to development review 'at three (3) levels of evaluation' including public hearings directly violates the bill's ministerial-only mandate. The code must be amended to exempt JADU applications from all discretionary review procedures and establish a purely ministerial approval pathway with no hearing rights.

**Recommended Remediation:** Add explicit exemption to SEC_36.44.65 stating: 'Notwithstanding any other provision of this Section, Junior Accessory Dwelling Unit (JADU) applications shall be processed ministerially without discretionary review, public hearings, or design review requirements. JADU applications shall not be subject to zoning administrator or city council public hearing procedures and shall be approved or denied based solely on compliance with applicable JADU ordinance standards within the timeframes specified by Government Code Section 66335.'

### F-027: Section 11, subsections (e)(1) and (e)(2) vs SEC_3.18.14

- **Confidence:** 0.95
- **Code Section Title:** SEC. 3.18.14.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH3AD_ARTIIBIOUAD_DIV2ERCOMAOUADSIADFR_S3.18.14SAIGAPUPDEREET)

**Analysis:**

1. The bill provision (Section 11) mandates that JADU permit applications be considered ministerially without discretionary review or hearing, and explicitly prohibits local ordinances from being the basis for delay or denial (subsection d). It requires permitting agencies to provide an appeal process to the governing body or director, with a 60 business day deadline for final written determination after appeal (subsection e).

2. The municipal code section (SEC_3.18.14) permits appeals to the planning commission only, with a 10-day filing deadline after permit denial or revocation. It does not reference governing body appeals or a 60 business day determination period.

3. The pre-extracted triples confirm: Bill requires 'city_or_county_provide_appeal_right_to_governing_body_or_planning_commission' and 'caps_at final_written_determination_after_appeal:60_business_days'. The code only permits 'appeal_to_planning_commission' and 'caps_at appeal_filing_deadline:10_days'.

4. This is a direct, measurable conflict: (a) The bill requires appeal rights to BOTH governing body OR planning commission (with flexibility); the code provides only planning commission. (b) The bill requires a 60 business day determination period post-appeal; the code specifies only a 10-day filing deadline with no determination timeline. (c) The code's 10-day filing deadline may conflict with the bill's intent to provide meaningful appeal rights within the ministerial process framework.

5. The code fails to establish the required appeal pathway to the governing body and lacks the 60 business day final determination deadline mandated by the bill.

**Recommended Remediation:** Amend SEC_3.18.14 to: (1) Explicitly provide appeal rights to both the planning commission AND governing body (or director) for JADU permit denials; (2) Add a requirement that the permitting agency provide a final written determination within 60 business days after receipt of an appeal; (3) Clarify that the 10-day filing deadline applies to appeal submission, not the agency's determination deadline; (4) Ensure the appeal process does not extend beyond 60 business days regardless of whether appeals go to both planning commission and governing body.

### F-028: Section 11 (Government Code Section 66335) vs SEC_36.50.50

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.50.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV10PLCOPE_S36.50.50HEAC)

**Analysis:**

1. The bill provision (Section 11) mandates that JADU permit applications be 'considered ministerially without discretionary review or hearing' and explicitly prohibits discretionary review or hearing for JADU permits. It further prohibits local ordinances from being the basis for delay or denial except for JADU-specific ordinances.

2. The code section (SEC_36.50.50) establishes a planned community permit review process that requires 'duly noticed public hearings' conducted by the zoning administrator for new development/redevelopment and increases in use intensity exceeding 2,000 square feet, with subsequent city council review and hearings. This is a discretionary review process with mandatory public hearings.

3. The pre-extracted triples confirm: (SB543_SEC11, PROHIBITS, discretionary_review_or_hearing_for_adu_permit) and (SB543_SEC11, PROHIBITS, local_ordinance_policy_regulation_other_than_jadu_ordinance_basis_for_delay_or_denial). The code section directly contradicts these prohibitions by requiring discretionary hearings.

4. This is a direct, explicit conflict. The bill unambiguously requires ministerial processing without hearings; the code unambiguously requires duly noticed public hearings with discretionary review by multiple bodies (zoning administrator and city council).

5. A JADU application falling within the planned community zone would trigger SEC_36.50.50's hearing requirements, directly violating Section 11's mandate for ministerial processing. The conflict is not interpretive—it is structural and measurable.

**Recommended Remediation:** Amend SEC_36.50.50 to explicitly exempt JADU permit applications from the discretionary hearing and review requirements. Add language stating: 'JADU permit applications shall be processed ministerially without discretionary review or public hearing, in accordance with Government Code Section 66335, notwithstanding the hearing and review requirements of this section.'

### F-029: Section 12 (Government Code Section 66335.5) vs SEC_37.10

- **Confidence:** 0.95
- **Code Section Title:** SEC. 37.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH37VISECO_S37.10PE)

**Analysis:**

1. The bill provision (Section 12) mandates that local agencies WITHOUT a JADU ordinance MUST approve or disapprove JADU permit applications ministerially WITHOUT discretionary review (per Section 66335).

2. The code section (SEC_37.10) establishes a discretionary review process for state franchise holder permit applications, including: (a) director review with compliance determination, (b) 60-day approval/denial decision, (c) detailed denial explanations, and (d) city council appeal with options to affirm, remand, or conduct public hearings.

3. The pre-extracted triples confirm: Bill PROHIBITS discretionary_review; Code REQUIRES compliance_with_chapter_provisions (which includes discretionary director and council review).

4. This is a direct, structural conflict. The bill explicitly prohibits discretionary review for JADU applications when no JADU ordinance exists. The code explicitly provides for discretionary review (director determination, council appeal with hearing option). These are mutually exclusive requirements.

5. The conflict is not interpretive—it is a direct contradiction between 'ministerial approval/disapproval without discretionary review' (bill) and 'director approval/denial with council appeal and potential public hearing' (code). The code's appeal process with hearing option (SEC_37.10.d.3) is the antithesis of ministerial processing.

**Recommended Remediation:** SEC_37.10 must be amended to provide ministerial (non-discretionary) approval/disapproval for JADU permit applications when the local agency lacks a JADU ordinance per Section 66333. Specifically: remove discretionary review authority from the director, eliminate the council appeal process for JADU applications, and establish objective approval criteria that do not permit denial based on discretionary factors. Alternatively, the municipality must adopt a JADU ordinance per Section 66333 to trigger the discretionary review framework.

### F-030: Section 12 (Government Code Section 66335.5) vs SEC_36.24.75

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.24.75.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVIIIOTZOOVDI_DIV2PUFAPFZODIST_S36.24.75DEREAP)

**Analysis:**

1. The bill provision (Section 12) mandates that local agencies WITHOUT a JADU ordinance MUST approve or disapprove JADU permit applications ministerially WITHOUT discretionary review. It explicitly PROHIBITS discretionary review for these applications.

2. The code section (SEC_36.24.75) REQUIRES development review approval and PERMITS special city council review as a substitute for development review permits. This allows discretionary judgment by the council for projects deemed 'appropriate.'

3. The pre-extracted triples confirm: Bill PROHIBITS discretionary_review; Code PERMITS special_city_council_review (which is inherently discretionary).

4. This is a direct, measurable contradiction. The bill explicitly forbids discretionary review for JADU applications at agencies without JADU ordinances. The code explicitly permits discretionary council review. These cannot both be satisfied simultaneously.

5. If this municipality is a local agency without a JADU ordinance receiving a JADU permit application, SEC_36.24.75's requirement for development review approval and permission for special city council review directly violates the state bill's mandate for ministerial (non-discretionary) approval/disapproval.

**Recommended Remediation:** Amend SEC_36.24.75 to explicitly exempt JADU permit applications from development review approval requirements and special city council review, requiring instead ministerial approval/disapproval without discretionary review per Government Code Section 66335. Alternatively, adopt a JADU ordinance per Section 66333 to trigger different state requirements.

### F-031: Section 12 (Gov. Code § 66335.5) vs SEC_36.50.90

- **Confidence:** 0.95
- **Code Section Title:** SEC. 36.50.90.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV11PRPL_S36.50.90AUHEAC)

**Analysis:**

1. The bill provision (Gov. Code § 66335.5) mandates that when a local agency without a JADU ordinance receives a JADU permit application, it 'shall approve or disapprove ministerially without discretionary review' per Section 66335. This requires mandatory ministerial (non-discretionary) approval/disapproval.

2. The code section (SEC_36.50.90) establishes a multi-step discretionary process for precise plans: (a) City Council schedules authorization hearing with discretionary consideration; (b) Application goes before Environmental Planning Commission for discretionary recommendation; (c) City Council then exercises discretionary approval/disapproval 'in modified form' or disapproval based on findings; (d) Council may refer substantial amendments back to commission for further discretionary review.

3. The pre-extracted triples confirm the bill PROHIBITS discretionary review and REQUIRES ministerial approval/disapproval. The code section explicitly requires discretionary hearings, commission recommendations, and council discretionary decision-making.

4. This is a direct, structural contradiction. The bill mandates ministerial processing without discretion; the code mandates discretionary multi-stage review with commission and council discretion. These are mutually exclusive procedural frameworks.

5. The conflict is not interpretive—it is explicit and measurable: bill = ministerial/no discretion; code = discretionary/full discretion at multiple stages.

**Recommended Remediation:** Amend SEC_36.50.90 to establish a ministerial approval pathway for JADU permit applications that bypasses the discretionary authorization hearing, commission review, and council discretionary approval processes. Create a separate ministerial track that approves/disapproves JADU applications based solely on objective ministerial criteria without discretionary review, or explicitly exempt JADU applications from the discretionary precise plan authorization procedures in this section.

---

## Soft Conflicts (8 findings)

These represent indirect or conditional conflicts where the code may violate bill requirements depending on how provisions are applied.

### F-032: Section 5, subsection (b)(3) vs SEC_36.18.50.b and SEC_36.18.50.c (setback provisions)

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.18.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVCOZO_DIV6CORETECRZODIST_S36.18.50CRZODISPDEST)

**Analysis:**

1. The bill (SB543 Section 5) mandates that local agencies MUST permit ADUs with at least 800 square feet of interior livable space with four-foot side and rear yard setbacks, and prohibits establishing requirements that prevent this. It also sets minimum height allowances (16-25 feet depending on configuration).

2. The code section (SEC_36.18.50.b) references ADU compliance with 'Sections 36.12.60 through 36.12.120' but does not reproduce those standards in the provided text. However, the residential development standards in SEC_36.18.50.c establish: (a) Rear setback of 15 feet minimum (exceeds the 4-foot requirement); (b) Side setback of 15 feet minimum (exceeds the 4-foot requirement); (c) Maximum height of 45 feet to ridge/35 feet to wall plate for residential (exceeds bill minimums but within caps).

3. The pre-extracted triples confirm the bill prohibits establishing setback requirements that prevent 4-foot side/rear yard setbacks for ADUs with 800 sq ft.

4. The conflict is indirect but substantive: The code's 15-foot rear and side setback requirements for residential development in the CRA district would effectively prevent compliance with the bill's mandate to allow ADUs with 4-foot setbacks. This is not an explicit contradiction but a practical barrier—the code does not explicitly state ADUs are exempt from these setbacks, yet the referenced sections (36.12.60-36.12.120) are not provided. The setback standards appear to apply broadly to 'residential' development without carving out ADU exceptions.

5. The code creates a soft conflict because it establishes setback minimums that would block the bill-mandated ADU configuration, without explicitly addressing ADU setback exceptions.

**Recommended Remediation:** Amend SEC_36.18.50.b to explicitly state that ADUs are exempt from the 15-foot rear and side setback requirements in SEC_36.18.50.c, or confirm that Sections 36.12.60-36.12.120 (referenced for ADU compliance) contain provisions allowing 4-foot setbacks for ADUs with 800+ square feet. Alternatively, add explicit ADU setback standards (minimum 4 feet) to the code.

### F-033: Section 5 (GC §66321(b)(3)) vs SEC_36.10.35(e)(3)

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.10.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV3SIMIR1ZODIST_S36.10.35SUR1ZOCRPAWIREFRPUST)

**Analysis:**

1. The bill provision (GC §66321) prohibits local agencies from establishing minimum lot size limits that prevent ADU construction, and specifically mandates that ADUs with 800 sq ft interior livable space and 4-foot side/rear yard setbacks must be permitted to be constructed complying with all other local development standards.

2. The municipal code SEC_36.10.35 establishes detailed subdivision requirements for flag lots and lots without required street frontage. Critically, subsection (a) requires minimum lot size compliance with the applicable zoning district for flag lots with up to 4 buildable lots. Subsection (e)(3) establishes minimum setback requirements of 15 feet for first-story and 20 feet for second-story on certain rear lots—significantly exceeding the bill's 4-foot requirement.

3. The pre-extracted triples confirm prohibitions against minimum lot size limits and setback requirements that prevent ADU construction. The code's 15-20 foot setback requirements directly conflict with the bill's 4-foot side/rear yard setback mandate.

4. The conflict is not purely direct (hard conflict) because the code does not explicitly mention ADUs or state intent to block them. However, the practical effect is that the code's setback requirements (15-20 feet) create a barrier to compliance with the bill's 4-foot setback allowance. An ADU developer would face conflicting requirements: the bill permits 4-foot setbacks, but the code requires 15-20 feet for certain lot configurations.

5. The code creates a practical barrier rather than explicit prohibition. A developer cannot simultaneously comply with both the code's setback mandates and the bill's 4-foot setback permission for ADUs on flag lots or rear lots without required frontage.

**Recommended Remediation:** Amend SEC_36.10.35(e)(3) to explicitly exempt ADUs from the 15-20 foot setback requirements, or add language permitting ADUs to comply with the 4-foot side/rear yard setback standards mandated by Government Code §66321(b)(3), notwithstanding the subdivision setback requirements for non-ADU structures.

### F-034: Section 6 vs SEC_36.12.45

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.12.45.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV9REACUSST_S36.12.45MUMIOWPRLARE)

**Analysis:**

1. The bill provision (Section 6) mandates that local agencies shall MINISTERIALLY approve building permit applications for ADUs meeting specified criteria. Ministerial approval means approval based on objective standards without discretionary review or conditions beyond those explicitly authorized.

2. SEC_36.12.45 requires that multiple-family developments, townhouses, rowhouses, and small-lot single-family developments with HOAs must undergo a development review process (Section 36.44.45) and obtain HOA approval before submittal to the community development department. This applies to 'existing projects of the same type that are proposed for alteration.'

3. The pre-extracted triples show SEC_36.12.45 REQUIRES development_review_process_approval and homeowners_association_approval_before_submittal, which directly contradicts the ministerial (non-discretionary) approval mandate in the bill.

4. The conflict is not a direct numerical contradiction but rather procedural: The bill prohibits imposing requirements beyond those specified (Section 6(b)), while the code imposes an additional layer of discretionary review (development review process) and HOA approval that is not among the bill's authorized conditions.

5. The conflict is 'soft' rather than 'hard' because it depends on whether ADUs fall within the scope of 'small-lot, single-family developments' or 'multiple-family developments with HOAs' as defined in the code. If an ADU project triggers SEC_36.12.45's scope, the development review and HOA approval requirements would effectively block ministerial approval, creating a practical barrier even if not explicitly contradicting the bill's language.

**Recommended Remediation:** Amend SEC_36.12.45 to explicitly exempt ADU projects that qualify for ministerial approval under Government Code Section 66323 from the development review process and HOA approval requirements, or clarify that SEC_36.12.45 does not apply to ADU applications subject to state ministerial approval standards.

### F-035: Section 6 (Gov. Code § 66323) vs SEC_36.18.50.b

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.18.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTVCOZO_DIV6CORETECRZODIST_S36.18.50CRZODISPDEST)

**Analysis:**

1. The bill (Gov. Code § 66323) mandates that local agencies shall MINISTERIALLY APPROVE building permit applications for ADUs meeting specified criteria. Ministerial approval means approval without discretionary review or conditions beyond those explicitly authorized by statute.

2. The municipal code (SEC_36.18.50.b) states: 'Accessory dwelling units shall be permitted on residential sites and shall comply with the provisions of Sections 36.12.60 through 36.12.120.' This cross-reference delegates ADU standards to other code sections not provided here.

3. The code does not explicitly contradict the bill's ministerial approval mandate in the text provided. However, the code's reference to compliance with Sections 36.12.60-36.12.120 (not shown) creates uncertainty about whether those sections impose additional discretionary standards, design requirements, or conditions beyond what the bill authorizes.

4. The bill explicitly prohibits local agencies from imposing 'objective development or design standards not authorized by this section' (§66323(b)) and prohibits requiring 'nonconforming zoning condition correction' (§66323(c)). The code's silence on ministerial approval procedures and its delegation to unstated standards creates a practical barrier: without explicit ministerial approval language and clear alignment with bill-authorized standards, staff may apply discretionary review or impose unauthorized conditions.

5. The conflict is not direct/measurable (no numerical threshold contradiction), but the code's framework effectively blocks compliance because it does not affirmatively establish ministerial approval procedures or confirm that referenced sections (36.12.60-36.12.120) contain only bill-authorized standards.

**Recommended Remediation:** Amend SEC_36.18.50.b to explicitly state that ADUs meeting the criteria in Government Code § 66323(a)(1)-(4) shall be ministerially approved without discretionary conditions. Alternatively, audit Sections 36.12.60-36.12.120 to ensure they impose only standards authorized by § 66323 and do not require nonconforming use corrections or unauthorized design standards. Add explicit ministerial approval procedures and timelines consistent with state law.

### F-036: Section 7 (Government Code Section 66311.5) vs SEC_47.5

- **Confidence:** 0.85
- **Code Section Title:** SEC. 47.5.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH47IMFEPRPLAR_ARTIGEPR_S47.5PA)

**Analysis:**

1. The bill provision (Section 7) mandates that certain ADU/JADU fees are prohibited (impact fees under 750 sq ft) or must be calculated proportionately (fees exceeding 750 sq ft), and that utility connection fees/capacity charges are prohibited for ADUs described in Section 66323(a)(1). The bill creates categorical exemptions and proportionality requirements for ADU/JADU development.

2. The code section (SEC_47.5) establishes a general procedural requirement: all fees must be paid prior to building permit issuance, calculated at the current rate, with provisions for delayed payment contracts. The code does not distinguish between ADU/JADU fees and other development fees, nor does it reference the bill's exemptions or proportionality requirements.

3. The pre-extracted triples show no direct contradiction in language. SEC_47.5 does not explicitly require prohibited fees or reject proportional calculations. However, SEC_47.5 operates as a blanket procedural mandate without acknowledging the bill's categorical fee restrictions.

4. The conflict is indirect but practical: SEC_47.5 requires 'each fee' be paid prior to permit issuance without carving out the bill's prohibited fees. A developer building a qualifying ADU under 750 sq ft would face a procedural requirement to pay impact fees that the bill explicitly prohibits. The code does not create a hard contradiction in language but creates a practical barrier to compliance with the bill's substantive prohibitions.

5. The code's silence on ADU/JADU exemptions means it could be applied to require prohibited fees, creating a soft conflict where the procedural framework blocks substantive compliance with state law.

**Recommended Remediation:** Amend SEC_47.5 to add explicit carve-out: 'Notwithstanding subsection (a), fees prohibited or limited under California Government Code Section 66311.5 for ADU or JADU development shall not be required prior to building permit issuance, and proportional fees shall be calculated consistent with that section's requirements.' Alternatively, add reference to state law compliance: 'All fees shall be calculated and imposed consistent with applicable state law, including Government Code Section 66311.5 regarding ADU and JADU fees.'

### F-037: Section 7 (Government Code Section 66311.5) vs SEC_8.20.45

- **Confidence:** 0.85
- **Code Section Title:** SEC. 8.20.45.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH8BU_ARTIIGERE_DIV6MOBU_S8.20.45FE)

**Analysis:**

1. The bill provision (Section 7) mandates that local agencies SHALL NOT impose impact fees on ADUs ≤750 sq ft or JADUs ≤500 sq ft, and prohibits requiring new/separate utility connections and related fees for certain ADU/JADU types. It also requires that any fees imposed be proportionate to burden and not exceed reasonable service provision costs.

2. The code section (SEC_8.20.45) establishes a blanket requirement that all building permits, moving permits, and related fees must be paid before permit issuance. It references the city's 'adopted master fee schedule' for zoning permits, building permits, plan check fees, electrical/plumbing/mechanical fees, and moving fees. The code does not differentiate between standard residential construction and ADU/JADU construction.

3. The pre-extracted triples confirm the bill prohibits impact fees on small ADUs/JADUs and prohibits certain utility connection fees, while the code requires all applicable fees per the master fee schedule without ADU/JADU exemptions.

4. The conflict is indirect but practical: The code's blanket fee requirement, tied to an unspecified 'master fee schedule,' does not explicitly acknowledge or carve out the bill's ADU/JADU fee exemptions and proportionality requirements. A city applying SEC_8.20.45 without modifying its fee schedule to comply with Section 7 would effectively block ADU/JADU development by requiring prohibited fees.

5. The code does not directly contradict the bill's language but creates a procedural barrier: it mandates fee payment without acknowledging the bill's exemptions, making compliance dependent on whether the master fee schedule itself has been updated to reflect state law.

**Recommended Remediation:** Amend SEC_8.20.45 to explicitly exempt ADUs and JADUs meeting Section 66311.5 criteria from impact fees and utility connection fees, and require that any fees charged for ADU/JADU construction comply with proportionality and reasonable cost limitations in Section 7. Alternatively, ensure the city's master fee schedule is updated to reflect these state-mandated exemptions and caps, and reference that compliance in the code section.

### F-038: Section 10 (Government Code Section 66333.5) vs SEC_519

- **Confidence:** 0.85
- **Code Section Title:** Section 519.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTITHCH_ARTVTHCO_S519EFDAOR)

**Analysis:**

1. The bill provision (Section 10) mandates a multi-step administrative process with strict timelines: local agencies must submit JADU ordinances within 60 days of adoption, respond to department findings within 30 days, and face nullification if deadlines are missed. The bill creates a state-level oversight mechanism with specific procedural requirements tied to ordinance effectiveness.

2. The code section (SEC_519) establishes a blanket rule that ordinances become effective 30 days after adoption, with enumerated exceptions (elections, improvements, taxation, emergency, annexation, current expenses). JADU ordinances are not listed as an exception to the 30-day effective date requirement.

3. The pre-extracted triples confirm the bill requires submission within 60 days and response within 30 days, with nullification as a consequence of non-compliance. The code triples show no extracted obligations, indicating the code does not address state oversight requirements.

4. The conflict is indirect but practical: SEC_519 allows JADU ordinances to become effective after 30 days without exception, while Section 10 requires submission to the state within 60 days and creates a conditional nullification mechanism. A JADU ordinance could become effective under SEC_519 before the state department completes its review or before the local agency responds to findings, creating a procedural mismatch. The code does not explicitly prohibit state oversight, but it does not accommodate the state's conditional authority to void ordinances based on submission/response failures.

5. The conflict depends on interpretation of whether SEC_519's 30-day effective date applies to JADU ordinances subject to state oversight, and whether local effectiveness under SEC_519 is compatible with potential state nullification under Section 10(d).

**Recommended Remediation:** Add JADU ordinances as an exception to SEC_519's 30-day effective date rule, or clarify that JADU ordinances remain subject to state department review and potential nullification notwithstanding local effective date, or establish that JADU ordinance effectiveness is contingent on state department compliance review completion or local agency response to findings.

### F-039: Section 12 (Government Code Section 66335.5) vs SEC_27.16

- **Confidence:** 0.85
- **Code Section Title:** SEC. 27.16.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH27STSI_ARTIINGE_S27.16ENPRUNENPE)

**Analysis:**

1. The bill provision (Section 12) mandates that local agencies without a JADU ordinance MUST approve or disapprove JADU permit applications ministerially WITHOUT discretionary review.

2. SEC_27.16 establishes a discretionary permit process for encroachments on city-owned property. The Public Works Director has explicit discretionary authority to 'deny or withhold approval' based on subjective criteria (interference with public works, dangerous conditions, endangerment to public health/safety/convenience) and may impose 'such terms and conditions as the Public Works Director shall consider necessary.'

3. The pre-extracted triples confirm: (SB543_SEC12, PROHIBITS, discretionary_review) directly contradicts (SEC_27.16, REQUIRES, permit_from_public_works_director) where that director exercises discretion.

4. The conflict is not a direct numerical or explicit prohibition clash, but rather a procedural incompatibility. SEC_27.16 does not explicitly mention JADUs, but if a JADU permit application were processed under this encroachment permit framework, the discretionary review requirements would violate the bill's ministerial-only mandate.

5. The conflict is 'soft' because: (a) SEC_27.16 may not apply to JADUs at all (it addresses city-owned property encroachments, not necessarily residential units), creating ambiguity about scope; (b) the code doesn't explicitly block JADU ministerial approval—it just establishes a different discretionary process that would conflict if applied to JADUs; (c) practical compliance would require carving out JADU applications from SEC_27.16's discretionary framework or creating a separate ministerial JADU approval pathway.

**Recommended Remediation:** Add explicit exemption to SEC_27.16 stating: 'This Section shall not apply to Junior Accessory Dwelling Unit (JADU) permit applications, which shall be processed ministerially in accordance with Government Code Section 66335.' Alternatively, establish a separate ministerial approval process for JADU applications that complies with the state mandate.

---

## Ambiguous Findings (17 findings)

*Note: 5 findings in this category failed classification due to API errors and should be re-evaluated.*

### F-040: Section 3 vs SEC_26.74

- **Confidence:** 0.0
- **Code Section Title:** SEC. 26.74.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH26PUAM_ARTVINE_S26.74PERE)
- **Summary:** Classification failed: API error after all retries

**Recommended Remediation:** Manual review required

### F-041: Section 4 vs SEC_27.16

- **Confidence:** 0.0
- **Code Section Title:** SEC. 27.16.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH27STSI_ARTIINGE_S27.16ENPRUNENPE)
- **Summary:** Classification failed: API error after all retries

**Recommended Remediation:** Manual review required

### F-042: Section 4 vs SEC_37.10

- **Confidence:** 0.0
- **Code Section Title:** SEC. 37.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH37VISECO_S37.10PE)
- **Summary:** Classification failed: API error after all retries

**Recommended Remediation:** Manual review required

### F-043: Section 4 (Government Code Section 66320) vs SEC_36.54.05

- **Confidence:** 0.65
- **Code Section Title:** SEC. 36.54.05.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV14DEAG_S36.54.05PU)
- **Summary:** 1. The bill provision (Section 4/GC 66320) mandates that local agencies WITHOUT an ADU ordinance must approve or disapprove ADU permit applications ministerially, without discretionary review. 2. The code section (SEC_36.54.05) addresses development agreements generally, establishing procedures for...

**Recommended Remediation:** Add explicit language to SEC_36.54.05 clarifying that development agreements do not apply to ADU permit applications, which are subject exclusively to ministerial review requirements under Government Code Section 66320. Alternatively, amend to explicitly exempt ADU permits from discretionary review procedures.

### F-044: Section 4 (Gov. Code § 66320) vs SEC_8.16.35

- **Confidence:** 0.65
- **Code Section Title:** SEC. 8.16.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH8BU_ARTIIGERE_DIV4PEPRSMREROSOENSY_S8.16.35PEREINRE)
- **Summary:** 1. The bill provision (Gov. Code § 66320) mandates that local agencies WITHOUT an ADU ordinance must approve or disapprove ADU permit applications ministerially, without discretionary review. 2. The code section (SEC_8.16.35) addresses expedited review for small residential rooftop solar energy...

**Recommended Remediation:** Clarify whether SEC_8.16.35 applies to ADU applications. If it does: (1) Remove or restrict the discretionary denial authority in subsection (f) to align with ministerial review requirements, or (2) Confirm that the municipality has adopted a separate ADU ordinance per § 66314, which would exempt it from § 66320's ministerial approval mandate. If SEC_8.16.35 applies only to solar systems, no remediation is required as the provisions operate in separate regulatory domains.

### F-045: Section 7 (Government Code Section 66311.5) vs SEC_41.10

- **Confidence:** 0.72
- **Code Section Title:** SEC. 41.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH41PALADEFELITH_S41.10CODE)
- **Summary:** 1. The bill provision (Section 7) mandates specific fee structures for ADUs/JADUs: prohibits impact fees on units ≤750 sq ft (ADU) or ≤500 sq ft (JADU), requires proportionate charging for larger units, and restricts utility connection fees except under specific circumstances. 2. The code section...

**Recommended Remediation:** Clarify SEC_41.10 by explicitly stating whether the 5-year fee commitment requirement applies to ADU/JADU fees collected under Government Code Section 66311.5, or add a cross-reference confirming that ADU/JADU fees are subject to state law requirements in Section 7 rather than the municipal timeline.

### F-046: Section 7 (Government Code Section 66311.5) vs SEC_29.59

- **Confidence:** 0.65
- **Code Section Title:** SEC. 29.59.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH29TA_ARTIVCOTA_S29.59EX)
- **Summary:** 1. The bill provision (SB543 Section 7) mandates that local agencies cannot impose impact fees on ADUs ≤750 sq ft or JADUs ≤500 sq ft, and prohibits treating ADUs/JADUs as new residential uses for utility connection fees and capacity charges (with limited exceptions). It also requires proportionate...

**Recommended Remediation:** Add explicit ADU/JADU provisions to SEC_29.59 clarifying: (1) ADUs ≤750 sq ft and JADUs ≤500 sq ft are exempt from impact fees; (2) ADUs/JADUs are not considered new residential uses for utility connection fee and capacity charge purposes unless constructed with new single-family dwelling; (3) proportionate fee calculations apply to ADUs exceeding size thresholds; (4) cross-reference Government Code Section 66311.5 to ensure alignment with state requirements.

### F-047: Section 9 (Government Code Section 66311.7) vs SEC_36.13.50

- **Confidence:** 0.72
- **Code Section Title:** SEC. 36.13.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV11DUUROPHO_S36.13.50FIDE)
- **Summary:** 1. The bill provision (Section 9) mandates that local agencies SHALL NOT deny permits for unpermitted ADUs/JADUs constructed before January 1, 2020, except when corrections are necessary to comply with Health and Safety Code Section 17920.3 (substandard building standards). Denial is only permitted...

**Recommended Remediation:** Clarify whether SEC_36.13.50 applies to pre-2020 unpermitted ADUs/JADUs. If it does, explicitly limit denial grounds to Health and Safety Code Section 17920.3 substandard building findings only, and remove any broader 'public health and safety' language that could permit denials beyond that standard. Alternatively, add explicit carve-out stating SEC_36.13.50 does not apply to applications governed by Government Code Section 66311.7.

### F-048: Section 10 (Government Code Section 66333.5) vs PTIITHCO_CH35WASEOTMUSE_ARTIIIPRPESESESEDI_DIV5SECH

- **Confidence:** 0.45
- **Code Section Title:** DIVISION 5.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH35WASEOTMUSE_ARTIIIPRPESESESEDI_DIV5SECH)
- **Summary:** 1. The bill provision (Section 10) mandates a comprehensive regulatory framework for JADU ordinances, including: submission to the Department within 60 days, department review and findings, local agency response within 30 days, consideration of findings, amendment or resolution with findings, and...

**Recommended Remediation:** Provide the complete substantive text of Municipal Code Division 5, sections 35.35-35.35.3, to enable proper compliance analysis. Specifically, extract provisions addressing: (1) JADU ordinance submission requirements and timelines; (2) department notification and review procedures; (3) local agency response mechanisms; (4) amendment or resolution-with-findings options; and (5) consequences for non-compliance.

### F-049: Section 11 (Government Code Section 66335) vs SEC_37.10

- **Confidence:** 0.72
- **Code Section Title:** SEC. 37.10.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH37VISECO_S37.10PE)
- **Summary:** 1. The bill provision (Section 11) mandates that JADU permit applications be considered ministerially without discretionary review or hearing, with strict timelines (15 business days for completeness determination, 60 days for approval/denial), and prohibits local ordinances from being the basis...

**Recommended Remediation:** Clarify whether SEC_37.10 applies to JADU permits. If it does, either: (1) Exempt JADU permits from SEC_37.10's CEQA compliance requirement as a condition of permit completeness, or (2) Confirm that state-mandated CEQA review does not constitute prohibited 'discretionary review' under Section 11(a)(1), or (3) Establish that SEC_37.10 applies only to non-JADU franchise holder permits under Chapter 27.

### F-050: Section 11 vs SEC_8.16.35

- **Confidence:** 0.0
- **Code Section Title:** SEC. 8.16.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH8BU_ARTIIGERE_DIV4PEPRSMREROSOENSY_S8.16.35PEREINRE)
- **Summary:** Classification failed: API error after all retries

**Recommended Remediation:** Manual review required

### F-051: Section 12 (Gov. Code § 66335.5) vs SEC_28.4.20

- **Confidence:** 0.65
- **Code Section Title:** SEC. 28.4.20.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH28SU_ARTIIIPRPAMAURLOSPTEMA_DIV2URLOSP_S28.4.20PRREDEPRPAMAURLOSP)
- **Summary:** 1. The bill provision (Gov. Code § 66335.5) mandates that local agencies WITHOUT a JADU ordinance must approve or disapprove JADU permit applications ministerially, WITHOUT discretionary review. 2. The code section (SEC_28.4.20) addresses urban lot splits (preliminary parcel maps), not JADUs. It...

**Recommended Remediation:** Clarify in SEC_28.4.20 whether the discretionary 'specific adverse impact' denial standard applies to JADU permit applications. If the municipality lacks a JADU ordinance, either: (a) create a separate ministerial JADU approval process exempt from the adverse-impact standard, or (b) remove the discretionary adverse-impact exception from applications subject to § 66335.5's ministerial mandate.

### F-052: Section 12 vs SEC_36.46.90

- **Confidence:** 0.0
- **Code Section Title:** SEC. 36.46.90.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV5PLUNDEPE_S36.46.90HEAC)
- **Summary:** Classification failed: API error after all retries

**Recommended Remediation:** Manual review required

### F-053: Section 12 (Government Code Section 66335.5) vs SEC_36.50.20

- **Confidence:** 0.65
- **Code Section Title:** SEC. 36.50.20.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV9SPDEPE_S36.50.20HEAC)
- **Summary:** 1. The bill provision (Section 12/66335.5) mandates that local agencies WITHOUT a JADU ordinance must approve or disapprove JADU permit applications ministerially, WITHOUT discretionary review. 2. The code section (SEC_36.50.20) establishes requirements for special design permits, requiring review...

**Recommended Remediation:** Clarify in SEC_36.50.20 or in a separate JADU ordinance whether JADU permit applications are exempt from the special design permit review process and development review requirements, ensuring ministerial approval without discretionary review as mandated by state law.

### F-054: Section 12 (GC §66335.5) vs SEC_36.54.05

- **Confidence:** 0.65
- **Code Section Title:** SEC. 36.54.05.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTXVIZOORAD_DIV14DEAG_S36.54.05PU)
- **Summary:** 1. The bill provision (GC §66335.5) mandates that local agencies WITHOUT a JADU ordinance must approve or disapprove JADU permit applications ministerially, without discretionary review. 2. The code section (SEC_36.54.05) addresses development agreements generally—a distinct contractual mechanism...

**Recommended Remediation:** Add explicit language to SEC_36.54.05 clarifying that development agreement procedures do not apply to JADU permit applications, which remain subject to ministerial review under GC §66335.5. Alternatively, add a cross-reference confirming that JADU applications bypass discretionary development agreement review.

### F-055: Section 13 (Government Code Section 66339.5) vs PTIITHCO_CH35WASEOTMUSE_ARTIIIPRPESESESEDI_DIV5SECH (Division 5)

- **Confidence:** 0.45
- **Code Section Title:** DIVISION 5.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH35WASEOTMUSE_ARTIIIPRPESESESEDI_DIV5SECH)
- **Summary:** 1. The bill provision (Section 13) mandates that Government Code Section 66339.5 supersedes conflicting local ordinances, except where local agencies adopt less restrictive JADU creation requirements. 2. The municipal code section provided (Division 5) contains only procedural/editorial information...

**Recommended Remediation:** Provide the full substantive text of Municipal Code §§ 35.35-35.37 to enable proper conflict analysis. Compare actual JADU creation requirements in those sections against state law thresholds to determine compliance status.

### F-056: Section 13 vs SEC_24.18.15

- **Confidence:** 0.65
- **Code Section Title:** SEC. 24.18.15.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH24HAMA_ARTIXMI_S24.18.15COOTLA)
- **Summary:** 1. The bill provision (Section 13) mandates that the state article 'supersedes conflicting local ordinance' except where the local agency adopts less restrictive JADU creation requirements. 2. The code section (SEC_24.18.15) contains two provisions: (a) exempts storage facilities regulated by...

**Recommended Remediation:** Clarify SEC_24.18.15.b to explicitly state that the 'stricter prevails' rule applies only to conflicts between the municipal code and fire code, and does not override state preemption under Section 13(a). Alternatively, confirm that fire code requirements are subordinate to state JADU article mandates.

---

## Partial Compliance (8 findings)

Code sections that address some but not all requirements of the corresponding bill provision.

### F-057: Section 5 (Gov. Code § 66321) vs SEC_36.12.70

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.12.70.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.70FI)

**Analysis:**

1. The bill provision (Gov. Code § 66321) mandates specific prohibitions on local agency ordinances regarding ADU size, setbacks, lot coverage, FAR, open space, front setbacks, minimum lot size, and height limitations. It establishes detailed numerical thresholds (e.g., minimum 850 sq ft, maximum 16-25 feet height depending on context, 4-foot side/rear setbacks).

2. The code section (SEC_36.12.70) provides only a general statement that ADUs and JADUs are residential uses consistent with allowable density, general plan, and zoning designation for single-family and multi-family zones. It does not establish specific size, height, setback, or other dimensional requirements.

3. The pre-extracted triples show the bill contains 18 specific prohibitions on local agency actions (minimum/maximum square footage, zoning clearance, separate review, lot coverage, FAR, open space, front setback, minimum lot size, and multiple height limitations). The code contains only 6 general requirements about consistency with density, general plan, and zoning designation.

4. The conflict is not direct contradiction—the code does not explicitly violate any prohibition. Rather, the code is silent on the detailed requirements the bill mandates. The code does not establish the prohibited restrictions, but it also does not affirmatively implement the bill's specific size, height, and setback standards that local agencies must permit.

5. The code addresses the bill's concern (ADUs as residential uses in appropriate zones) but incompletely. It lacks implementing ordinances specifying the mandatory minimum heights (16-25 feet), maximum square footage (850-1,000 sq ft), setback allowances (4-foot side/rear), and prohibitions on restrictive zoning reviews that the bill requires the city to permit.

**Recommended Remediation:** The city should amend SEC_36.12.70 or add companion sections to affirmatively establish ADU development standards that comply with § 66321(b), including: (1) permitting ADUs with minimum 800 sq ft interior livable space and 4-foot side/rear setbacks; (2) establishing height limits of at least 16 feet for detached ADUs on single-family lots, 18 feet within half-mile of transit, and 25 feet (or local zoning height limit, whichever is lower) for attached ADUs; (3) prohibiting separate zoning review, zoning clearance, lot coverage, FAR, open space, front setback, and minimum lot size restrictions that would prevent such ADU construction; and (4) clarifying that efficiency units and multi-bedroom units up to 1,000 sq ft are permitted.

### F-058: Section 6 (Gov. Code § 66323) vs SEC_8.16.35

- **Confidence:** 0.85
- **Code Section Title:** SEC. 8.16.35.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH8BU_ARTIIGERE_DIV4PEPRSMREROSOENSY_S8.16.35PEREINRE)

**Analysis:**

1. The bill provision (Section 6, Gov. Code § 66323) mandates that local agencies shall MINISTERIALLY APPROVE building permit applications for ADUs/JADUs meeting specified criteria. Ministerial approval means approval without discretionary judgment, based solely on objective standards.

2. The municipal code section (SEC_8.16.35) addresses expedited review procedures for 'small residential rooftop energy systems' specifically. It requires approval within 3 business days if health/safety requirements are met, limits review to local/state/federal health and safety requirements, and restricts conditions to those mitigating specific adverse impacts.

3. The pre-extracted triples show the bill REQUIRES ministerial approval of ADU building permits, but the code section contains NO obligations extracted—because SEC_8.16.35 does not address ADUs at all. It addresses solar energy systems.

4. The conflict is indirect but substantive: SEC_8.16.35 establishes a framework for expedited ministerial-style approval (3 business days, limited discretion, objective standards) but applies only to solar systems, not ADUs. The code does not contain parallel ministerial approval procedures for ADU applications as mandated by the state bill.

5. The code addresses some procedural elements consistent with ministerial approval (completeness review, health/safety focus, limited conditions, appeal rights) but fails to explicitly extend these to ADU applications. The code is silent on ADU approval timelines and procedures, creating a gap between state mandate and local implementation.

**Recommended Remediation:** Add new section or amend SEC_8.16.35 to explicitly establish ministerial approval procedures for ADU/JADU building permit applications meeting state criteria, including: (1) mandatory approval timeline (e.g., 3 business days); (2) limitation of review to objective standards in Gov. Code § 66323; (3) prohibition on discretionary conditions beyond those authorized by state law; (4) completeness review procedures; (5) appeal mechanism. Alternatively, create separate SEC_8.16.36 (or similar) dedicated to ADU ministerial approval.

### F-059: Section 6 (Government Code Section 66323) vs SEC_36.12.70

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.12.70.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.70FI)

**Analysis:**

1. The bill provision (Section 6) mandates that local agencies SHALL ministerially approve building permit applications for ADUs/JADUs meeting specific criteria. It establishes detailed ministerial approval standards with specific dimensional limits, unit counts, and prohibits imposing additional objective standards not authorized by the section.

2. The code section (SEC_36.12.70) acknowledges ADUs/JADUs as residential uses consistent with density, general plan, and zoning—but only provides a general finding/declaration. It does not establish the ministerial approval procedures, specific dimensional standards, or unit count limitations mandated by the bill.

3. The pre-extracted triples show the code requires consistency with allowable density, general plan, and zoning designation, and defines ADUs/JADUs as residential uses. However, the bill's triples show it requires ministerial approval of building permit applications—a procedural mandate absent from the code.

4. The conflict is not direct contradiction but rather incompleteness. The code does not contradict the bill's requirements; rather, it fails to implement the bill's core mandate: ministerial approval standards with specific technical criteria (setbacks, floor area limits, unit counts, etc.).

5. The code addresses the bill's concern that ADUs are consistent with zoning and density, but does not operationalize the ministerial approval process or adopt the specific standards (e.g., 150 sq ft expansion limits, 4-foot setbacks, 800 sq ft floor area caps, unit count thresholds) that the bill requires local agencies to apply.

**Recommended Remediation:** The municipal code must be amended to: (1) establish ministerial approval procedures for ADU/JADU building permits; (2) adopt the specific dimensional and unit count standards from Section 6 (e.g., 150 sq ft expansion limits, 4-foot setbacks, 800 sq ft livable space caps, unit count limits per dwelling type); (3) prohibit imposition of additional objective standards beyond those authorized by Section 6; and (4) incorporate the fire sprinkler and wastewater testing provisions from Section 6(d)-(f).

### F-060: Section 6 (Government Code §66323) vs SEC_36.06.50(a)

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.06.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIIIGERESPPREXIN_DIV2ALLAUSPERE_S36.06.50EXZOPERE)

**Analysis:**

1. The bill (GC §66323) mandates that local agencies shall MINISTERIALLY APPROVE building permit applications for ADUs and JADUs meeting specified criteria. Ministerial approval means approval without discretionary review or conditions beyond those explicitly authorized by the statute.

2. The municipal code (SEC_36.06.50(a)) exempts ADUs and JADUs from zoning permit requirements and directs compliance with design standards in SEC_36.12.60 through SEC_36.12.120. However, the code does not explicitly establish a ministerial approval process or prohibit discretionary review.

3. The pre-extracted triples show the bill REQUIRES ministerial approval, but the code obligations are not extracted, suggesting the code does not affirmatively establish ministerial approval procedures.

4. The conflict is partially direct: The bill mandates ministerial (non-discretionary) approval for qualifying ADUs/JADUs. The code exempts these from zoning permits but references compliance with design standards (SEC_36.12.60-120) without clarifying whether those standards are objective/ministerial or subjective/discretionary. The code does not explicitly authorize the discretionary review that would violate the bill, but it also does not affirmatively implement the ministerial approval mandate.

5. The code addresses ADU/JADU permitting but fails to: (a) explicitly establish ministerial approval procedures for qualifying units; (b) confirm that referenced design standards (SEC_36.12.60-120) are objective standards only; (c) prohibit imposition of additional discretionary conditions beyond those authorized by GC §66323; (d) address the bill's prohibition on nonconforming zoning corrections as permit conditions (GC §66323(c)).

**Recommended Remediation:** Amend SEC_36.06.50(a) to explicitly state: (1) ADUs and JADUs meeting GC §66323 criteria shall receive ministerial approval without discretionary conditions; (2) design standards in SEC_36.12.60-120 shall be applied only as objective standards; (3) no nonconforming zoning corrections shall be required as permit conditions; (4) no additional development or design standards beyond those in GC §66323 shall be imposed on qualifying units.

### F-061: Section 9 (Government Code Section 66311.7) vs SEC_36.12.70

- **Confidence:** 0.75
- **Code Section Title:** SEC. 36.12.70.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.70FI)

**Analysis:**

1. The bill provision (Section 9) mandates that local agencies SHALL NOT deny permits for unpermitted ADUs/JADUs constructed before January 1, 2020, except in specific circumstances (Health and Safety Code Section 17920.3 violations). It also requires local agencies to: inform the public via permit checklists and websites, provide health/safety recommendations without penalty, and approve necessary corrective permits.

2. The code section (SEC_36.12.70) establishes that ADUs and JADUs are residential uses consistent with allowable density, general plan, and zoning designations for single-family and multi-family zones. It references Government Code § 65852.2 compliance.

3. The pre-extracted triples show the bill imposes 15 specific obligations (permit approval restrictions, fee prohibitions, inspection/recommendation requirements, penalty prohibitions). The code section imposes 10 obligations focused on consistency with density, general plan, and zoning.

4. There is no direct contradiction between the provisions. The code's consistency requirements do not explicitly conflict with the bill's mandate to approve unpermitted pre-2020 units. However, the code section is silent on the bill's core requirements: (a) the prohibition on denying permits for unpermitted pre-2020 units, (b) fee exemptions, (c) inspection and recommendation procedures, (d) public notification requirements, and (e) non-penalty provisions.

5. The code addresses ADU/JADU zoning and density consistency but does not implement the specific procedural and substantive requirements of Section 9 regarding unpermitted pre-2020 units. The code is not incompatible but is incomplete.

**Recommended Remediation:** The municipal code should be amended to add provisions implementing Section 9 requirements: (1) explicit prohibition on denying permits for unpermitted ADUs/JADUs constructed before January 1, 2020 (except Health and Safety Code § 17920.3 violations); (2) fee exemption provisions for impact fees, connection charges, and capacity charges; (3) inspection and recommendation procedures without penalty; (4) public notification requirements via permit checklists and website; (5) approval of corrective permits. Alternatively, cross-reference Government Code § 66311.7 directly to incorporate its requirements by reference.

### F-062: Section 9 (Government Code Section 66311.7) vs SEC_36.12.60

- **Confidence:** 0.75
- **Code Section Title:** SEC. 36.12.60.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.60ACDWUNJUACDWUN)

**Analysis:**

1. The bill provision (Section 9) mandates specific substantive requirements: (a) local agencies must NOT deny permits for unpermitted ADUs/JADUs constructed before Jan 1, 2020 based on building standard violations or noncompliance with ADU articles/local ordinances; (b) agencies MUST provide public information via checklists and websites about Health and Safety Code Section 17920.3; (c) agencies MUST waive impact fees and connection/capacity charges except for utility infrastructure; (d) agencies MUST inspect and provide recommendations without penalizing applicants, and MUST approve permits correcting noncompliance.

2. The code section (SEC_36.12.60) is a framework provision stating only that standards for ADUs/JADUs are established in conformance with City Code and applicable state laws. It does not substantively address any of the specific bill requirements.

3. The pre-extracted triples show 15 specific bill obligations but only 4 code obligations, all of which are general conformance statements rather than substantive implementations.

4. The conflict is not direct/hard because the code does not explicitly contradict the bill—it simply does not implement the bill's specific mandates. The code's reference to 'conformance with applicable state laws' suggests intent to comply, but the code section itself contains no substantive provisions addressing: (a) permit denial prohibitions for pre-2020 unpermitted units; (b) public information requirements; (c) fee waivers; (d) inspection and approval procedures; (e) non-penalization requirements.

5. The code addresses the bill's concern (ADU/JADU regulation) but incompletely—it establishes that standards exist and must conform to state law, but does not operationalize the specific substantive requirements mandated by Section 9.

**Recommended Remediation:** SEC_36.12.60 must be expanded to include substantive provisions implementing Section 9 requirements: (1) explicit prohibition on denying permits for pre-2020 unpermitted ADUs/JADUs except for Health and Safety Code Section 17920.3 violations; (2) mandatory public disclosure via permit checklists and website; (3) fee waiver provisions; (4) inspection procedures with non-penalization and mandatory approval of corrective permits; (5) reference to confidential third-party inspection option.

### F-063: Section 9 (Government Code Section 66311.7) vs SEC_36.06.50(a)

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.06.50.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIIIGERESPPREXIN_DIV2ALLAUSPERE_S36.06.50EXZOPERE)

**Analysis:**

1. The bill provision (Section 9) mandates that local agencies SHALL NOT deny permits for unpermitted ADUs/JADUs constructed before January 1, 2020, except in specific circumstances (Health and Safety Code Section 17920.3 violations). It also requires local agencies to approve necessary permits to correct noncompliance and prohibits penalizing applicants.

2. The municipal code section (SEC_36.06.50) exempts ADUs and JADUs from zoning permit requirements and references compliance with Sections 36.12.60 through 36.12.120. However, the code does not explicitly address the state bill's mandate regarding unpermitted units constructed before January 1, 2020, nor does it establish the permitting pathway, inspection procedures, or fee prohibitions that the bill requires.

3. The pre-extracted triples show the bill PROHIBITS denial of permits for pre-2020 unpermitted ADUs/JADUs (except Health and Safety Code 17920.3 violations), REQUIRES inspector recommendations, PROHIBITS penalization, and REQUIRES approval of corrective permits. The code section does not address these specific obligations.

4. The conflict is not direct/hard because the code does not explicitly contradict the bill—it simply does not implement the bill's requirements. The code's exemption of ADUs from zoning permits is consistent with the bill's intent, but the code lacks the specific procedural framework the bill mandates (permit checklists, third-party inspection information, fee prohibitions, inspection and approval procedures for pre-2020 unpermitted units).

5. The code addresses ADU permitting generally but does not incorporate the state bill's specific provisions for previously unpermitted units, public notification requirements, fee prohibitions, or the mandatory inspection-and-approval process.

**Recommended Remediation:** The municipal code should be amended to: (1) explicitly incorporate the state bill's provisions regarding unpermitted ADUs/JADUs constructed before January 1, 2020; (2) establish a permitting pathway that does not deny permits based on pre-2020 building standard violations or noncompliance with local ADU ordinances (except Health and Safety Code 17920.3); (3) require permit checklists and website information per Section 9(d); (4) prohibit impact fees, connection charges, and capacity charges per Section 9(e); (5) establish mandatory inspection and approval procedures per Section 9(f); and (6) clarify that applicants will not be penalized for noncompliance found during inspection.

### F-064: Section 10 (Government Code § 66333.5) vs SEC_36.12.70

- **Confidence:** 0.85
- **Code Section Title:** SEC. 36.12.70.
- **Municipal Code Link:** [View](https://library.municode.com/CA/Mountain_View/codes/Code_of_Ordinances?nodeId=PTIITHCO_CH36ZO_ARTIVREZO_DIV10ACDWUN_S36.12.70FI)

**Analysis:**

1. The bill provision (Section 10) mandates that local agencies adopt a JADU ordinance compliant with Government Code § 66333.5, establishing procedural requirements for submission, department review, local agency response, and substantive standards for JADU approval. The bill creates a comprehensive regulatory framework with specific timelines and enforcement mechanisms.

2. The code section (SEC_36.12.70) addresses only the substantive consistency requirements for ADUs and JADUs—requiring they be consistent with allowable density, general plan, and zoning designation for single-family and multi-family zones. It defines these units as residential uses.

3. The pre-extracted triples show the bill requires: submission deadlines (60 days), response procedures (30 days), department oversight, consideration of findings, and application of article standards. The code triples show only substantive consistency requirements and zone applicability.

4. The conflict is not direct/hard because the code does not explicitly contradict any bill requirement. Rather, the code is incomplete—it addresses only one dimension (substantive consistency standards) of the bill's multi-faceted mandate.

5. The code satisfies the substantive requirement that JADUs be consistent with density, general plan, and zoning (addressing the bill's requirement to 'apply standards established in this article'). However, the code entirely omits the procedural framework: no submission requirement to the Department of Housing and Community Development, no timeline provisions, no department review process, no response procedures, and no enforcement mechanisms (null and void provision).

The code is partially compliant because it establishes substantive standards but lacks the procedural infrastructure the bill mandates.

**Recommended Remediation:** The municipal code must be amended to include: (1) a requirement that the JADU ordinance be submitted to the Department of Housing and Community Development within 60 days of adoption; (2) procedures for responding to department findings within 30 days; (3) provisions allowing the city to either amend the ordinance or adopt a resolution with findings explaining compliance; (4) acknowledgment that failure to submit or respond renders the ordinance null and void; and (5) a requirement to apply the article's standards for JADU approval if the ordinance becomes void. SEC_36.12.70 should be expanded or supplemented with a new section establishing these procedural requirements.

---

## Full Compliance (56 findings)

Code sections determined to be compatible with the corresponding bill provision. Listed in summary form.

| ID | Bill Provision | Code Section | Confidence |
|---|---|---|---|
| F-065 | Section 3 | SEC_28.12.20 | 0.95 |
| F-066 | Section 3 (Government Code Section 66317) | SEC_8.14.15 | 0.95 |
| F-067 | Section 3 (Government Code Section 66317) | SEC_36.06.50(a) | 0.95 |
| F-068 | Section 4 (Gov. Code § 66320) | SEC_28.4.20 | 0.95 |
| F-069 | Section 4 (Gov. Code § 66320) | SEC_36.12.100 | 0.95 |
| F-070 | Section 4 (Government Code 66320) | SEC_28.19.20 | 0.95 |
| F-071 | Section 4 | SEC_28.13.10 | 0.95 |
| F-072 | Section 4 (Gov. Code § 66320) | SEC_8.14.15 | 0.95 |
| F-073 | Section 5 (Gov. Code § 66321) | SEC_36.13.45 | 0.95 |
| F-074 | Section 5 (Gov. Code § 66321) | SEC_36.12.100 | 0.95 |
| F-075 | Section 5 (Government Code Section 66321) | SEC_36.32.80 | 0.95 |
| F-076 | Section 5 (Gov. Code § 66321) | SEC_36.12.75 | 0.95 |
| F-077 | Section 6 (Government Code Section 66323) | SEC_36.40.05 | 0.95 |
| F-078 | Section 6 (Government Code 66323) | SEC_8.18.05 | 0.95 |
| F-079 | Section 6 (Government Code Section 66323) | SEC_28.13.30 | 0.95 |
| F-080 | Section 6 (Government Code Section 66323) | SEC_41.12 | 0.95 |
| F-081 | Section 6 (Government Code Section 66323) | SEC_36.12.100 | 0.95 |
| F-082 | Section 7 (Government Code 66311.5) | SEC_36.40.05 | 0.95 |
| F-083 | Section 7 (Government Code Section 66311.5) | SEC_41.3 | 0.95 |
| F-084 | Section 7 (Government Code Section 66311.5) | SEC_36.12.100 | 0.95 |
| F-085 | Section 7 | SEC_36.12.75 | 0.95 |
| F-086 | Section 7 (Government Code Section 66311.5) | SEC_41.12 | 0.95 |
| F-087 | Section 7 (Government Code § 66311.5) | SEC_36.12.70 | 0.95 |
| F-088 | Section 9 (Government Code 66311.7) | SEC_36.40.05 | 0.95 |
| F-089 | Section 9 (Government Code Section 66311.7) | SEC_8.100.30 | 0.92 |
| F-090 | Section 9 (Government Code Section 66311.7) | SEC_36.13.45 | 0.95 |
| F-091 | Section 9 (Government Code 66311.7) | SEC_8.56.10 (2025 California Historical Building Code amendments) | 0.95 |
| F-092 | Section 9 (Government Code Section 66311.7) | SEC_28.4.20 | 0.95 |
| F-093 | Section 9 | SEC_8.28.65 | 0.95 |
| F-094 | Section 10 (Gov. Code § 66333.5) | SEC_36.13.50 | 0.95 |
| F-095 | Section 10 | SEC_36.58.10 | 0.95 |
| F-096 | Section 10 (Government Code Section 66333.5) | SEC_8.28.15 | 0.95 |
| F-097 | Section 10 | SEC_523 | 0.95 |
| F-098 | Section 10 | SEC_702 | 0.95 |
| F-099 | Section 10 (Government Code Section 66333.5) | SEC_105 | 0.95 |
| F-100 | Section 10 (Government Code Section 66333.5) | SEC_8.56.10 (Mountain View Municipal Code) | 0.95 |
| F-101 | Section 10 | SEC_602 | 0.95 |
| F-102 | Section 10 (Government Code Section 66333.5) | SEC_1112 | 0.95 |
| F-103 | Section 11 | SEC_26.74 | 0.95 |
| F-104 | Section 11 (GC §66335) | SEC_19.109.1 | 0.95 |
| F-105 | Section 11 (Government Code Section 66335) | SEC_8.14.15 | 0.95 |
| F-106 | Section 11 (Government Code Section 66335) | SEC_9.33 | 0.95 |
| F-107 | Section 12 (Gov. Code § 66335.5) | SEC_28.19.20 | 0.95 |
| F-108 | Section 12 (GC §66335.5) | SEC_9.25 | 0.95 |
| F-109 | Section 12 (Gov. Code § 66335.5) | SEC_28.13.10 | 0.95 |
| F-110 | Section 12 (Government Code 66335.5) | SEC_36.48.70 | 0.95 |
| F-111 | Section 13 (Government Code Section 66339.5 - Preemption) | SEC_1.35 (Claims Against City) | 0.95 |
| F-112 | Section 13 (Gov. Code § 66339.5) | SEC_36.13.60 | 0.95 |
| F-113 | Section 13 (Government Code Section 66339.5) | SEC_36.58.10 | 0.95 |
| F-114 | Section 13 | SEC_2.180 | 0.95 |
| F-115 | Section 13 (Government Code Section 66339.5 Preemption) | SEC_36.48.70 | 0.95 |
| F-116 | Section 13 (Gov. Code § 66339.5) | SEC_19.121 | 0.95 |
| F-117 | Section 13 | SEC_41.2 | 0.95 |
| F-118 | Section 13 (Government Code Section 66339.5 Preemption) | SEC_8.56.10 (Historical Building Code Definitions) | 0.95 |
| F-119 | Section 13 | SEC_17.194 | 0.95 |
| F-120 | Section 13 | SEC_17.188 | 0.95 |

---

## Methodology

This report was generated by an automated 8-stage pipeline:

1. **Parse** — Extract structured sections from SB 543 bill text and Mountain View municipal code (XLSX)
2. **Extract Triples** — LLM-based extraction of legal relation triples (subject, relation, object) using Claude Haiku 4.5
3. **Build Knowledge Graph** — Construct a knowledge graph from extracted triples with concept normalization
4. **Hybrid Retrieval** — BM25 + dense semantic + KG-path retrieval to find potentially conflicting (bill, code) pairs
5. **Cross-Encoder Reranking** — Rerank candidate pairs using cross-encoder relevance scoring
6. **Conflict Pre-Detection** — Structural conflict detection using KG patterns (opposing relations, threshold violations)
7. **NLI Classification** — Natural Language Inference via LLM to classify each pair into 5 categories
8. **Report Generation** — Structured compliance report with reasoning and remediation suggestions

### Pipeline Statistics

- **Bill triples extracted:** 148 (from 10 bill sections)
- **Code triples extracted:** 8,384 (from 1,082 code sections)
- **Knowledge graph:** 9,048 nodes, 8,408 edges
- **Candidate pairs evaluated:** 120

### Limitations

- 5 of 17 ambiguous findings failed classification due to API errors and should be re-evaluated
- NLI classification confidence scores are model-generated and not calibrated against human judgments
- The pipeline evaluates text-level conflict; it does not account for judicial interpretation or administrative guidance
- Code sections matched via retrieval may not be the most relevant — some conflicts could be missed if retrieval failed to surface them
