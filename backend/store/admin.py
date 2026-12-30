from django.contrib import admin
from . import models as m

class NoPashtoAdmin(admin.ModelAdmin):
    # EN + Dari only: Pashto (_ps) fields are never exposed, even in admin.
    def get_exclude(self, request, obj=None):
        exclude = list(super().get_exclude(request, obj) or [])
        exclude += [f.name for f in self.model._meta.fields if f.name.endswith('_ps')]
        return exclude
    def has_delete_permission(self, request, obj=None):
        # Deletes are owner work everywhere in Django admin too.
        return bool(request.user and request.user.is_superuser)

class OrderAdmin(NoPashtoAdmin):
    list_display = ('code', 'customer_name', 'phone', 'status', 'payment_status', 'total_afn', 'created_at')
    list_filter = ('status', 'payment_status', 'payment_method')
    search_fields = ('code', 'customer_name', 'phone')
    # Status/payment transitions must go through the API (restock, ledger,
    # finance restore). Django admin is read-only for money + state so it
    # cannot bypass those invariants.
    readonly_fields = ('code', 'customer_name', 'phone', 'email', 'city', 'address',
                       'payment_method', 'status', 'payment_status',
                       'subtotal_afn', 'discount_afn', 'delivery_fee_afn', 'total_afn',
                       'discount_code', 'gift_card_code', 'gift_card_afn',
                       'loyalty_redeemed', 'loyalty_earned', 'loyalty_awarded',
                       'idempotency_key', 'idempotency_fingerprint', 'financially_restored',
                       'stock_restored', 'reservation_released', 'reserved_until',
                       'user', 'created_at')
    def has_add_permission(self, request):
        return False

class ProductAdmin(NoPashtoAdmin):
    list_display = ('slug', 'sku', 'name_en', 'price_afn', 'stock', 'active', 'featured', 'is_sample')
    list_filter = ('active', 'featured', 'is_sample', 'category')
    search_fields = ('slug', 'sku', 'name_en', 'name_fa')
    readonly_fields = ('created_at', 'updated_at')
    def get_readonly_fields(self, request, obj=None):
        fields = list(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser:
            # Staff may edit copy/photos; price/sample/stock are owner work.
            fields += ['price_afn', 'compare_at_afn', 'is_sample', 'stock', 'low_stock_threshold']
        return fields

class OwnerMoneyAdmin(NoPashtoAdmin):
    # Gift cards / discount codes: staff look, owner mutates.
    def has_add_permission(self, request):
        return bool(request.user and request.user.is_superuser)
    def has_change_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)
    def has_delete_permission(self, request, obj=None):
        return bool(request.user and request.user.is_superuser)

class GiftCardAdmin(OwnerMoneyAdmin):
    list_display = ('code', 'amount_afn', 'balance_afn', 'active')
    readonly_fields = ('balance_afn', 'created_at')

class DiscountAdmin(OwnerMoneyAdmin):
    list_display = ('code', 'percent', 'active', 'max_uses', 'used')
    readonly_fields = ('used',)

class PaymentRecordAdmin(NoPashtoAdmin):
    list_display = ('id', 'order', 'kind', 'amount_afn', 'method', 'restock', 'created_at')
    list_filter = ('kind', 'method')
    readonly_fields = ('order', 'kind', 'amount_afn', 'method', 'actor', 'note', 'restock', 'created_at')
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

class ReviewAdmin(NoPashtoAdmin):
    list_display = ('id', 'product', 'author_name', 'rating', 'approved', 'verified_purchase', 'created_at')
    list_filter = ('approved', 'verified_purchase')
    # Verification is server-derived from the delivered order; Django
    # admin must not become a side door around verified-purchase rules.
    readonly_fields = ('product', 'author_name', 'rating', 'text', 'user',
                       'order', 'verified_purchase', 'created_at', 'updated_at')
    def get_readonly_fields(self, request, obj=None):
        fields = list(super().get_readonly_fields(request, obj))
        if obj is not None and not obj.verified_purchase:
            fields.append('approved')  # unverified: delete only, never approve
        return fields
    def has_add_permission(self, request):
        return False

for model, cls in [(m.Category, NoPashtoAdmin), (m.Product, ProductAdmin),
                   (m.SiteSettings, NoPashtoAdmin), (m.DiscountCode, DiscountAdmin),
                   (m.Order, OrderAdmin), (m.CustomOrder, NoPashtoAdmin),
                   (m.Review, ReviewAdmin), (m.GiftCard, GiftCardAdmin),
                   (m.PaymentRecord, PaymentRecordAdmin),
                   (m.ReturnRequest, NoPashtoAdmin), (m.StockNotify, NoPashtoAdmin)]:
    admin.site.register(model, cls)
# Deliberately not registered: TotpDevice (secrets), UserSession,
# MediaAsset (binary), LoyaltyAccount, AuditLog, EmailOutbox (bodies may
# hold reset links — use the owner-only API list, which never shows bodies),
# EmailClaim, LoginThrottle (lockout state), GenerationJob (API only).
