from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from apps.authentication.decorators import require_role
from .models import Certificate, Subject, Group
from .forms import CertificateForm, CertificateFilterForm


@login_required
def dashboard(request):
    certs = Certificate.objects.active_only()
    today = timezone.now().date()
    this_month = certs.filter(earned_month__year=today.year, earned_month__month=today.month)

    context = {
        'total_certificates': certs.count(),
        'this_month_count': this_month.count(),
        'average_score': certs.aggregate(avg=Avg('score_ball'))['avg'] or 0,
        'by_subject': certs.values('subject__name', 'subject__color_code').annotate(count=Count('id')).order_by('-count'),
        'top_groups': certs.values('group__name').annotate(avg_score=Avg('score_ball'), count=Count('id')).order_by('-avg_score')[:5],
        'recent': certs[:8],
    }
    return render(request, 'certificates/dashboard.html', context)


@login_required
def certificate_list(request):
    filter_form = CertificateFilterForm(request.GET or None)
    certs = Certificate.objects.active_only().select_related('subject', 'group')

    if filter_form.is_valid():
        cd = filter_form.cleaned_data
        if cd.get('subject'):
            certs = certs.filter(subject=cd['subject'])
        if cd.get('group'):
            certs = certs.filter(group=cd['group'])
        if cd.get('level'):
            certs = certs.filter(level=cd['level'])
        if cd.get('min_score') is not None:
            certs = certs.filter(score_ball__gte=cd['min_score'])
        if cd.get('max_score') is not None:
            certs = certs.filter(score_ball__lte=cd['max_score'])
        if cd.get('search'):
            certs = certs.filter(student_first_name__icontains=cd['search']) | certs.filter(student_last_name__icontains=cd['search'])

    paginator = Paginator(certs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'certificates/list.html', {'page_obj': page_obj, 'filter_form': filter_form})


@login_required
@require_role('SUPER_ADMIN', 'EDITOR')
def certificate_create(request):
    if request.method == 'POST':
        form = CertificateForm(request.POST)
        if form.is_valid():
            cert = form.save(commit=False)
            cert.created_by = request.user
            cert.save()
            messages.success(request, 'Certificate created.')
            return redirect('certificates:list')
    else:
        form = CertificateForm()
    return render(request, 'certificates/form.html', {'form': form, 'title': 'New Certificate'})


@login_required
@require_role('SUPER_ADMIN', 'EDITOR')
def certificate_edit(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    if request.user.role == 'EDITOR' and cert.created_by_id != request.user.id:
        messages.error(request, 'You can only edit certificates you created.')
        return redirect('certificates:list')

    if request.method == 'POST':
        form = CertificateForm(request.POST, instance=cert)
        if form.is_valid():
            form.save()
            messages.success(request, 'Certificate updated.')
            return redirect('certificates:list')
    else:
        form = CertificateForm(instance=cert)
    return render(request, 'certificates/form.html', {'form': form, 'title': 'Edit Certificate'})


@login_required
@require_role('SUPER_ADMIN')
def certificate_delete(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    if request.method == 'POST':
        cert.is_active = False
        cert.save()
        messages.success(request, 'Certificate deleted.')
        return redirect('certificates:list')
    return render(request, 'certificates/confirm_delete.html', {'certificate': cert})


@login_required
def certificate_detail(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    return render(request, 'certificates/detail.html', {'certificate': cert})
