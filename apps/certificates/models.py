from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    color_code = models.CharField(max_length=7, default='#1976D2')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Group(models.Model):
    LEVEL_CHOICES = [('1', '1-Year'), ('2', '2-Year')]

    name = models.CharField(max_length=20, unique=True)
    level = models.CharField(max_length=1, choices=LEVEL_CHOICES)
    total_students = models.PositiveIntegerField(default=25)
    teacher_name = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['level', 'name']

    def __str__(self):
        return f'{self.name} ({self.get_level_display()})'


class CertificateQuerySet(models.QuerySet):
    def active_only(self):
        return self.filter(is_active=True)

    def by_subject(self, subject_id):
        return self.filter(subject_id=subject_id)

    def by_level(self, level):
        return self.filter(level=level)

    def by_group(self, group_id):
        return self.filter(group_id=group_id)

    def by_score_range(self, min_score, max_score):
        return self.filter(score_ball__gte=min_score, score_ball__lte=max_score)

    def by_date_range(self, start, end):
        return self.filter(earned_month__gte=start, earned_month__lte=end)

    def high_performers(self):
        return self.filter(score_ball__gte=80)

    def featured_only(self):
        return self.filter(show_on_main_page=True)


class Certificate(models.Model):
    LEVEL_CHOICES = [('1', '1-Year'), ('2', '2-Year')]

    student_first_name = models.CharField(max_length=150)
    student_last_name = models.CharField(max_length=150)
    student_id = models.CharField(max_length=50, blank=True)
    group = models.ForeignKey(Group, on_delete=models.PROTECT, related_name='certificates')
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name='certificates')
    level = models.CharField(max_length=1, choices=LEVEL_CHOICES)
    score_ball = models.PositiveIntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    earned_month = models.DateField()
    show_on_main_page = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='certificates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    objects = CertificateQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['subject']),
            models.Index(fields=['level']),
            models.Index(fields=['group']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.get_full_name()} — {self.subject} ({self.score_ball})'

    def clean(self):
        if self.earned_month and self.earned_month > timezone.now().date():
            raise ValidationError('Earned month cannot be in the future.')
        if not self.student_first_name.strip() or not self.student_last_name.strip():
            raise ValidationError('Student name cannot be empty.')

    def get_full_name(self):
        return f'{self.student_first_name} {self.student_last_name}'.strip()

    def get_grade(self):
        s = self.score_ball
        if s >= 90:
            return 'A'
        if s >= 80:
            return 'B'
        if s >= 70:
            return 'C'
        if s >= 60:
            return 'D'
        return 'F'

    GRADE_COLORS = {'A': '#2E7D32', 'B': '#558B2F', 'C': '#F57F17', 'D': '#D84315', 'F': '#C62828'}

    def get_color_code(self):
        return self.GRADE_COLORS[self.get_grade()]

    def get_performance_level(self):
        if self.score_ball >= 80:
            return 'High performer'
        if self.score_ball >= 60:
            return 'Average'
        return 'Needs attention'

    def is_expired(self):
        return False  # certificates don't expire in this system; placeholder for future logic

    def get_similar_certificates(self):
        return Certificate.objects.filter(subject=self.subject, level=self.level).exclude(pk=self.pk)[:5]
