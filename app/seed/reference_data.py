"""
Fixed vocabularies used by the seeder to keep generated cases plausible
without needing a real UCM/BIU/PECOS feed. Nothing here is real CMS
guidance -- it's just enough domain-shaped vocabulary for a portfolio demo.
"""

SPECIALTIES = [
    "Home Health Agency",
    "Durable Medical Equipment Supplier",
    "Clinical Laboratory",
    "Internal Medicine",
    "Physical Therapy",
    "Behavioral Health Clinic",
    "Ambulance Transport",
    "Pain Management",
    "Hospice",
    "Diagnostic Imaging Center",
]

SCHEME_TYPES = [
    "Billing for services not rendered",
    "Upcoding of evaluation and management levels",
    "Kickbacks for patient referrals",
    "Medically unnecessary DME billing",
    "Phantom billing using stolen beneficiary identifiers",
    "Unbundling of laboratory panel codes",
    "Falsified certificates of medical necessity",
    "Billing for services after provider's death or license revocation",
]

PROVIDER_TYPES = [
    "Individual Practitioner",
    "Group Practice",
    "Home Health Agency",
    "DME Supplier",
    "Independent Diagnostic Testing Facility",
    "Ambulance Supplier",
]

PROGRAMS = ["Medicare", "Medicaid", "Medicare-Medicaid Dual"]

EVIDENCE_DESCRIPTIONS = {
    "CLAIMS_DATA": [
        "Aberrant billing pattern report showing volume 8x specialty peer average",
        "Claims history showing services billed on dates of documented facility closure",
        "Geographic outlier report: claims billed from beneficiary addresses outside service area",
    ],
    "MEDICAL_RECORDS": [
        "Medical records requested but not produced within 30-day deadline",
        "Chart review found no documentation supporting billed service level",
        "Records show conflicting treating-physician signatures across visit dates",
    ],
    "SITE_VISIT_REPORT": [
        "Unannounced site visit found practice location vacant",
        "Site visit confirmed no clinical staff present during business hours",
        "Site visit photos show non-functioning or absent billed equipment",
    ],
    "INTERVIEW_TRANSCRIPT": [
        "Beneficiary interview: denies ever receiving billed services",
        "Former employee interview describes routine upcoding directive from ownership",
        "Referring physician interview: denies any referral relationship with provider",
    ],
    "DATA_ANALYSIS": [
        "Fraud analytics model flagged provider in top 1% for billing anomaly score",
        "Comparative billing report shows 15 standard deviations above peer group",
        "Network analysis links provider NPI to two previously revoked entities",
    ],
}

COMPLAINT_DESCRIPTIONS = [
    "Beneficiary reports never having met or been treated by this provider",
    "Whistleblower (former billing staff) alleges systemic upcoding",
    "Hotline tip alleges kickback arrangement with local clinic",
    "State Medicaid Fraud Control Unit referral for coordinated investigation",
    "Data analytics contractor flagged statistical billing outlier",
    "Competitor provider reports suspected identity theft of beneficiary numbers",
]
