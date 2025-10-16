class NoCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # for login, logout, or any authenticated view
        if request.path in ['/login/', '/logout/'] or request.user.is_authenticated:
            response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response['Pragma']        = 'no-cache'
            response['Expires']       = '0'
        return response