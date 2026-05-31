"""
Template context processors for PDPL Compliance Tool.

Adds company-specific and PDPL law metadata to every template context,
reducing boilerplate in views.
"""
from datetime import date


def company_context(request):
    """
    Add the authenticated user's company to template context.

    Returns an empty dict for unauthenticated requests so templates
    can safely reference ``current_company``.
    """
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        try:
            return {'current_company': user.company}
        except Exception:
            return {'current_company': None}
    return {'current_company': None}


def pdpl_context(request):
    """
    Add static PDPL law information to every template context.

    Provides key reference data (effective date, article summaries,
    penalty overview) so templates can display compliance requirements
    without view-level boilerplate.
    """
    return {
        'pdpl_law': {
            'name': 'UAE Federal Decree-Law No. 45 of 2021 on Personal Data Protection',
            'short_name': 'UAE PDPL',
            'effective_date': date(2022, 1, 2),
            'enforcement_date': date(2022, 2, 1),
            'issuing_authority': 'UAE Data Office',
            'key_articles_summary': {
                'Art. 4': 'Data Controller obligations - fairness, transparency, accountability',
                'Art. 5': 'Consent - lawful basis for processing personal data',
                'Art. 6': 'Processing under contract performance',
                'Art. 7': 'Legal obligation as basis for processing',
                'Art. 9': 'Public interest processing by government entities',
                'Art. 10': 'Legitimate interest balancing test',
                'Art. 12': 'Records of Processing Activities (ROPA) requirement',
                'Art. 14': 'Marketing communications and opt-out rights',
                'Art. 16': 'Cross-border data transfer requirements',
                'Art. 21': 'Data Protection Impact Assessment (DPIA)',
                'Art. 25': 'Appointment of Data Protection Officer (DPO)',
                'Art. 28': 'Data breach notification to the Data Office',
                'Art. 31': 'Data breach notification to affected subjects',
                'Art. 33': 'Data subject right of access',
                'Art. 34': 'Data subject right to rectification/accuracy',
                'Art. 35': 'Data subject right to erasure',
                'Art. 36': 'Data subject right to restrict processing',
                'Art. 37': 'Data subject right to data portability',
                'Art. 40': 'Right to object to processing',
            },
            'penalty_info': {
                'summary': 'Financial penalties up to AED 20 million, '
                            'depending on the nature of the violation.',
                'admin_fine_range': 'Up to 100,000 AED per violation',
                'serious_violations': 'Up to 20,000,000 AED for material breaches',
                'general_breach': '500,000 - 10,000,000 AED depending on severity',
                'repeat_offenses': 'Penalties may be doubled for repeated violations',
                'corrective_powers': 'The Data Office may issue warnings, '
                                     'suspend processing, or order deletion of data.',
            },
            'data_subject_rights': [
                'Right of Access (Art. 33)',
                'Right to Rectification (Art. 34)',
                'Right to Erasure (Art. 35)',
                'Right to Restrict Processing (Art. 36)',
                'Right to Data Portability (Art. 37)',
                'Right to Object (Art. 40)',
                'Right Not to be Subject to Automated Decisions (Art. 41)',
                'Right to Complain to Data Office (Art. 42)',
            ],
        },
    }
