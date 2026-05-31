"""
Management command to seed PDPL compliance requirements.
Maps UAE Federal Decree-Law No. 45 of 2021 articles to system requirements.
"""
from django.core.management.base import BaseCommand
from app.core.models import PDPLComplianceRequirement


REQUIREMENTS = [
    # === LAWFUL BASIS FOR PROCESSING ===
    {
        'article_number': 'Art. 5',
        'category': 'lawful_basis',
        'title': 'Lawful Basis for Processing',
        'description': 'Personal data must be processed only if there is a valid lawful basis under the PDPL. Processing without a lawful basis is prohibited.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'penalty_reference': 'Art. 25 - Fine AED 100,000 to 1,000,000',
        'guidance_notes': 'Document the lawful basis for every processing activity. The six lawful bases are: consent, contract, legal obligation, vital interest, public interest, and legitimate interest.',
        'checklist_items': [
            'Identified lawful basis for each processing activity',
            'Documented basis in Records of Processing Activities (ROPA)',
            'Basis is appropriate for the specific context',
            'Legitimate interest assessment completed where applicable',
        ],
    },
    {
        'article_number': 'Art. 6',
        'category': 'lawful_basis',
        'title': 'Conditions for Lawful Processing',
        'description': 'Processing must be fair, lawful, and transparent. Data subjects must be informed of the purpose of processing.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'guidance_notes': 'Ensure processing is not deceptive or misleading. Purpose limitation must be respected.',
        'checklist_items': [
            'Processing purposes clearly defined',
            'No incompatible secondary processing',
            'Data subjects informed of purpose',
        ],
    },
    # === CONSENT ===
    {
        'article_number': 'Art. 5(2)',
        'category': 'consent',
        'title': 'Valid Consent Requirements',
        'description': 'Consent must be freely given, specific, informed, and unambiguous. Must be by clear affirmative action.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'guidance_notes': 'Pre-ticked boxes, silence, or inactivity do not constitute consent. Consent must be separate from other terms.',
        'checklist_items': [
            'Consent mechanism uses clear affirmative action',
            'Consent requests are separate from terms & conditions',
            'Granular consent for different purposes',
            'Easy withdrawal mechanism implemented',
            'Consent records maintained with timestamps',
        ],
    },
    {
        'article_number': 'Art. 5(3)',
        'category': 'consent',
        'title': 'Right to Withdraw Consent',
        'description': 'Data subjects have the right to withdraw consent at any time. Withdrawal must be as easy as giving consent.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'guidance_notes': 'Withdrawing consent does not affect the lawfulness of processing before withdrawal.',
        'checklist_items': [
            'Withdrawal mechanism as easy as consent process',
            'Withdrawal requests processed immediately',
            'Impact assessment conducted upon withdrawal',
        ],
    },
    # === DATA SUBJECT RIGHTS ===
    {
        'article_number': 'Art. 16',
        'category': 'data_subject_rights',
        'title': 'Right of Access',
        'description': 'Data subjects have the right to obtain confirmation of whether their personal data is being processed and to access that data.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'guidance_notes': 'Respond within 30 calendar days. Provide copy of personal data in a commonly used electronic format.',
        'checklist_items': [
            'Access request procedure documented',
            'Identity verification process in place',
            '30-day response mechanism established',
            'Electronic format response capability',
        ],
    },
    {
        'article_number': 'Art. 17',
        'category': 'data_subject_rights',
        'title': 'Right to Correction',
        'description': 'Data subjects have the right to request correction of inaccurate personal data.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'checklist_items': [
            'Correction request procedure documented',
            'Process for verifying corrections exists',
            'Third parties notified of corrections where applicable',
        ],
    },
    {
        'article_number': 'Art. 18',
        'category': 'data_subject_rights',
        'title': 'Right to Deletion',
        'description': 'Data subjects have the right to request deletion of their personal data in certain circumstances.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'checklist_items': [
            'Deletion request procedure documented',
            'Legal basis for retention assessed before deletion',
            'Deletion verification process exists',
        ],
    },
    {
        'article_number': 'Art. 19',
        'category': 'data_subject_rights',
        'title': 'Right to Data Portability',
        'description': 'Data subjects have the right to receive their personal data in a structured, commonly used format.',
        'applicable_to': 'all',
        'is_mandatory': False,
        'is_recommended': True,
        'checklist_items': [
            'Data export capability in machine-readable format',
            'Portability request procedure in place',
        ],
    },
    {
        'article_number': 'Art. 20',
        'category': 'data_subject_rights',
        'title': 'Right to Object',
        'description': 'Data subjects have the right to object to processing based on legitimate interest or direct marketing.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'checklist_items': [
            'Objection handling procedure documented',
            'Immediate cessation of direct marketing upon objection',
            'Legitimate interest override assessment process',
        ],
    },
    {
        'article_number': 'Art. 21',
        'category': 'data_subject_rights',
        'title': 'Right to Restrict Processing',
        'description': 'Data subjects can request restriction of processing in specific circumstances.',
        'applicable_to': 'all',
        'is_mandatory': False,
        'is_recommended': True,
        'checklist_items': [
            'Restriction request procedure documented',
            'System capability to flag restricted data',
        ],
    },
    # === CONTROLLER OBLIGATIONS ===
    {
        'article_number': 'Art. 7',
        'category': 'controller_obligations',
        'title': 'Controller Accountability',
        'description': 'The controller is responsible for, and must be able to demonstrate compliance with PDPL principles.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'guidance_notes': 'Accountability is a core principle. Maintain documentation of all compliance measures.',
        'checklist_items': [
            'Data protection policies documented',
            'Staff training records maintained',
            'Regular compliance reviews scheduled',
            'Compliance documentation up to date',
        ],
    },
    {
        'article_number': 'Art. 8',
        'category': 'controller_obligations',
        'title': 'Data Protection by Design and Default',
        'description': 'Data protection must be integrated into processing activities and system design from the outset.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'checklist_items': [
            'Privacy impact assessments for new systems',
            'Default settings minimize data collection',
            'Technical measures integrated into development lifecycle',
        ],
    },
    {
        'article_number': 'Art. 14',
        'category': 'privacy_policy',
        'title': 'Transparency and Privacy Notice',
        'description': 'Controllers must provide data subjects with clear, transparent information about processing activities before or at the time of collection.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'penalty_reference': 'Art. 25 - Fine AED 500,000 to 2,000,000',
        'guidance_notes': 'Privacy notice must include: identity of controller, purposes, lawful basis, recipients, retention period, rights, and DPO contact.',
        'checklist_items': [
            'Privacy notice published and accessible',
            'Includes all required PDPL Art. 14 elements',
            'Written in clear, plain language',
            'Available in Arabic and English',
            'Updated whenever processing changes',
        ],
    },
    {
        'article_number': 'Art. 13',
        'category': 'data_protection',
        'title': 'Storage Limitation',
        'description': 'Personal data must not be kept longer than necessary for the purposes for which it was collected.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'checklist_items': [
            'Retention schedule documented for all data categories',
            'Automated deletion processes implemented',
            'Regular data purges scheduled',
            'Retention justification documented',
        ],
    },
    # === DATA PROTECTION & SECURITY ===
    {
        'article_number': 'Art. 10',
        'category': 'data_protection',
        'title': 'Data Security and Protection',
        'description': 'Controllers and processors must implement appropriate technical and organizational measures to protect personal data.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'penalty_reference': 'Art. 24 - Fine AED 1,000,000 to 10,000,000',
        'guidance_notes': 'Measures should include encryption, access controls, pseudonymization, and regular security testing.',
        'checklist_items': [
            'Encryption at rest and in transit',
            'Access control policies implemented',
            'Regular security vulnerability assessments',
            'Incident response procedures documented',
            'Employee security awareness training',
            'Physical security measures for data storage',
        ],
    },
    {
        'article_number': 'Art. 22',
        'category': 'data_protection',
        'title': 'Data Accuracy',
        'description': 'Personal data must be accurate and kept up to date. Reasonable steps must be taken to ensure inaccurate data is corrected.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'checklist_items': [
            'Data quality checks implemented',
            'Process for updating inaccurate data',
            'Regular data accuracy audits',
        ],
    },
    # === DATA BREACH NOTIFICATION ===
    {
        'article_number': 'Art. 9',
        'category': 'breach_notification',
        'title': 'Data Breach Notification to Authority',
        'description': 'Controllers must notify the UAE Data Office of personal data breaches within 72 hours of becoming aware of the breach.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'penalty_reference': 'Art. 24 - Fine up to AED 5,000,000',
        'guidance_notes': 'Notification must include: nature of breach, categories of data subjects, approximate records affected, likely consequences, and measures taken.',
        'checklist_items': [
            'Breach detection and assessment procedure',
            '72-hour notification timeline documented',
            'Notification template prepared',
            'Contact details for UAE Data Office available',
            'Breach register maintained',
        ],
    },
    {
        'article_number': 'Art. 9(2)',
        'category': 'breach_notification',
        'title': 'Data Breach Notification to Data Subjects',
        'description': 'If a breach is likely to result in high risk to data subjects, they must be notified without undue delay.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'checklist_items': [
            'Risk assessment criteria for subject notification',
            'Subject notification template prepared',
            'Communication channels ready',
        ],
    },
    # === CROSS-BORDER DATA TRANSFER ===
    {
        'article_number': 'Art. 23',
        'category': 'cross_border',
        'title': 'Cross-Border Data Transfer Requirements',
        'description': 'Personal data may only be transferred outside the UAE if adequate safeguards are in place or the destination provides adequate protection.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'penalty_reference': 'Art. 26 - Fine AED 1,000,000 to 10,000,000',
        'guidance_notes': 'Transfer mechanisms include: adequacy decisions, standard contractual clauses, binding corporate rules, or explicit consent of the data subject.',
        'checklist_items': [
            'Transfer impact assessment completed',
            'Appropriate transfer mechanism identified',
            'Standard contractual clauses executed',
            'Transfer register maintained',
            'Data subject informed of transfers',
        ],
    },
    {
        'article_number': 'Art. 24',
        'category': 'cross_border',
        'title': 'Transfer Impact Assessment',
        'description': 'Before transferring data internationally, assess the laws and practices of the destination country regarding data protection.',
        'applicable_to': 'all',
        'is_mandatory': False,
        'is_recommended': True,
        'checklist_items': [
            'Destination country data protection laws reviewed',
            'Supplementary measures identified if needed',
            'Assessment documented and retained',
        ],
    },
    # === DATA PROTECTION OFFICER ===
    {
        'article_number': 'Art. 11',
        'category': 'dpo',
        'title': 'Data Protection Officer Appointment',
        'description': 'Organizations must appoint a DPO if they process sensitive data, engage in cross-border transfers, or meet certain thresholds.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'guidance_notes': 'DPO appointment is mandatory for: sensitive data processors, organizations with 100,000+ data subjects, healthcare/financial/telecom sectors.',
        'checklist_items': [
            'DPO needs assessment completed',
            'DPO appointed (internal or external)',
            'DPO contact details published',
            'DPO has direct access to management',
            'DPO has adequate resources and independence',
        ],
    },
    {
        'article_number': 'Art. 11(3)',
        'category': 'dpo',
        'title': 'DPO Independence and Resources',
        'description': 'The DPO must operate independently and have adequate resources to perform their duties.',
        'applicable_to': 'all',
        'is_mandatory': False,
        'is_recommended': True,
        'checklist_items': [
            'DPO reports directly to highest management',
            'No conflict of interest with other roles',
            'DPO budget allocated',
            'DPO has access to external expertise',
        ],
    },
    # === RECORDS OF PROCESSING ===
    {
        'article_number': 'Art. 12',
        'category': 'records',
        'title': 'Records of Processing Activities (ROPA)',
        'description': 'Controllers must maintain detailed records of all personal data processing activities.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'guidance_notes': 'ROPA must include: purposes, categories of data, recipients, retention periods, security measures, and cross-border transfers.',
        'checklist_items': [
            'ROPA maintained for all processing activities',
            'Each activity has documented lawful basis',
            'Data categories and subjects documented',
            'Retention periods defined',
            'Security measures documented',
            'Regular ROPA review schedule',
        ],
    },
    # === DATA PROTECTION IMPACT ASSESSMENT ===
    {
        'article_number': 'Art. 26',
        'category': 'dpia',
        'title': 'Data Protection Impact Assessment (DPIA)',
        'description': 'A DPIA must be conducted before processing that is likely to result in high risk to data subjects.',
        'applicable_to': 'all',
        'is_mandatory': False,
        'is_recommended': True,
        'guidance_notes': 'DPIA is required for: systematic profiling, large-scale sensitive data processing, systematic monitoring of public areas, and new technologies.',
        'checklist_items': [
            'DPIA screening checklist implemented',
            'DPIA methodology documented',
            'DPIA conducted for high-risk processing',
            'Mitigation measures identified and implemented',
            'DPO consulted on DPIA',
            'DPIA reviewed and updated regularly',
        ],
    },
    # === CHILDREN'S DATA ===
    {
        'article_number': 'Art. 17 (Children)',
        'category': 'children',
        'title': 'Children\'s Data Protection',
        'description': 'Special protections apply to children\'s personal data. Parental/guardian consent is required for processing.',
        'applicable_to': 'all',
        'is_mandatory': True,
        'penalty_reference': 'Art. 27 - Enhanced penalties for children data violations',
        'checklist_items': [
            'Age verification mechanism in place',
            'Parental consent process implemented',
            'Child-friendly privacy notices prepared',
            'Enhanced security for children data',
            'No profiling of children for marketing',
        ],
    },
    # === PROCESSOR OBLIGATIONS ===
    {
        'article_number': 'Art. 9 (Processor)',
        'category': 'processor_obligations',
        'title': 'Processor Obligations',
        'description': 'Processors must process data only on documented instructions from the controller and implement appropriate security measures.',
        'applicable_to': 'processor',
        'is_mandatory': True,
        'checklist_items': [
            'Data Processing Agreement (DPA) executed',
            'Processing limited to controller instructions',
            'Sub-processor approval process in place',
            'Security measures implemented',
            'Audit rights for controller',
            'Data return/destruction upon termination',
        ],
    },
    # === ENFORCEMENT ===
    {
        'article_number': 'Art. 28',
        'category': 'enforcement',
        'title': 'UAE Data Office Registration',
        'description': 'Data controllers must register with the UAE Data Office and comply with its regulations and decisions.',
        'applicable_to': 'controller',
        'is_mandatory': True,
        'guidance_notes': 'Registration requirements and procedures are established by the UAE Data Office.',
        'checklist_items': [
            'Registered with UAE Data Office',
            'Registration information kept up to date',
            'Annual reporting completed',
            'Cooperate with Data Office audits',
        ],
    },
]


class Command(BaseCommand):
    help = 'Seeds the database with PDPL compliance requirements based on Federal Decree-Law No. 45 of 2021'

    def handle(self, *args, **options):
        self.stdout.write('Seeding PDPL compliance requirements...')

        created_count = 0
        updated_count = 0

        for req_data in REQUIREMENTS:
            req, created = PDPLComplianceRequirement.objects.update_or_create(
                article_number=req_data['article_number'],
                defaults={
                    'title': req_data['title'],
                    'description': req_data['description'],
                    'category': req_data['category'],
                    'applicable_to': req_data.get('applicable_to', 'all'),
                    'is_mandatory': req_data.get('is_mandatory', True),
                    'is_recommended': req_data.get('is_recommended', False),
                    'penalty_reference': req_data.get('penalty_reference', ''),
                    'guidance_notes': req_data.get('guidance_notes', ''),
                    'checklist_items': req_data.get('checklist_items', []),
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Created {created_count} and updated {updated_count} PDPL requirements.'
        ))
