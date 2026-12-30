"""JSON exception handler: malformed client input must be a 400, never a 500.

Every error body is structured for frontend i18n:
{detail, code, params?} — see store.errors. Serializer field errors keep
their per-field messages under ``fields``.
"""
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .errors import STATUS_CODES, code_for


def api_exception_handler(exc, context):
    resp = exception_handler(exc, context)
    if resp is not None:
        data = resp.data
        if isinstance(data, dict) and 'code' not in data:
            detail = data.get('detail')
            if detail is None:
                resp.data = {'detail': 'validation failed',
                             'code': 'validation_error', 'fields': data}
            else:
                code, params = code_for(resp.status_code, str(detail))
                # DRF's own codes win for auth/throttle/parse failures.
                drf_code = getattr(detail, 'code', None)
                if resp.status_code == 429:
                    code = 'rate_limited'
                    wait = getattr(exc, 'wait', None)
                    if wait is not None:
                        data['retry_after_seconds'] = int(wait) + 1
                elif drf_code in ('not_authenticated', 'authentication_failed',
                                  'permission_denied', 'method_not_allowed',
                                  'parse_error', 'unsupported_media_type',
                                  'not_found', 'throttled'):
                    code = drf_code
                data['code'] = code
                if params:
                    data.setdefault('params', params)
        return resp
    if isinstance(exc, Http404):
        return Response({'detail': 'not found', 'code': 'not_found'},
                        status=status.HTTP_404_NOT_FOUND)
    if isinstance(exc, DjangoValidationError):
        return Response({'detail': ' '.join(exc.messages),
                         'code': 'validation_error'},
                        status=status.HTTP_400_BAD_REQUEST)
    # Wrong types / missing keys / DB constraint hits from client payloads
    # (e.g. items as a dict, qty as text, pk as text, duplicate code race).
    if isinstance(exc, (ValueError, TypeError, KeyError, AttributeError, IntegrityError)):
        return Response({'detail': 'invalid request', 'code': 'invalid_request'},
                        status=status.HTTP_400_BAD_REQUEST)
    return None  # genuine server error: let Django return 500 + log it
