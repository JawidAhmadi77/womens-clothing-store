"""Structured API errors for frontend i18n.

Every error response carries, additively to the legacy ``detail`` string:
  {"detail": <human EN fallback>, "code": <stable machine code>,
   "params": {...}}            # params only when present

The frontend translates by ``code`` (+ ``params`` interpolation) into
EN/FA and falls back to ``detail``. Codes are stable API contract:
never rename one; add new codes instead.
"""
import re
from rest_framework.response import Response

# Legacy detail strings (158 call sites) -> stable codes. The middleware
# fills these in for any error response that did not set a code itself,
# so coverage is total without touching every call site. New/changed
# call sites should use err() with an explicit code.
DETAIL_CODES = {
    'not found': 'not_found',
    'invalid payload': 'invalid_payload',
    'invalid email': 'invalid_email',
    'bad item': 'invalid_item',
    'valid name and phone required': 'invalid_name_or_phone',
    'invalid code': 'invalid_code',
    'bad measurements': 'invalid_measurements',
    'invalid status': 'invalid_status',
    'invalid gift card': 'invalid_gift_card',
    'invalid discount code': 'invalid_discount_code',
    'email already registered': 'email_taken',
    'username taken': 'username_taken',
    'invalid credentials': 'invalid_credentials',
    'rating 1-5': 'invalid_rating',
    'product not found': 'product_not_found',
    'bad product': 'invalid_product',
    'bad qty': 'invalid_quantity',
    'bad pagination': 'invalid_pagination',
    'bad price': 'invalid_price_filter',
    'items required': 'items_required',
    'city and address required': 'address_required',
    'bad size': 'invalid_size',
    'bad color': 'invalid_color',
    'invalid payment method': 'invalid_payment_method',
    'bank payment not enabled': 'payment_method_disabled',
    'western union not enabled': 'payment_method_disabled',
    'invalid Idempotency-Key': 'invalid_idempotency_key',
    'Idempotency-Key already used with a different order': 'idempotency_conflict',
    'bad loyalty points': 'invalid_loyalty_points',
    'login required for loyalty points': 'loyalty_login_required',
    'code and phone required': 'track_fields_required',
    'name and review required': 'review_fields_required',
    'review too long': 'review_too_long',
    'invalid username': 'invalid_username',
    'invalid username or password': 'invalid_username_or_password',
    'invalid link': 'invalid_reset_link',
    'invalid or expired link': 'invalid_reset_link',
    'invalid password': 'invalid_password',
    'email or phone required': 'contact_required',
    'bad subtotal': 'invalid_subtotal',
    'owner only': 'owner_only',
    'staff only': 'staff_only',
    'image required': 'image_required',
    'photo required': 'image_required',
    'invalid image file': 'invalid_image',
    'image too large (max 8MB)': 'image_too_large',
    'image must be JPG, PNG or WebP': 'invalid_image_type',
    'image dimensions too large': 'image_dimensions_too_large',
    'refresh required': 'refresh_required',
    'invalid refresh token': 'invalid_refresh_token',
    'session revoked': 'session_revoked',
    'challenge expired, log in again': 'two_factor_challenge_expired',
    'invalid challenge': 'two_factor_challenge_invalid',
    'setup required first': 'two_factor_setup_required',
    '2FA is not enabled': 'two_factor_not_enabled',
    'password required to replace 2FA': 'two_factor_password_required',
    'current 2FA code required to replace 2FA': 'two_factor_code_required',
    'order code, phone, kind and reason required': 'return_fields_required',
    'order not found': 'order_not_found',
    'cancelled orders cannot be returned': 'order_cancelled_no_return',
    'session_key and items required': 'cart_fields_required',
    'ids required': 'ids_required',
    'bad ids': 'invalid_ids',
    'nothing to update': 'nothing_to_update',
    'csv required': 'csv_required',
    'file too large (max 2MB)': 'file_too_large',
    'valid visitor_id required': 'invalid_visitor_id',
    'invalid visitor_id': 'invalid_visitor_id',
    'invalid event type': 'invalid_event_type',
    'invalid path': 'invalid_path',
    'invalid referrer': 'invalid_referrer',
    'valid https endpoint and keys required': 'invalid_push_subscription',
    'subscription keys required': 'invalid_push_subscription',
    'name required': 'name_required',
    'price required': 'price_required',
    'no category exists yet': 'no_category',
    'job not found': 'job_not_found',
    'category still has products — move or delete them first': 'category_has_products',
    'category still has products': 'category_has_products',
    'invalid payment_status': 'invalid_payment_status',
    'invalid note': 'invalid_note',
    'restock must be true or false': 'invalid_restock',
    'payment_status can only be changed by the owner': 'owner_only',
    'a refunded order cannot be un-refunded; create a new order': 'order_refunded_final',
    'a paid order cannot go back to unpaid; refund it instead': 'order_paid_final',
    'bulk repricing / sample flag is owner-only': 'owner_only',
    'already sent; body was redacted and cannot be resent': 'email_already_sent',
    'newsletter signup rows are not emails': 'not_an_email',
    'source asset not found': 'source_asset_not_found',
    'invalid request': 'invalid_request',
    'validation failed': 'validation_error',
}

# Parameterised legacy details: (regex, code, param names in group order)
DETAIL_PATTERNS = [
    (r'^not enough stock for (.+)$', 'insufficient_stock', ('product',)),
    (r'^not enough variant stock.*$', 'insufficient_stock', ()),
    (r'^invalid size for (.+)$', 'invalid_size', ('product',)),
    (r'^invalid color for (.+)$', 'invalid_color', ('product',)),
    (r'^product (\d+) not found$', 'product_not_found', ('product_id',)),
    (r'^(.+) is a sample design and cannot be ordered yet$', 'sample_not_orderable', ('product',)),
    (r'^Custom size is made-to-measure only.*$', 'custom_size_requires_custom_order', ()),
    (r'^too many orders for this phone number.*$', 'order_velocity_limit', ()),
    (r'^cannot move order from (\w+) to (\w+)$', 'invalid_status_transition', ('from_status', 'to_status')),
    (r'^measurement (\w+) out of range$', 'measurement_out_of_range', ('field',)),
    (r'^bad measurement (\w+)$', 'invalid_measurement', ('field',)),
    (r'^bad (\w+)$', 'invalid_field', ('field',)),
    (r'^(\w+) out of range$', 'field_out_of_range', ('field',)),
    (r'^(\w+) must be true or false$', 'invalid_boolean', ('field',)),
    (r'^(\w+) can only be changed by the owner$', 'owner_only', ('field',)),
    (r'^invalid (\w+) image$', 'invalid_image', ('field',)),
    (r'^(\w+) photo required$', 'image_required', ('field',)),
    (r'^give at least one measurement.*$', 'measurement_required', ()),
]

STATUS_CODES = {
    400: 'bad_request', 401: 'unauthenticated', 403: 'forbidden',
    404: 'not_found', 405: 'method_not_allowed', 409: 'conflict',
    413: 'payload_too_large', 415: 'unsupported_media_type',
    429: 'rate_limited', 500: 'server_error', 503: 'service_unavailable',
}


def code_for(status, detail):
    """Stable code (+params) for a legacy detail string."""
    detail = str(detail or '')
    if detail in DETAIL_CODES:
        return DETAIL_CODES[detail], {}
    for pattern, code, names in DETAIL_PATTERNS:
        m = re.match(pattern, detail)
        if m:
            return code, {n: g for n, g in zip(names, m.groups())}
    return STATUS_CODES.get(int(status), 'error'), {}


def err(detail, code, status=400, params=None):
    body = {'detail': detail, 'code': code}
    if params:
        body['params'] = params
    return Response(body, status=status)
