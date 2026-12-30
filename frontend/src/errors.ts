import type { Dict } from './i18n';
/** Round 17: backend `detail` strings are English implementation text and
 *  must NEVER reach the screen. Every failure is mapped here to a calm
 *  EN/FA user message, keyed on the known backend details (read from
 *  backend/store/views.py + exceptions.py) and the HTTP status.
 *  Unknown details fall back by status, never to the raw text. */
type ApiLike = { status?: number; detail?: string; message?: string; name?: string; code?: string; params?: Record<string, unknown> };

/** Round 17 integration: stable backend `code` -> dictionary key.
 *  This is the primary path; the detail-regex RULES below stay only as
 *  a fallback for responses without a code (older caches/proxies). */
const CODE_KEYS: Record<string, keyof Dict> = {
  review_not_verified: 'errReviewNotVerified',
  review_order_not_delivered: 'errReviewNotDelivered',
  review_proof_incomplete: 'errReviewProofIncomplete',
  review_fields_required: 'errReview', review_too_long: 'errReview', invalid_rating: 'errReview',
  discount_expired: 'errDiscountExpired', discount_exhausted: 'errDiscountExhausted',
  discount_min_subtotal: 'errDiscountMin', invalid_discount_code: 'discountError',
  gift_card_expired: 'errGiftExpired', invalid_gift_card: 'giftError',
  login_locked: 'errLoginLocked', media_in_use: 'errMediaInUse',
  two_factor_password_required: 'errTwoFactorPassword',
  two_factor_code_required: 'errTwoFactor', two_factor_setup_required: 'errTwoFactor',
  two_factor_not_enabled: 'errTwoFactor', two_factor_challenge_expired: 'errCodeInvalid',
  two_factor_challenge_invalid: 'errCodeInvalid', invalid_code: 'errCodeInvalid',
  sample_not_orderable: 'sampleOrderError', custom_size_requires_custom_order: 'errCustomSizeOnly',
  order_velocity_limit: 'errOrderLimit', invalid_credentials: 'errCredentials',
  invalid_username_or_password: 'errCredentials', username_taken: 'errUsernameTaken',
  email_taken: 'errEmailTaken', invalid_username: 'errInvalidUsername',
  invalid_reset_link: 'errResetLink', invalid_password: 'errPasswordWeak',
  image_too_large: 'errFileLarge', file_too_large: 'errFileLarge',
  invalid_image_type: 'errImageType', invalid_image: 'errImage', image_required: 'errImage',
  image_dimensions_too_large: 'errImage', invalid_measurements: 'errMeasurement',
  measurement_out_of_range: 'errMeasurement', invalid_measurement: 'errMeasurement',
  measurement_required: 'errMeasurement', invalid_name_or_phone: 'requiredError',
  invalid_phone: 'phoneError', address_required: 'requiredError', name_required: 'requiredError',
  track_fields_required: 'requiredError', return_fields_required: 'requiredError',
  invalid_email: 'emailError', contact_required: 'emailError', insufficient_stock: 'stockError',
  invalid_size: 'errVariantChoice', invalid_color: 'errVariantChoice',
  payment_method_disabled: 'errPaymentUnavailable', invalid_payment_method: 'errPaymentUnavailable',
  loyalty_login_required: 'errSession', invalid_loyalty_points: 'errValidation',
  category_has_products: 'errCategoryBusy', invalid_status: 'errOrderState',
  invalid_status_transition: 'errOrderState', invalid_payment_status: 'errOrderState',
  order_refunded_final: 'errOrderState', order_paid_final: 'errOrderState',
  order_finance_conflict: 'errOrderState', order_cancelled_no_return: 'errReturnState',
  csv_required: 'errCsv', idempotency_conflict: 'errConflict',
  owner_only: 'errForbidden', staff_only: 'errForbidden', forbidden: 'errForbidden',
  session_revoked: 'errSession', invalid_refresh_token: 'errSession',
  refresh_required: 'errSession', unauthenticated: 'errSession',
  not_found: 'errNotFound', product_not_found: 'errNotFound', order_not_found: 'errNotFound',
  job_not_found: 'errNotFound', address_not_found: 'errNotFound',
  address_login_required: 'errSession', rate_limited: 'errRate',
  validation_error: 'errValidation', invalid_payload: 'errValidation',
  invalid_item: 'errValidation', invalid_product: 'errValidation',
  invalid_quantity: 'errValidation', items_required: 'errValidation',
  invalid_field: 'errValidation', field_out_of_range: 'errValidation',
  invalid_boolean: 'errValidation', invalid_note: 'errValidation',
  invalid_subtotal: 'errValidation', bad_request: 'errValidation',
  server_error: 'errServer', service_unavailable: 'errServer',
  job_already_ready: 'autoReady',
};
/** Fill {min}/{amount}/… placeholders from backend params. */
const fill = (msg: string, params?: Record<string, unknown>): string =>
  msg.replace(/\{(\w+)\}/g, (_, k: string) => {
    const v = params?.[k] ?? (k === 'min' ? params?.min_subtotal_afn : undefined);
    return v === undefined || v === null ? '' : String(v);
  }).replace(/\s{2,}/g, ' ').trim();
const RULES: [RegExp, keyof Dict][] = [
  [/sample design|sample.*cannot be ordered/i, 'sampleOrderError'],
  [/custom size is made-to-measure/i, 'errCustomSizeOnly'],
  [/too many orders/i, 'errOrderLimit'],
  [/invalid credentials|invalid username or password/i, 'errCredentials'],
  [/username taken/i, 'errUsernameTaken'],
  [/email already registered/i, 'errEmailTaken'],
  [/invalid username/i, 'errInvalidUsername'],
  [/invalid or expired link|invalid link/i, 'errResetLink'],
  [/challenge expired|invalid challenge|invalid code|current 2fa code|setup required|2fa is not enabled|2fa already enabled/i, 'errTwoFactor'],
  [/password required to (replace|disable)/i, 'errTwoFactorPassword'],
  [/password/i, 'errPasswordWeak'],
  [/image too large|file too large/i, 'errFileLarge'],
  [/image must be|invalid .* image/i, 'errImageType'],
  [/invalid image|image required|photo required|image dimensions/i, 'errImage'],
  [/measurement|out of range/i, 'errMeasurement'],
  [/valid name and phone|name required|code and phone required|order code, phone/i, 'requiredError'],
  [/city and address required/i, 'requiredError'],
  [/invalid email|email or phone required/i, 'emailError'],
  [/not enough stock/i, 'stockError'],
  [/invalid (color|size)/i, 'errVariantChoice'],
  [/invalid discount code/i, 'discountError'],
  [/invalid gift card/i, 'giftError'],
  [/payment.*not enabled|invalid payment method/i, 'errPaymentUnavailable'],
  [/login required for loyalty/i, 'errSession'],
  [/category still has products/i, 'errCategoryBusy'],
  [/cannot move order|refunded order|paid order cannot|invalid status|invalid payment_status|restock must/i, 'errOrderState'],
  [/cancelled orders cannot be returned/i, 'errReturnState'],
  [/csv/i, 'errCsv'],
  [/review too long|name and review required|rating 1-5/i, 'errReview'],
  [/idempotency-key already used/i, 'errConflict'],
  [/owner only|staff only|can only be changed by the owner|owner-only|password required to replace/i, 'errForbidden'],
  [/session revoked|invalid refresh token|refresh required/i, 'errSession'],
  [/not found/i, 'errNotFound'],
];
export function userError(ex: unknown, t: Dict): string {
  const e = (ex || {}) as ApiLike;
  const detail = String(e.detail || e.message || '');
  const status = typeof e.status === 'number' ? e.status : 0;
  if (status === 0 || /network|failed to fetch|load failed/i.test(detail)) return t.errNetwork;
  const byCode = e.code ? CODE_KEYS[e.code] : undefined;
  if (byCode) return fill(t[byCode], e.params);
  for (const [re, key] of RULES) if (re.test(detail)) return fill(t[key], e.params);
  if (status === 401) return t.errSession;
  if (status === 403) return t.errForbidden;
  if (status === 404) return t.errNotFound;
  if (status === 409) return t.errConflict;
  if (status === 429) return t.errRate;
  if (status >= 500) return t.errServer;
  if (status === 400 || status === 422) return t.errValidation;
  return t.error;
}
export const isNotFound = (ex: unknown): boolean => (ex as ApiLike)?.status === 404;
