from django import forms
from .models import Certificate, Subject, Group


class CertificateForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = [
            'student_first_name', 'student_last_name', 'student_id',
            'group', 'subject', 'level', 'score_ball', 'earned_month',
            'show_on_main_page', 'description',
        ]
        widgets = {
            'student_first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'student_last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'student_id': forms.TextInput(attrs={'class': 'form-control'}),
            'group': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'level': forms.Select(attrs={'class': 'form-select'}),
            'score_ball': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'earned_month': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'show_on_main_page': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class CertificateFilterForm(forms.Form):
    subject = forms.ModelChoiceField(queryset=Subject.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    group = forms.ModelChoiceField(queryset=Group.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    level = forms.ChoiceField(choices=[('', 'All levels')] + Certificate.LEVEL_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    min_score = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min'}))
    max_score = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max'}))
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search by name...'}))
