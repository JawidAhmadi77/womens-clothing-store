import json, secrets, time
from .errors import code_for

# Paths whose responses are private even without an Authorization header
# (order tracking is authorised by code+phone in the query string).
_PRIVATE_PREFIXES = ('/api/v1/admin/', '/api/v1/auth/', '/api/v1/orders',
                     '/api/v1/custom-orders/', '/api/v1/returns/',
                     '/api/v1/cart/', '/django-admin/')


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        rid = request.headers.get('X-Request-Id', '')[:64] or secrets.token_hex(8)
        start = time.monotonic()
        resp = self.get_response(request)
        resp['X-Request-Id'] = rid
        resp['X-Response-Time-Ms'] = str(int((time.monotonic() - start) * 1000))
        resp.setdefault('Permissions-Policy',
                        'camera=(), microphone=(), geolocation=(), payment=()')
        resp.setdefault('Cross-Origin-Opener-Policy', 'same-origin')
        if request.path.startswith('/api/'):
            # API serves JSON + DB media images only; nothing may frame it
            # or load subresources from it. (Django admin keeps its own UI.)
            resp.setdefault('Content-Security-Policy',
                            "default-src 'none'; img-src 'self' data:; "
                            "frame-ancestors 'none'; base-uri 'none'")
            # Public product photos are embedded by the storefront origin;
            # everything else must not be embedded cross-origin.
            if request.path.startswith('/api/v1/media/'):
                resp.setdefault('Cross-Origin-Resource-Policy', 'cross-origin')
            # Private responses must never sit in a shared/browser cache:
            # admin, auth, orders, tracking (code+phone in URL). Public
            # catalogue GETs set their own Cache-Control and keep it.
            if 'Cache-Control' not in resp and (
                    request.headers.get('Authorization')
                    or request.path.startswith(_PRIVATE_PREFIXES)):
                resp['Cache-Control'] = 'private, no-store'
            vary = resp.get('Vary', '')
            for v in ('Authorization', 'Cookie'):
                if v.lower() not in vary.lower():
                    vary = f'{vary}, {v}' if vary else v
            resp['Vary'] = vary
            self._structure_error(resp)
        return resp

    @staticmethod
    def _structure_error(resp):
        """Add stable ``code`` (+``params``) to every JSON error body that
        lacks one, so the frontend can translate EN/FA by code. Legacy
        ``detail`` is always preserved as the fallback string."""
        if resp.status_code < 400 or getattr(resp, 'streaming', False):
            return
        if 'application/json' not in resp.get('Content-Type', ''):
            return
        # DRF responses carry .data (what API clients/tests read); plain
        # JsonResponse/HttpResponse only have content. Structure both.
        data = getattr(resp, 'data', None)
        if not isinstance(data, dict):
            try:
                data = json.loads(resp.content.decode('utf-8'))
            except Exception:
                return
        if not isinstance(data, dict) or 'code' in data:
            return
        detail = data.get('detail')
        if detail is None:
            # Serializer field errors: {field: [msgs]} — keep the fields,
            # add a translatable summary alongside.
            data = {'detail': 'validation failed', 'code': 'validation_error',
                    'fields': data}
        else:
            code, params = code_for(resp.status_code, detail)
            data['code'] = code
            if params and 'params' not in data:
                data['params'] = params
        if hasattr(resp, 'data'):
            resp.data = data
        body = json.dumps(data, ensure_ascii=False, default=str).encode('utf-8')
        resp.content = body
        if 'Content-Length' in resp:
            resp['Content-Length'] = str(len(body))
