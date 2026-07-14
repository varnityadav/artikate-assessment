import contextvars

_current_tenant = contextvars.ContextVar('current_tenant', default=None)

def get_current_tenant():
    return _current_tenant.get()

class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant_id = request.headers.get('X-Tenant-ID')
        token = _current_tenant.set(tenant_id)
        
        try:
            response = self.get_response(request)
        finally:
            _current_tenant.reset(token)
            
        return response