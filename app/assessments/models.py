"""
Models for the PDPL Self-Assessment Questionnaire System.

Provides question banks, section grouping, answer tracking,
self-assessment instances, and generated recommendations.
"""
import uuid

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from app.core.models import Company, TimestampMixin


class AssessmentQuestion(TimestampMixin):
    """
    PDPL assessment question bank.
    Each question maps to a PDPL article/category and can be used
    across multiple self-assessments.
    """

    class QuestionType(models.TextChoices):
        YES_NO = 'yes_no', _('Yes / No')
        MULTIPLE_CHOICE = 'multiple_choice', _('Multiple Choice')
        SCALE = 'scale', _('Scale (1-5)')
        TEXT = 'text', _('Free Text')
        EVIDENCE = 'evidence', _('Evidence Upload')

    class Category(models.TextChoices):
        LAWFUL_BASIS = 'lawful_basis', _('Lawful Basis for Processing')
        CONSENT = 'consent', _('Consent Management')
        DATA_SUBJECT_RIGHTS = 'data_subject_rights', _('Data Subject Rights')
        CONTROLLER_OBLIGATIONS = 'controller_obligations', _('Controller Obligations')
        PROCESSOR_OBLIGATIONS = 'processor_obligations', _('Processor Obligations')
        DATA_PROTECTION = 'data_protection', _('Data Protection & Security')
        BREACH_NOTIFICATION = 'breach_notification', _('Data Breach Notification')
        CROSS_BORDER_TRANSFER = 'cross_border_transfer', _('Cross-Border Data Transfer')
        DPO = 'dpo', _('Data Protection Officer')
        RECORDS = 'records', _('Records of Processing Activities')
        DPIA = 'dpia', _('Data Protection Impact Assessment')
        PRIVACY_POLICY = 'privacy_policy', _('Privacy Policy & Transparency')
        CHILDREN_DATA = 'children_data', _("Children's Data Protection")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    question_text = models.TextField(_('question text'))
    question_type = models.CharField(
        _('question type'),
        max_length=20,
        choices=QuestionType.choices,
        default=QuestionType.YES_NO,
    )
    category = models.CharField(
        _('category'),
        max_length=30,
        choices=Category.choices,
    )
    article_reference = models.CharField(
        _('PDPL article reference'),
        max_length=50,
        blank=True,
        help_text=_('e.g. Art. 5, Art. 12'),
    )
    guidance_text = models.TextField(
        _('guidance'),
        blank=True,
        help_text=_('Helpful guidance for answering this question'),
    )
    weight = models.DecimalField(
        _('weight'),
        max_digits=5,
        decimal_places=2,
        default=1.0,
        validators=[MinValueValidator(0)],
        help_text=_('Scoring weight for this question'),
    )
    is_active = models.BooleanField(_('active'), default=True)
    requires_evidence = models.BooleanField(
        _('requires evidence'),
        default=False,
        help_text=_('Whether this question requires supporting evidence'),
    )
    order = models.PositiveIntegerField(_('order'), default=0)

    class Meta:
        verbose_name = _('Assessment Question')
        verbose_name_plural = _('Assessment Questions')
        ordering = ['category', 'order', 'id']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"[{self.get_category_display()}] {self.question_text[:80]}"


class AssessmentSection(TimestampMixin):
    """
    Groups assessment questions into sections for phased assessments.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'), blank=True)
    order = models.PositiveIntegerField(_('order'), default=0)
    questions = models.ManyToManyField(
        AssessmentQuestion,
        related_name='sections',
        verbose_name=_('questions'),
        blank=True,
    )
    applicable_sectors = models.JSONField(
        _('applicable sectors'),
        default=list,
        blank=True,
        help_text=_('List of sector identifiers this section applies to; empty = all sectors'),
    )
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('Assessment Section')
        verbose_name_plural = _('Assessment Sections')
        ordering = ['order', 'id']

    def __str__(self):
        return self.title

    def question_count(self):
        return self.questions.count()
    question_count.short_description = _('question count')


class SelfAssessment(TimestampMixin):
    """
    A self-assessment instance for a company.
    Tracks the overall assessment lifecycle from start to completion.
    """

    class Status(models.TextChoices):
        NOT_STARTED = 'not_started', _('Not Started')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')

    class RiskRating(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        CRITICAL = 'critical', _('Critical')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='self_assessments',
        verbose_name=_('company'),
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'), blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.NOT_STARTED,
    )
    start_date = models.DateField(_('start date'), null=True, blank=True)
    completed_date = models.DateField(_('completed date'), null=True, blank=True)

    overall_score = models.DecimalField(
        _('overall score'),
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )
    risk_rating = models.CharField(
        _('risk rating'),
        max_length=20,
        choices=RiskRating.choices,
        blank=True,
    )

    assessor_name = models.CharField(_('assessor name'), max_length=255, blank=True)
    assessor_role = models.CharField(_('assessor role'), max_length=255, blank=True)
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        verbose_name = _('Self Assessment')
        verbose_name_plural = _('Self Assessments')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.company.name}) — {self.get_status_display()}"

    def calculate_overall_score(self):
        """
        Average score across all answered questions for this assessment.
        Returns a Decimal or None if no answers have scores yet.
        """
        from django.db.models import Avg

        result = self.answers.filter(score__isnull=False).aggregate(avg_score=Avg('score'))
        avg = result.get('avg_score')
        if avg is not None:
            self.overall_score = avg
            self.save(update_fields=['overall_score'])
        return avg

    def answered_count(self):
        return self.answers.count()
    answered_count.short_description = _('answered questions')

    def total_questions(self):
        return self.sections.aggregate(
            total=models.Count('questions', distinct=True)
        )['total'] or 0
    total_questions.short_description = _('total questions')


class AssessmentAnswer(TimestampMixin):
    """
    A company's answer to a specific assessment question within
    a given self-assessment.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    self_assessment = models.ForeignKey(
        SelfAssessment,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name=_('self assessment'),
    )
    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name=_('question'),
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='assessment_answers',
        verbose_name=_('company'),
    )

    answer_value = models.TextField(_('answer value'))
    score = models.DecimalField(
        _('score'),
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )
    evidence_notes = models.TextField(_('evidence notes'), blank=True)
    evidence_file = models.FileField(
        _('evidence file'),
        upload_to='assessment_evidence/%Y/%m/',
        blank=True,
        null=True,
    )
    answered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assessment_answers',
        verbose_name=_('answered by'),
    )
    answered_at = models.DateTimeField(_('answered at'), auto_now=True)

    # Review
    reviewed = models.BooleanField(_('reviewed'), default=False)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_answers',
        verbose_name=_('reviewed by'),
    )
    review_notes = models.TextField(_('review notes'), blank=True)

    class Meta:
        verbose_name = _('Assessment Answer')
        verbose_name_plural = _('Assessment Answers')
        unique_together = ['company', 'question']
        ordering = ['question__category', 'question__order']

    def __str__(self):
        truncated = (self.answer_value[:60] + '...') if len(self.answer_value) > 60 else self.answer_value
        return f"{self.company.name} — {self.question}: {truncated}"


class AssessmentRecommendation(TimestampMixin):
    """
    Generated recommendations based on assessment results.
    Each recommendation maps to a PDPL article/category and includes
    actionable steps for the company to improve compliance.
    """

    class Priority(models.TextChoices):
        CRITICAL = 'critical', _('Critical')
        HIGH = 'high', _('High')
        MEDIUM = 'medium', _('Medium')
        LOW = 'low', _('Low')

    class Category(models.TextChoices):
        LAWFUL_BASIS = 'lawful_basis', _('Lawful Basis for Processing')
        CONSENT = 'consent', _('Consent Management')
        DATA_SUBJECT_RIGHTS = 'data_subject_rights', _('Data Subject Rights')
        CONTROLLER_OBLIGATIONS = 'controller_obligations', _('Controller Obligations')
        PROCESSOR_OBLIGATIONS = 'processor_obligations', _('Processor Obligations')
        DATA_PROTECTION = 'data_protection', _('Data Protection & Security')
        BREACH_NOTIFICATION = 'breach_notification', _('Data Breach Notification')
        CROSS_BORDER_TRANSFER = 'cross_border_transfer', _('Cross-Border Data Transfer')
        DPO = 'dpo', _('Data Protection Officer')
        RECORDS = 'records', _('Records of Processing Activities')
        DPIA = 'dpia', _('Data Protection Impact Assessment')
        PRIVACY_POLICY = 'privacy_policy', _('Privacy Policy & Transparency')
        CHILDREN_DATA = 'children_data', _("Children's Data Protection")

    class EstimatedEffort(models.TextChoices):
        SMALL = 'small', _('Small')
        MEDIUM = 'medium', _('Medium')
        LARGE = 'large', _('Large')

    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        IN_PROGRESS = 'in_progress', _('In Progress')
        DONE = 'done', _('Done')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    self_assessment = models.ForeignKey(
        SelfAssessment,
        on_delete=models.CASCADE,
        related_name='recommendations',
        verbose_name=_('self assessment'),
    )
    title = models.CharField(_('title'), max_length=255)
    description = models.TextField(_('description'))
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    category = models.CharField(
        _('category'),
        max_length=30,
        choices=Category.choices,
    )
    article_reference = models.CharField(
        _('PDPL article reference'),
        max_length=50,
        blank=True,
        help_text=_('e.g. Art. 5, Art. 12'),
    )
    estimated_effort = models.CharField(
        _('estimated effort'),
        max_length=20,
        choices=EstimatedEffort.choices,
        default=EstimatedEffort.MEDIUM,
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    action_steps = models.JSONField(
        _('action steps'),
        default=list,
        blank=True,
        help_text=_('Ordered list of action steps to implement this recommendation'),
    )

    class Meta:
        verbose_name = _('Assessment Recommendation')
        verbose_name_plural = _('Assessment Recommendations')
        ordering = ['-priority', 'created_at']

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title}"
