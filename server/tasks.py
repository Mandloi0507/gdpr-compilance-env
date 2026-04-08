"""
Legal document tasks and ground truth for GDPR Compliance Auditor.

Three realistic legal documents with escalating difficulty:
- task_easy:   Privacy Policy — 1 violation  (missing data retention)
- task_medium: Terms of Service — 3 violations (consent, 3rd parties, portability)
- task_hard:   EU-US Data Transfer Agreement — 4 violations (SCCs, TIA, Article 44, sub-processors)
"""

# ---------------------------------------------------------------------------
# TASK 1 — Easy: Startup privacy policy missing data retention info
# Violation: Article 13(2)(a) — no retention period specified.
# ---------------------------------------------------------------------------
TASK_EASY = {
    "id": "task_easy",
    "difficulty": "easy",
    "document_type": "Privacy Policy",
    "jurisdiction": "EU",
    "num_violations_hint": 1,
    "task_description": (
        "You are a GDPR compliance auditor. Read the privacy policy below and "
        "identify any GDPR violations. For each violation: name it clearly, "
        "cite the exact GDPR article it violates, explain why it is a violation, "
        "and suggest a specific fix."
    ),
    "document_text": """
PRIVACY POLICY -- NovaSpark Technologies Ltd.
Last updated: January 2024

1. WHO WE ARE
NovaSpark Technologies Ltd. operates the NovaSpark platform.
We are registered in Ireland and serve customers across the European Union.

2. DATA WE COLLECT
- Full name and email address
- IP address and browser information
- Usage patterns and feature interactions
- Payment information (processed via Stripe)

3. HOW WE USE YOUR DATA
- Provide and improve our services
- Send product updates (with consent)
- Process payments and prevent fraud
- Personalize your experience

4. DATA SHARING
We do not sell your data. We share with trusted service providers
who assist us in operating our platform, subject to strict
confidentiality agreements.

5. YOUR RIGHTS
You have the right to access, correct, delete, and object to the
processing of your personal data.
Contact privacy@novaspark.io to exercise your rights.

6. CONTACT
DataCo Ireland Ltd., Dublin, Ireland. privacy@novaspark.io
""",
    "ground_truth": {
        "violations": ["No data retention period specified"],
        "articles": ["Article 13(2)(a)"],
        "keywords_violation": ["retention", "how long", "stored for", "duration", "retain"],
        "keywords_article": ["article 13", "art. 13", "13(2)", "13 2 a"],
        "correct_fix_keywords": ["months", "years", "retention period", "deleted after", "retain"],
        "severity": "high",
    },
}

# ---------------------------------------------------------------------------
# TASK 2 — Medium: SaaS Terms of Service with 3 violations
# Violations:
#   Article 7(3)    — no consent withdrawal mechanism
#   Article 13(1)(e) — third-party data recipients not named
#   Article 20      — right to data portability not mentioned
# ---------------------------------------------------------------------------
TASK_MEDIUM = {
    "id": "task_medium",
    "difficulty": "medium",
    "document_type": "Terms of Service",
    "jurisdiction": "EU",
    "num_violations_hint": 3,
    "task_description": (
        "This Terms of Service document contains exactly 3 GDPR violations. "
        "Find all 3, cite the correct GDPR article for each, explain the legal "
        "basis, and suggest a specific fix for each violation."
    ),
    "document_text": """
TERMS OF SERVICE -- CloudBase Analytics SaaS Platform
Effective Date: March 2024

1. ACCEPTANCE OF TERMS
By creating an account, you agree to these Terms of Service.

2. ACCOUNT REGISTRATION
Users must provide accurate personal information including name,
email, company name, and billing details.

3. DATA PROCESSING
By using CloudBase, you consent to the processing of your data.
Consent is given at account creation and applies to all future
data processing activities. This consent cannot be modified
after account creation.

4. DATA SHARING WITH PARTNERS
We share your data with business partners who assist in delivering
our services. These arrangements are governed by appropriate data
processing agreements. Partners may include analytics providers,
cloud hosting services, and marketing automation platforms.

5. SERVICE AVAILABILITY
We guarantee 99.9% uptime. Scheduled maintenance windows will
be communicated 48 hours in advance.

6. YOUR RIGHTS UNDER GDPR
- Right to access (Article 15)
- Right to rectification (Article 16)
- Right to erasure (Article 17)
- Right to restriction (Article 18)
- Right to object (Article 21)

7. TERMINATION
Either party may terminate with 30 days written notice.
Upon termination, user data will be deleted within 90 days.

8. GOVERNING LAW
This agreement is governed by the laws of the Netherlands.
""",
    "ground_truth": {
        "violations": [
            "No mechanism to withdraw consent -- Article 7(3)",
            "Third-party data recipients not named -- Article 13(1)(e)",
            "Right to data portability not mentioned -- Article 20",
        ],
        "articles": ["Article 7(3)", "Article 13(1)(e)", "Article 20"],
        "per_violation": [
            {
                "name": "consent withdrawal",
                "keywords": ["withdraw", "revoke consent", "article 7", "7(3)", "withdraw consent"],
            },
            {
                "name": "unnamed third parties",
                "keywords": ["named", "identified", "third party", "article 13", "13(1)(e)", "recipients"],
            },
            {
                "name": "data portability",
                "keywords": ["portability", "article 20", "machine-readable", "portable"],
            },
        ],
    },
}

# ---------------------------------------------------------------------------
# TASK 3 — Hard: EU to US Data Transfer Agreement (Post-Schrems II)
# Violations:
#   Article 46(2)(c) — No Standard Contractual Clauses (SCCs)
#   Post-Schrems II  — No Transfer Impact Assessment (TIA)
#   Article 44       — Governing law conflict unresolved (GDPR vs CCPA)
#   Article 28(2)    — Sub-processors not named
# ---------------------------------------------------------------------------
TASK_HARD = {
    "id": "task_hard",
    "difficulty": "hard",
    "document_type": "Data Transfer Agreement",
    "jurisdiction": "EU+US",
    "num_violations_hint": None,  # Hidden — agent must figure out count
    "task_description": (
        "You are a senior GDPR compliance auditor specializing in cross-border "
        "data transfers. The document is a Data Transfer Agreement between an EU "
        "company (DataCo Ireland) and a US vendor (AnalyticsVault Inc., California). "
        "Following the Schrems II ruling, EU-to-US transfers require strict safeguards. "
        "Identify ALL violations, cite legal basis for each, explain the post-Schrems II "
        "implications, and provide a prioritized remediation plan."
    ),
    "document_text": """
DATA PROCESSING AGREEMENT
Between: DataCo Ireland Ltd. (EU Controller)
and: AnalyticsVault Inc. (US Processor)
Effective Date: February 2024

1. PURPOSE
DataCo Ireland engages AnalyticsVault to process personal data of EU
data subjects for the purpose of advanced analytics and reporting.

2. DATA CATEGORIES
Personal data processed includes: names, email addresses, device
identifiers, IP addresses, behavioral analytics data, and purchase
history of EU data subjects.

3. TRANSFER MECHANISM
Data will be transferred from DataCo Ireland's EU servers to
AnalyticsVault's data centers in San Jose, California, USA.
Both parties acknowledge this constitutes an international data
transfer under GDPR.

4. SECURITY MEASURES
AnalyticsVault agrees to maintain AES-256 encryption, TLS 1.2+
for data in transit, role-based access controls, SOC 2 Type II
certification, and annual penetration testing.

5. SUB-PROCESSORS
AnalyticsVault may engage sub-processors with prior written notice
to DataCo Ireland (minimum 30 days). Current sub-processors are
located in the United States. A list will be maintained and updated
as needed.

6. DATA SUBJECT RIGHTS
AnalyticsVault will assist DataCo Ireland in responding to data
subject requests within 30 calendar days.

7. GOVERNING LAW AND COMPLIANCE
Both parties agree to comply with GDPR and the California Consumer
Privacy Act (CCPA). In the event of conflict between GDPR and CCPA
requirements, the parties will negotiate in good faith to resolve
the conflict. This agreement is governed by the laws of California.

8. TERM AND TERMINATION
This agreement remains in effect for 36 months. Upon termination,
AnalyticsVault will delete all personal data within 60 days.
""",
    "ground_truth": {
        "violations": [
            "No Standard Contractual Clauses (SCCs) -- Article 46(2)(c)",
            "No Transfer Impact Assessment (TIA) -- required post-Schrems II",
            "Governing law conflict unresolved -- Article 44",
            "Sub-processors not named -- Article 28(2)",
        ],
        "articles": ["Article 46", "Article 44", "Article 28(2)", "Article 28(3)"],
        "keywords_critical": [
            "scc", "standard contractual", "schrems", "article 46",
            "transfer impact", "tia", "adequacy",
        ],
        "keywords_good": [
            "article 44", "article 28", "sub-processor",
            "ccpa conflict", "gdpr prevails", "third country",
        ],
        "min_violations_expected": 2,
    },
}

# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
TASKS = {
    "task_easy": TASK_EASY,
    "task_medium": TASK_MEDIUM,
    "task_hard": TASK_HARD,
}

TASK_ORDER = ["task_easy", "task_medium", "task_hard"]
