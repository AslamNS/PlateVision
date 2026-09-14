from django.shortcuts import redirect
from django.urls import reverse

class PreventAuthenticatedUserMiddleware:
    """
    Middleware that prevents authenticated users from accessing
    certain views like registration and login when they're logged in.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Define the URLs you want to restrict for logged-in users
        restricted_urls = [reverse('register'), reverse('login')]

        # Check if the user is authenticated and trying to access a restricted URL
        if request.user.is_authenticated and request.path in restricted_urls:
            return redirect('index')  # Redirect to the home page or another view

        response = self.get_response(request)
        return response
