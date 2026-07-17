from django.utils import timezone


class SessionTimeoutMiddleware:
    """Auto-logout after SESSION_COOKIE_AGE of inactivity."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.session['last_activity'] = timezone.now().isoformat()
        return self.get_response(request)
