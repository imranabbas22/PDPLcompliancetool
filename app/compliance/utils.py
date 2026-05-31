"""
Utility functions for the compliance app.

Provides compliance scoring, gap analysis, deadline tracking,
and risk assessment based on company parameters and PDPL requirements.
"""

from datetime import timedelta
from collections import defaultdict

from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from app.compliance.models import (
    ComplianceAssessment,
    AssessmentFinding,
    ComplianceTask,
    ComplianceCalendar,
    LawfulBasisAssessment,
    PDPLComplianceRequirement,
)
from app.core.models import Company, CompanyComplianceStatus


# --------------------------------------------------------------------------- #
# Compliance Score
# --------------------------------------------------------------------------- #

def calculate_compliance_score(company: Company) -> float:
    """
    Calculate a company's overall PDPL compliance score as a percentage.

    Iterates over all CompanyComplianceStatus rows for the given company,
    weights each requirement equally (mandatory requirements count double),
    and returns the percentage of compliance achieved.

    Returns:
        float: Compliance score from 0.0 to 100.0.
    """
    statuses = CompanyComplianceStatus.objects.filter(
        company=company
    ).select_related('requirement')

    if not statuses.exists():
        return 0.0

    # Build score using weighted contributions
    total_weight = 0.0
    earned_weight = 0.0

    # Score mapping for each status value
    STATUS_SCORES = {
        'compliant': 1.0,
        'partial': 0.5,
        'in_progress': 0.3,
        'non_compliant': 0.0,
        'not_started': 0.0,
        'not_applicable': None,  # excluded from calculation
    }

    for status_entry in statuses:
        req = status_entry.requirement
        score_fraction = STATUS_SCORES.get(status_entry.status)

        if score_fraction is None:
            # not_applicable -- skip
            continue

        # Mandatory requirements count double
        weight = 2.0 if req.is_mandatory else 1.0
        total_weight += weight
        earned_weight += weight * score_fraction

    if total_weight == 0:
        return 0.0

    return round((earned_weight / total_weight) * 100, 2)


# --------------------------------------------------------------------------- #
# Gap Analysis
# --------------------------------------------------------------------------- #

def generate_gap_analysis(company: Company) -> list:
    """
    Perform an automated gap analysis comparing company parameters against
    PDPL requirements. Identifies missing items and returns actionable gap dicts.

    Gaps checked:
        - No privacy policy
        - No DPO when required (sensitive data, cross-border, large scale, specific sectors)
        - No data breach response plan
        - No data retention policy
        - No consent management mechanism
        - Cross-border transfer without legal mechanism
        - Sensitive data processing without completed DPIA
        - Processing activities without lawful basis assessments
        - Missing data processing agreements (DPAs) when using processors

    Returns:
        list[dict]: Each dict has keys:
            - requirement (PDPLComplianceRequirement)
            - current_status (str): human-readable current state
            - recommendation (str): action to remediate
            - priority (str): critical / high / medium / low
    """
    gaps = []

    # 1. Privacy Policy
    if not company.has_privacy_policy:
        _try_add_gap(
            gaps, company, 'privacy_policy',
            current_status=_('No privacy policy published'),
            recommendation=_(
                'Create and publish a comprehensive privacy policy that '
                'meets PDPL Article 14-15 transparency requirements. Include '
                'purposes of processing, data subject rights, and contact details.'
            ),
            priority='critical',
        )

    # 2. Data Protection Officer
    if company.requires_dpo() and not company.has_dpo:
        _try_add_gap(
            gaps, company, 'dpo',
            current_status=_('DPO not appointed'),
            recommendation=_(
                'Appoint a Data Protection Officer (DPO). Your company processes '
                'sensitive data, engages in cross-border transfers, or qualifies '
                'based on sector or scale, which triggers the mandatory DPO '
                'requirement under PDPL Article 11.'
            ),
            priority='critical',
        )

    # 3. Data Breach Response Plan
    if not company.has_breach_plan:
        _try_add_gap(
            gaps, company, 'breach_notification',
            current_status=_('No data breach response plan'),
            recommendation=_(
                'Develop and implement a data breach response plan as required '
                'by PDPL Articles 18-19. Ensure procedures are in place for '
                'notification to the UAE Data Office within 72 hours of becoming '
                'aware of a breach.'
            ),
            priority='high',
        )

    # 4. Data Retention Policy
    if not company.has_retention_policy:
        _try_add_gap(
            gaps, company, 'records',
            current_status=_('No data retention policy'),
            recommendation=_(
                'Establish a data retention policy that defines retention periods '
                'for each category of personal data based on the PDPL '
                'storage limitation principle (Article 13). Document retention '
                'justifications and implement secure deletion procedures.'
            ),
            priority='high',
        )

    # 5. Consent Management Mechanism
    if not company.has_consent_mechanism:
        _try_add_gap(
            gaps, company, 'consent',
            current_status=_('No consent management mechanism in place'),
            recommendation=_(
                'Implement a consent management system to handle consent '
                'collection, withdrawal, and records as per PDPL Articles 5-6. '
                'Ensure consent is freely given, specific, informed, and '
                'unambiguous, with a clear affirmative action.'
            ),
            priority='high',
        )

    # 6. Cross-Border Transfer Mechanism
    if company.cross_border_transfer:
        # Check if any transfers lack a valid mechanism
        activities_without_mechanism = company.processing_activities.filter(
            cross_border=True
        ).exclude(
            transfer_mechanism__in=('adequacy', 'scc', 'binding_rules', 'consent', 'contract')
        )

        if activities_without_mechanism.exists():
            _try_add_gap(
                gaps, company, 'cross_border',
                current_status=_(
                    '%(count)d cross-border transfer(s) without a valid legal mechanism'
                ) % {'count': activities_without_mechanism.count()},
                recommendation=_(
                    'Ensure all cross-border data transfers have a valid legal '
                    'mechanism under PDPL Articles 22-23 (adequacy decision, '
                    'standard contractual clauses, or binding corporate rules). '
                    'Document the mechanism for each transfer destination.'
                ),
                priority='critical',
            )

    # 7. Sensitive Data without DPIA
    if company.processes_sensitive_data:
        incomplete_dpias = company.processing_activities.filter(
            sensitive_data_included=True,
            dpia_required=True,
            dpia_completed=False,
        )
        if incomplete_dpias.exists():
            _try_add_gap(
                gaps, company, 'dpia',
                current_status=_(
                    '%(count)d sensitive data processing activity(ies) without completed DPIA'
                ) % {'count': incomplete_dpias.count()},
                recommendation=_(
                    'Complete a Data Protection Impact Assessment (DPIA) for '
                    'all processing activities involving sensitive personal data '
                    'as required by PDPL Article 21. The DPIA should assess '
                    'risks, mitigation measures, and residual risk.'
                ),
                priority='critical',
            )

    # 8. Processing Activities without Lawful Basis Assessment
    unassessed = company.processing_activities.filter(
        is_active=True,
    ).exclude(
        id__in=LawfulBasisAssessment.objects.filter(
            company=company
        ).values_list('processing_activity_id', flat=True)
    )
    if unassessed.exists():
        _try_add_gap(
            gaps, company, 'lawful_basis',
            current_status=_(
                '%(count)d active processing activity(ies) without lawful basis assessment'
            ) % {'count': unassessed.count()},
            recommendation=_(
                'Conduct lawful basis assessments for all active data processing '
                'activities. Under PDPL Articles 5-10, each processing activity '
                'must have at least one valid lawful basis documented.'
            ),
            priority='critical',
        )

    # 9. Missing Data Processing Agreements
    if not company.has_data_processing_agreement:
        _try_add_gap(
            gaps, company, 'processor_obligations',
            current_status=_('No data processing agreements (DPAs) in place'),
            recommendation=_(
                'Execute data processing agreements with all third-party '
                'processors. PDPL Article 9 requires clear written contracts '
                'specifying the subject, duration, nature, and purpose of '
                'processing, as well as the obligations of both parties.'
            ),
            priority='high',
        )

    return gaps


def _try_add_gap(gaps, company, category, current_status, recommendation, priority):
    """
    Helper to look up a PDPLComplianceRequirement by category and append a gap dict.
    If no matching requirement exists, creates a gap with a synthetic requirement reference.
    """
    requirement = PDPLComplianceRequirement.objects.filter(
        category=category
    ).first()

    gaps.append({
        'requirement': requirement,
        'current_status': current_status,
        'recommendation': recommendation,
        'priority': priority,
    })


# --------------------------------------------------------------------------- #
# Upcoming Deadlines
# --------------------------------------------------------------------------- #

def get_upcoming_deadlines(company: Company, days: int = 30) -> list:
    """
    Collect all upcoming compliance deadlines for a company within the given
    number of days.

    Looks at:
        - ComplianceAssessment due dates
        - ComplianceTask due dates
        - AssessmentFinding remediation due dates
        - ComplianceCalendar event dates

    Returns:
        list[dict]: Each dict has keys:
            - type (str): human-readable label
            - title (str): name/description
            - due_date (date)
            - days_remaining (int)
            - related_object (Model instance)
    """
    today = timezone.now().date()
    cutoff = today + timedelta(days=days)
    upcoming = []

    # Assessments
    assessments = company.compliance_assessments.filter(
        due_date__gte=today,
        due_date__lte=cutoff,
        status__in=('draft', 'in_progress'),
    )
    for a in assessments:
        upcoming.append({
            'type': _('Compliance Assessment'),
            'title': a.title,
            'due_date': a.due_date,
            'days_remaining': (a.due_date - today).days,
            'related_object': a,
        })

    # Tasks
    tasks = company.compliance_tasks.filter(
        due_date__gte=today,
        due_date__lte=cutoff,
        status__in=('pending', 'in_progress', 'overdue'),
    )
    for t in tasks:
        upcoming.append({
            'type': _('Compliance Task'),
            'title': t.title,
            'due_date': t.due_date,
            'days_remaining': (t.due_date - today).days,
            'related_object': t,
        })

    # Findings
    findings = AssessmentFinding.objects.filter(
        assessment__company=company,
        due_date__gte=today,
        due_date__lte=cutoff,
        status='open',
    )
    for f in findings:
        upcoming.append({
            'type': _('Assessment Finding'),
            'title': f.finding_title,
            'due_date': f.due_date,
            'days_remaining': (f.due_date - today).days,
            'related_object': f,
        })

    # Calendar events
    events = company.calendar_events.filter(
        event_date__gte=today,
        event_date__lte=cutoff,
        status='scheduled',
    )
    for e in events:
        upcoming.append({
            'type': str(e.get_event_type_display()),
            'title': e.event_title,
            'due_date': e.event_date,
            'days_remaining': (e.event_date - today).days,
            'related_object': e,
        })

    # Sort by due_date
    upcoming.sort(key=lambda x: x['due_date'])
    return upcoming


# --------------------------------------------------------------------------- #
# Risk Assessment
# --------------------------------------------------------------------------- #

def assess_risk_level(company: Company) -> str:
    """
    Assess a company's overall PDPL compliance risk level based on
    its parameters and current compliance posture.

    Scoring criteria:
        +3: Processes sensitive data
        +2: Cross-border transfers
        +2: >= 10,000 data subjects
        +3: >= 100,000 data subjects
        +3: Processes children's data
        +1: No privacy policy
        +2: DPO required but not appointed
        +3: Compliance score < 30%
        +2: Compliance score < 60%
        -1: Has breach response plan
        -1: Has DPO when required
        -2: Compliance score >= 90%

    Returns:
        str: One of 'critical', 'high', 'medium', 'low'
    """
    score = 0.0

    # Data processing parameters
    if company.processes_sensitive_data:
        score += 3
    if company.cross_border_transfer:
        score += 2
    if company.estimated_data_subjects >= 100000:
        score += 3
    elif company.estimated_data_subjects >= 10000:
        score += 2
    if 'children' in (company.data_subject_types or []):
        score += 3

    # Missing compliance measures
    if not company.has_privacy_policy:
        score += 1
    if company.requires_dpo() and not company.has_dpo:
        score += 2 if not company.has_dpo else 0
    if not company.has_breach_plan:
        score += 1

    # Compliance score modifier
    compliance_pct = calculate_compliance_score(company)
    if compliance_pct < 30:
        score += 3
    elif compliance_pct < 60:
        score += 2

    # Risk mitigators
    if company.has_breach_plan:
        score -= 1
    if company.requires_dpo() and company.has_dpo:
        score -= 1
    if compliance_pct >= 90:
        score -= 2

    # Clamp and map
    if score >= 8:
        return 'critical'
    if score >= 5:
        return 'high'
    if score >= 3:
        return 'medium'
    return 'low'
