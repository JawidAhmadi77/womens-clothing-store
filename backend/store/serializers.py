import re
from rest_framework import serializers
from .models import *

PHONE_RE = re.compile(r'^\+[0-9]{7,15}$|^[0-9]{7,15}$')

def valid_phone(v):
    # Normalize separators away so velocity limits / tracking / returns all
    # match the same stored form however the customer typed it.
    v = re.sub(r'[\s()\-.]', '', str(v or '').strip())
    if not PHONE_RE.match(v):
        return None
    digits = v.lstrip('+')
    if len(set(digits)) < 2:  # 0000000 / 1111111 are not real numbers
        return None
    return v

def _str_list(v, field, max_items=30, max_len=60):
    if not isinstance(v, list) or len(v) > max_items or any(not isinstance(x, str) or not x.strip() or len(x.strip()) > max_len for x in v):
        raise serializers.ValidationError(f'{field} must be a list of short strings')
    return [x.strip() for x in v]

def _code(v, min_len, label, instance=None):
    v = str(v or '').strip().upper()
    if instance is not None and v == instance.code:
        return v  # legacy short code may stay on update; only creation is strict
    if len(v) < min_len or not re.match(r'^[A-Z0-9][A-Z0-9-]*$', v) or len(set(v.replace('-', ''))) < 4:
        raise serializers.ValidationError(f'{label} code must be at least {min_len} characters (letters/digits/-) with real variety')
    return v

class CategoryS(serializers.ModelSerializer):
    class Meta: model = Category; exclude = ['name_ps']
    def validate_slug(self, v):
        v = str(v).strip().lower()
        if not re.match(r'^[a-z0-9-]{2,50}$', v): raise serializers.ValidationError('invalid slug')
        return v
    def validate(self, attrs):
        for f in ('name_en', 'name_fa'):
            val = attrs.get(f, getattr(self.instance, f, ''))
            if not str(val or '').strip(): raise serializers.ValidationError(f'{f} required')
        return attrs

class ProductS(serializers.ModelSerializer):
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    image_cdn_url = serializers.SerializerMethodField(); worn_cdn_url = serializers.SerializerMethodField()
    def _cdn(self, url):
        base = getattr(self, '_cdn_base', None)
        if base is None:
            base = (self.context.get('cdn_base') if self.context else None)
            if base is None: base = SiteSettings.load().image_cdn_base or ''
            base = base.rstrip('/'); self._cdn_base = base
        return base + url if base and url.startswith('/') else url
    def get_image_cdn_url(self, o): return self._cdn(o.image_url)
    def get_worn_cdn_url(self, o): return self._cdn(o.worn_image_url)
    avg_rating = serializers.SerializerMethodField(); review_count = serializers.SerializerMethodField()
    likes = serializers.SerializerMethodField()
    variants = serializers.JSONField(required=False)
    def to_representation(self, o):
        data = super().to_representation(o)
        # Stored variants win; sample /images/ products synthesize theirs
        # from colors + generated paths so colour/360 works pre-real-data.
        data['variants'] = effective_variants(o)
        req = self.context.get('request') if self.context else None
        is_staff = bool(req and getattr(req, 'user', None) and req.user.is_authenticated and req.user.is_staff)
        if not is_staff:
            data.pop('low_stock_threshold', None)  # internal ops detail
        return data
    def get_likes(self, o):
        if hasattr(o, '_likes'): return o._likes or 0
        return o.likes.count()
    class Meta: model = Product; exclude = ['name_ps', 'desc_ps']
    def get_avg_rating(self, o):
        if hasattr(o, '_avg'):
            return round(o._avg, 1) if o._avg is not None else None
        r = [x.rating for x in o.reviews.all() if x.approved and x.verified_purchase]
        return round(sum(r) / len(r), 1) if r else None
    def get_review_count(self, o):
        if hasattr(o, '_rc'): return o._rc
        return sum(1 for x in o.reviews.all() if x.approved and x.verified_purchase)
    def validate_slug(self, v):
        v = str(v).strip().lower()
        if not re.match(r'^[a-z0-9][a-z0-9-]{1,79}$', v):
            raise serializers.ValidationError('slug must be 2-80 chars: lowercase letters, digits, hyphens')
        return v
    def validate_sku(self, v):
        v = str(v or '').strip().upper()
        if v:
            if not re.match(r'^[A-Z0-9][A-Z0-9._-]{1,63}$', v):
                raise serializers.ValidationError('invalid sku')
            qs = Product.objects.filter(sku__iexact=v)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError('sku already in use')
        return v
    def validate_variants(self, v):
        if v is None:
            return []
        if not isinstance(v, list) or len(v) > 20:
            raise serializers.ValidationError('variants must be a list of at most 20 colourways')
        seen = set(); out = []
        for item in v:
            if not isinstance(item, dict):
                raise serializers.ValidationError('each variant must be an object')
            color_en = str(item.get('color_en') or '').strip()
            if not color_en or len(color_en) > 60:
                raise serializers.ValidationError('variant color_en required (max 60 chars)')
            if color_en.lower() in seen:
                raise serializers.ValidationError(f'duplicate variant colour {color_en}')
            seen.add(color_en.lower())
            hexv = str(item.get('hex') or '').strip()
            if hexv and not re.match(r'^#[0-9a-fA-F]{6}$', hexv):
                raise serializers.ValidationError('variant hex must look like #701627')
            row = {'color_en': color_en,
                   'color_fa': str(item.get('color_fa') or color_en).strip()[:60],
                   'hex': hexv or COLOR_HEX.get(color_en.lower(), '#e8c8c4')}
            for f in ('card_url', 'worn_url', 'side_url', 'back_url'):
                row[f] = self._url(str(item.get(f) or '')[:500])
            raw_stock = item.get('size_stock', item.get('sizes', {}))
            if raw_stock is None:
                raw_stock = {}
            if not isinstance(raw_stock, dict) or len(raw_stock) > 30:
                raise serializers.ValidationError('variant size_stock must be an object {size: stock}')
            size_stock = {}
            for size, qty in raw_stock.items():
                size = str(size).strip()
                if not size or len(size) > 40 or size.lower() == 'custom':
                    raise serializers.ValidationError('variant sizes cannot include Custom (custom orders only)')
                if type(qty) is not int or not (0 <= qty <= 1_000_000):
                    raise serializers.ValidationError('variant size_stock values must be integers >= 0')
                size_stock[size] = qty
            row['size_stock'] = size_stock
            out.append(row)
        return out
    def validate_sizes(self, v): return _str_list(v, 'sizes')
    def validate_colors(self, v): return _str_list(v, 'colors')
    def validate_frames(self, v): return _str_list(v, 'frames', max_items=60, max_len=500)
    def validate_price_afn(self, v):
        if not (1 <= v <= 100_000_000): raise serializers.ValidationError('price_afn must be > 0')
        return v
    def validate_stock(self, v):
        if not (0 <= v <= 1_000_000): raise serializers.ValidationError('stock out of range')
        return v
    def _url(self, v):
        v = str(v or '').strip()
        if v and not (v.startswith('/') or v.startswith('https://')):
            raise serializers.ValidationError('image URL must be https:// or a site path')
        return v
    def validate_image_url(self, v): return self._url(v)
    def validate_worn_image_url(self, v): return self._url(v)
    def validate_video_url(self, v): return self._url(v)
    def validate(self, attrs):
        price = attrs.get('price_afn', getattr(self.instance, 'price_afn', None))
        compare = attrs.get('compare_at_afn', getattr(self.instance, 'compare_at_afn', None))
        if compare is not None and price is not None and compare < price:
            raise serializers.ValidationError('compare_at_afn cannot be below price_afn')
        # Publish guard (backend, not just the admin UI): a real product
        # may only go/stay newly-active with both card and worn photos.
        # Unrelated patches to an already-active legacy row are not blocked.
        active = attrs.get('active', getattr(self.instance, 'active', True))
        is_sample = attrs.get('is_sample', getattr(self.instance, 'is_sample', False))
        if active and not is_sample and (self.instance is None or 'active' in attrs):
            image = attrs.get('image_url', getattr(self.instance, 'image_url', ''))
            worn = attrs.get('worn_image_url', getattr(self.instance, 'worn_image_url', ''))
            if not str(image or '').strip() or not str(worn or '').strip():
                raise serializers.ValidationError(
                    'a real design needs both a card photo and a worn photo before it can be published')
        variants = attrs.get('variants')
        if variants:
            # Keep legacy colors/sizes in sync so filters keep working.
            if not attrs.get('colors'):
                attrs['colors'] = [v['color_en'] for v in variants]
            if not attrs.get('sizes'):
                sizes = []
                for v in variants:
                    for s in (v.get('size_stock') or {}):
                        if s not in sizes:
                            sizes.append(s)
                if sizes:
                    attrs['sizes'] = sizes
        return attrs

class SettingsS(serializers.ModelSerializer):
    class Meta: model = SiteSettings; exclude = ['delivery_note_ps', 'payment_instructions_ps']
    def _https(self, v):
        v = str(v or '').strip()
        if v and not v.startswith('https://'): raise serializers.ValidationError('URL must start with https://')
        return v
    def validate_facebook_url(self, v): return self._https(v)
    def validate_telegram_url(self, v): return self._https(v)
    def validate_image_cdn_base(self, v): return self._https(v).rstrip('/')
    def validate(self, attrs):
        lo = attrs.get('delivery_days_min', getattr(self.instance, 'delivery_days_min', 0)) or 0
        hi = attrs.get('delivery_days_max', getattr(self.instance, 'delivery_days_max', 0)) or 0
        if (lo or hi) and not (1 <= lo <= hi <= 365):
            raise serializers.ValidationError('delivery days must satisfy 1 <= min <= max (or both 0 = not shown)')
        if 'business_name' in attrs and not str(attrs['business_name'] or '').strip():
            raise serializers.ValidationError('business_name required')
        wa = str(attrs.get('whatsapp_number') or '').strip() if 'whatsapp_number' in attrs else ''
        if wa and not valid_phone(wa):
            raise serializers.ValidationError('whatsapp_number must be a valid phone number')
        for f in ('delivery_fee_afn', 'usd_rate_afn', 'eur_rate_afn', 'free_delivery_threshold_afn'):
            v = attrs.get(f, getattr(self.instance, f, 0)) or 0
            if not (0 <= v <= 10_000_000): raise serializers.ValidationError(f'{f} out of range')
        return attrs

class OrderItemS(serializers.ModelSerializer):
    product_slug = serializers.CharField(source='product.slug', read_only=True)
    class Meta: model = OrderItem; fields = ['product', 'product_slug', 'product_name', 'size', 'color', 'qty', 'unit_price_afn']
class OrderHistoryS(serializers.ModelSerializer):
    class Meta: model = OrderStatusHistory; fields = ['from_status', 'to_status', 'note', 'created_at']
class PaymentRecordS(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.username', read_only=True, default='')
    class Meta:
        model = PaymentRecord
        fields = ['id', 'kind', 'amount_afn', 'method', 'actor_name', 'note', 'restock', 'created_at']
        read_only_fields = fields
class OrderS(serializers.ModelSerializer):
    items = OrderItemS(many=True, read_only=True); history = OrderHistoryS(many=True, read_only=True)
    payments = PaymentRecordS(many=True, read_only=True)
    class Meta:
        model = Order; exclude = ['idempotency_key', 'idempotency_fingerprint', 'financially_restored', 'stock_restored', 'reservation_released']
        read_only_fields = ['id', 'code', 'customer_name', 'phone', 'email', 'city', 'address', 'payment_method', 'subtotal_afn', 'discount_afn', 'delivery_fee_afn', 'total_afn', 'discount_code', 'gift_card_code', 'gift_card_afn', 'loyalty_redeemed', 'loyalty_earned', 'loyalty_awarded', 'reserved_until', 'user', 'created_at']
class CustomOrderS(serializers.ModelSerializer):
    reference_image = serializers.SerializerMethodField()
    class Meta:
        model = CustomOrder; exclude = ['reference_image_url']
        read_only_fields = ['id', 'user', 'code', 'customer_name', 'phone', 'category', 'description', 'measurements', 'created_at']
    def to_representation(self, o):
        data = super().to_representation(o)
        req = self.context.get('request') if self.context else None
        is_staff = bool(req and getattr(req, 'user', None) and req.user.is_authenticated and req.user.is_staff)
        if not is_staff:
            data.pop('admin_note', None)  # internal note, never customer-facing
        return data
    def get_reference_image(self, o):
        url = o.reference_image_url or (o.reference_image.url if o.reference_image else None)
        if not url: return None
        req = self.context.get('request') if self.context else None
        is_staff = bool(req and getattr(req, 'user', None) and req.user.is_authenticated and req.user.is_staff)
        if is_staff and '/media/' in url and url.endswith('/'):
            # Customer reference photos are private (staff JWT), but a plain
            # browser link cannot send the header. Hand staff a short-lived
            # signed URL instead; it expires in an hour and names one asset.
            from django.core import signing
            key = url.rstrip('/').rsplit('/', 1)[-1]
            url = f"{url}?t={signing.dumps(key, salt='wc-media')}"
        return req.build_absolute_uri(url) if req and url.startswith('/') else url
class ReviewS(serializers.ModelSerializer):
    order_code = serializers.CharField(source='order.code', read_only=True, default='')
    product_slug = serializers.CharField(source='product.slug', read_only=True)
    product_name = serializers.CharField(source='product.name_en', read_only=True)
    class Meta:
        model = Review
        fields = ['id', 'product', 'product_slug', 'product_name', 'author_name',
                  'rating', 'text', 'approved', 'verified_purchase', 'order_code',
                  'user', 'created_at', 'updated_at']
        # approved is the only admin-writable field; verified_purchase is
        # set by the server from the delivered order, never by a client.
        read_only_fields = ['id', 'product', 'author_name', 'rating', 'text',
                            'verified_purchase', 'order_code', 'user',
                            'created_at', 'updated_at']
    def to_representation(self, o):
        data = super().to_representation(o)
        req = self.context.get('request') if self.context else None
        is_staff = bool(req and getattr(req, 'user', None) and req.user.is_authenticated and req.user.is_staff)
        if not is_staff:
            # Order code is half of the tracking credential — admin only.
            data.pop('order_code', None); data.pop('user', None)
        return data
class DiscountS(serializers.ModelSerializer):
    class Meta: model = DiscountCode; fields = '__all__'; read_only_fields = ['used']
    def validate_percent(self, v):
        if not (1 <= v <= 90): raise serializers.ValidationError('percent must be 1-90')
        return v
    def validate_code(self, v): return _code(v, 8, 'discount', self.instance)
    def validate_max_uses(self, v):
        if not (0 <= v <= 1_000_000): raise serializers.ValidationError('max_uses out of range')
        return v
    def validate_min_subtotal_afn(self, v):
        if not (0 <= v <= 100_000_000): raise serializers.ValidationError('min_subtotal_afn out of range')
        return v
class AddressS(serializers.ModelSerializer):
    class Meta: model = Address; fields = '__all__'; read_only_fields = ['id', 'user', 'created_at']
    def validate_phone(self, v):
        p = valid_phone(v)
        if not p: raise serializers.ValidationError('invalid phone')
        return p
    def validate(self, attrs):
        for f, limit in (('customer_name', 200), ('city', 120), ('address', 1000)):
            val = attrs.get(f, getattr(self.instance, f, ''))
            if f in attrs or self.instance is None:
                if not str(val or '').strip():
                    raise serializers.ValidationError(f'{f} required')
            if val and len(str(val)) > limit:
                raise serializers.ValidationError(f'{f} too long')
        return attrs
class GiftCardS(serializers.ModelSerializer):
    class Meta: model = GiftCard; fields = '__all__'; read_only_fields = ['created_at']
    def validate_code(self, v):
        v = _code(v, 10, 'gift card', self.instance)
        if self.instance is None or v != self.instance.code:
            if not (any(c.isalpha() for c in v) and any(c.isdigit() for c in v)):
                raise serializers.ValidationError('gift card code must mix letters and digits')
        return v
    def validate(self, attrs):
        amt = attrs.get('amount_afn', getattr(self.instance, 'amount_afn', 0))
        bal = attrs.get('balance_afn', getattr(self.instance, 'balance_afn', amt))
        if not (1 <= amt <= 100_000_000): raise serializers.ValidationError('amount_afn must be > 0')
        if bal > amt: raise serializers.ValidationError('balance cannot exceed amount')
        return attrs
class StockNotifyS(serializers.ModelSerializer):
    class Meta: model = StockNotify; fields = ['id', 'product', 'email', 'phone', 'created_at']; read_only_fields = ['created_at']
class ReturnS(serializers.ModelSerializer):
    order_code = serializers.CharField(source='order.code', read_only=True)
    class Meta: model = ReturnRequest; fields = '__all__'; read_only_fields = ['id', 'code', 'order', 'phone', 'kind', 'reason', 'created_at', 'updated_at']
class AuditS(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.username', read_only=True, default='')
    class Meta: model = AuditLog; fields = ['id', 'actor_name', 'action', 'target', 'detail', 'created_at']
class SessionS(serializers.ModelSerializer):
    class Meta: model = UserSession; fields = ['id', 'device', 'ip', 'created_at', 'last_seen_at', 'revoked_at']
