"""Fictional patient journey traces for the interactive AI-Native Trace Viewer on index.html.

All cases are strictly fictional ("虚构病例 / Fictional case") and follow NEXA clinical boundaries.
"""

TRACE_CASES = [
    {
        "id": "uae-oncology",
        "tab": "Case 01 · UAE Oncology · 肿瘤第二意见",
        "badge": "虚构病例 · Fictional Case",
        "prompt": "52-year-old patient from UAE with newly diagnosed colon adenocarcinoma wants a second opinion in Shanghai (21-day stay).",
        "steps": [
            {
                "stage": "02 · ASSESS",
                "skill": "needs-assessment",
                "title": "Triage & Intake Profile · 初步需求评估",
                "mcp": None,
                "ms": 310,
                "input": {
                    "nationality": "United Arab Emirates",
                    "direction": "oncology",
                    "red_flags": "none reported (stable outpatient)",
                    "goal": "second opinion & treatment plan review",
                },
                "output": {
                    "status": "suitable_to_proceed",
                    "direction": "oncology",
                    "required_next": ["second-opinion-prep", "compliance-check"],
                    "privacy_note": "Remind coordinator to redact passport number & full name before sharing.",
                },
                "guardrail": "No diagnosis made · Emergency red-flag screen passed · Consent check queued",
            },
            {
                "stage": "02 · ASSESS",
                "skill": "second-opinion-prep",
                "title": "Clinical Dossier & Doctor Questions · 病历与提问清单",
                "mcp": None,
                "ms": 480,
                "input": {
                    "records": ["Pathology biopsy PDF", "CT chest/abdomen/pelvis", "CEA lab panel"],
                    "missing_check": True,
                },
                "output": {
                    "dossier_ready": ["Bilingual timeline (EN/ZH)", "DICOM imaging checklist", "Pathology block confirmation"],
                    "missing_items": ["Molecular markers (RAS/BRAF/MSI) — ask home oncologist"],
                    "questions_for_doctor": 6,
                },
                "guardrail": "Organizes records & questions only · Does not recommend chemo or surgery",
            },
            {
                "stage": "03 · MATCH",
                "skill": "credential-verification",
                "title": "Sourced Hospital & Verification Channels · 医院与官方核验",
                "mcp": "credential_lookup",
                "ms": 94,
                "input": {"tool": "credential_lookup", "arguments": {"name": "复旦大学附属肿瘤医院"}},
                "output": {
                    "matched": "复旦大学附属肿瘤医院 (Fudan University Shanghai Cancer Center)",
                    "source": "Fudan 2023 Specialty Reputation Ranking · Oncology #2",
                    "verified_on": "2026-12-04",
                    "official_verify": "NHC Physician Registry + NHC Medical Institution Lookup",
                },
                "guardrail": "100% sourced from verified dataset · Ranking is reference only, not endorsement",
            },
            {
                "stage": "04 · TRAVEL",
                "skill": "visa-entry-policy",
                "title": "Live Visa & Entry Risk Check · 签证与入境核查",
                "mcp": "visa_entry_options",
                "ms": 82,
                "input": {
                    "tool": "visa_entry_options",
                    "arguments": {"nationality": "United Arab Emirates", "stay_days": 21, "purpose": "medical"},
                },
                "output": {
                    "route": "Mutual Visa Exemption (ordinary passport, in_force_since 2018-01-16)",
                    "medical_risk": "Confirm with Chinese Embassy whether planned hospital care or extended stay requires a visa/residence formality.",
                    "as_of": "2026-12-04",
                },
                "guardrail": "Deterministic MCP lookup · Official MFA source cited · No guessing",
            },
            {
                "stage": "04 · TRAVEL",
                "skill": "china-payment-readiness",
                "title": "Overseas Card & Hospital Payment Prep · 来华支付准备",
                "mcp": None,
                "ms": 260,
                "input": {"cards": ["UAE Visa/Mastercard"], "mainland_sim": False},
                "output": {
                    "checklist": [
                        "Bind international card to Alipay & WeChat Pay before flight",
                        "Verify single-transaction limit & hospital international dept POS acceptance",
                        "Prepare written itemized receipt request for insurer reimbursement",
                    ]
                },
                "guardrail": "Practical logistics only · No unpublished hospital pricing",
            },
            {
                "stage": "05 · RECOVER",
                "skill": "return-followup-handover",
                "title": "Return-Home Physician Handover Pack · 回国随访交接",
                "mcp": None,
                "ms": 340,
                "input": {"destination": "Dubai oncologist", "language": "EN + ZH"},
                "output": {
                    "deliverables": [
                        "Bilingual consultation summary & medication list (INN generic names)",
                        "Follow-up lab/imaging timeline",
                        "Standard NEXA medical disclaimer attached",
                    ]
                },
                "guardrail": "Supports continuity of care · Final clinical decisions remain with licensed physicians",
            },
        ],
    },
    {
        "id": "france-ortho",
        "tab": "Case 02 · France Orthopedics · 案例 02 骨科报价",
        "badge": "虚构病例 · Fictional Case",
        "prompt": "64-year-old patient from France planning knee replacement in Shanghai on 2026-12-10 for 28 days, comparing two written hospital quotes.",
        "steps": [
            {
                "stage": "02 · ASSESS",
                "skill": "needs-assessment",
                "title": "Elective Orthopedics Intake · 骨科需求评估",
                "mcp": None,
                "ms": 290,
                "input": {"nationality": "France", "direction": "orthopedics", "stay_days": 28},
                "output": {
                    "status": "suitable_to_proceed",
                    "direction": "orthopedics",
                    "key_checks": ["Written quote scope & currency alignment", "Medical-purpose visa requirement & 30-day buffer", "Post-op flight fitness"],
                },
                "guardrail": "Non-urgent elective screening · No surgical recommendation",
            },
            {
                "stage": "03 · MATCH",
                "skill": "cost-estimate",
                "title": "Line-by-Line Quote Audit · 逐项报价核对",
                "mcp": "compare_quotes",
                "ms": 76,
                "input": {
                    "tool": "compare_quotes",
                    "arguments": {
                        "direction": "orthopedics",
                        "quotes": ["Hospital A (CNY, 4 items)", "Hospital B (USD, 6 items)"],
                    },
                },
                "output": {
                    "flags": [
                        "Mixed currencies detected (CNY vs USD) — request FX basis before comparing totals",
                        "Hospital A missing: prosthesis/implant specification, post-op physiotherapy",
                        "Hospital B unpriced: ICU/complication contingency",
                    ],
                    "prices_invented": 0,
                },
                "guardrail": "Deterministic calculation only · Exposes hidden omissions without inventing prices",
            },
            {
                "stage": "04 · TRAVEL",
                "skill": "visa-entry-policy",
                "title": "Medical Purpose & Stay-Buffer Check · 签证边界核查",
                "mcp": "visa_entry_options",
                "ms": 88,
                "input": {
                    "tool": "visa_entry_options",
                    "arguments": {"nationality": "France", "stay_days": 28, "entry_date": "2026-12-10", "purpose": "medical"},
                },
                "output": {
                    "route": "Unilateral 30-day visa-free (extended until 2028-12-31 per MFA 2026-12-01 notice)",
                    "risks": [
                        "Published unilateral visa-free purposes do NOT explicitly list medical treatment",
                        "28-day surgical trip leaves only 2 days of buffer under a 30-day limit — post-op recovery delay would exceed stay limit",
                    ],
                    "recommendation": "Apply for a formal visa in advance · Verified as_of 2026-12-04",
                },
                "guardrail": "Catches medical-purpose & stay-buffer risks automatically · Official MFA source cited",
            },
            {
                "stage": "05 · RECOVER",
                "skill": "post-op-recovery-itinerary",
                "title": "Post-Op Mobility & Flight Questions · 术后康复与乘机清单",
                "mcp": None,
                "ms": 315,
                "input": {"procedure": "knee arthroplasty", "flight_duration": "12h long-haul"},
                "output": {
                    "questions_for_surgeon": [
                        "Minimum days before long-haul flight clearance & DVT prophylaxis plan",
                        "Wheelchair / airport assistance documentation",
                        "Red-flag symptoms requiring immediate local evaluation before departure",
                    ]
                },
                "guardrail": "Prepares surgeon checklist only · Surgeon determines fit-to-fly date",
            },
        ],
    },
]
