from django.contrib.auth import login, logout, get_user_model
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views import View

from .forms import EmailLoginForm, OTPVerifyForm
from .services import send_otp, verify_otp, is_rate_limited, log_attempt

User = get_user_model()


class LoginView(View):
    template_name = 'authentication/login.html'

    def get(self, request):
        return render(request, self.template_name, {'form': EmailLoginForm()})

    def post(self, request):
        form = EmailLoginForm(request.POST)
        if not form.is_valid():
            return render(request, self.template_name, {'form': form})

        email = form.cleaned_data['email'].lower()

        if is_rate_limited(email):
            messages.error(request, 'Too many attempts. Try again in an hour.')
            return render(request, self.template_name, {'form': form})

        user = User.objects.filter(email=email, is_active=True).first()
        if not user:
            messages.error(request, 'No account found with this email.')
            log_attempt(email, request, success=False)
            return render(request, self.template_name, {'form': form})

        send_otp(user, request)
        request.session['pending_user_id'] = user.id
        messages.success(request, 'A login code was sent to your email (check the terminal in dev mode).')
        return redirect('authentication:verify_otp')


class OTPVerifyView(View):
    template_name = 'authentication/verify_otp.html'

    def get(self, request):
        if not request.session.get('pending_user_id'):
            return redirect('authentication:login')
        return render(request, self.template_name, {'form': OTPVerifyForm()})

    def post(self, request):
        user_id = request.session.get('pending_user_id')
        if not user_id:
            return redirect('authentication:login')

        user = User.objects.filter(id=user_id).first()
        form = OTPVerifyForm(request.POST)

        if form.is_valid() and user and verify_otp(user, form.cleaned_data['code']):
            login(request, user)
            del request.session['pending_user_id']
            log_attempt(user.email, request, success=True)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('certificates:dashboard')

        messages.error(request, 'Invalid or expired code.')
        if user:
            log_attempt(user.email, request, success=False)
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('authentication:login')
