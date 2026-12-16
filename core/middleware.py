class NoCacheMiddleware:
    """
    Prevent browser caching and BFCache restoration for authenticated and auth pages
    so logged-out users cannot view protected pages via Back/Forward navigation.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Apply strict no-cache headers to all non-static HTML/dynamic responses
        if not request.path.startswith('/static/'):
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0, private'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'

        return response
