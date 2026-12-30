from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    slug=models.SlugField(unique=True); name_ps=models.CharField(max_length=120,default=''); name_fa=models.CharField(max_length=120); name_en=models.CharField(max_length=120); sort=models.IntegerField(default=0)
    def __str__(self): return self.name_en

COLOR_HEX={'burgundy':'#701627','ivory':'#f1eadf','dusty rose':'#c0767f','black':'#1c1917','navy':'#22355e','cream':'#efe3d0','plum':'#571a44','terracotta':'#b06a4a','white':'#ffffff','rose':'#c99a97','blush':'#d193a8','taupe':'#a89a86','charcoal':'#3d3d3f','red':'#8a2a35','pink':'#e3b7b2','brown':'#7a5a44','beige':'#e3d5c0','grey':'#9a958e','gray':'#9a958e','blue':'#4a5d7e','purple':'#7a1f45','champagne':'#c3a87e','dusty blue':'#5d7a9e','lilac':'#8f76b4','mustard':'#b57e1a'}
COLOR_FA={'Burgundy':'عنابی','Navy':'سرمه‌ای','Plum':'بنفش','Charcoal':'ذغالی','Ivory':'عاجی','Blush':'صورتی ملایم','Champagne':'شامپاینی','Dusty Blue':'آبی ملایم','Dusty Rose':'صورتی خاکی','Lilac':'یاسی','Black':'سیاه','Cream':'کرمی','Terracotta':'آجری','Mustard':'خردلی'}

def synthesize_variants(product):
    # Sample catalogue only: generated colourway files follow the frontend
    # convention (/images/card/<slug>--<colour>.webp, turn side/back).
    # Real uploads (non-/images/ URLs) never get invented variants.
    colors=[str(c) for c in (product.colors or []) if str(c).strip()]
    if not colors: return []
    sizes=[str(s) for s in (product.sizes or []) if str(s).strip() and str(s).strip().lower()!='custom']
    out=[]
    for i,color in enumerate(colors):
        key=color.strip().lower().replace(' ','-')
        suffix='' if i==0 else f'--{key}'
        def variant_url(base):
            if base and base.startswith('/images/') and base.endswith('.webp'):
                return base[:-5]+suffix+'.webp'
            return base or ''
        out.append({'color_en':color,'color_fa':COLOR_FA.get(color,color),
            'hex':COLOR_HEX.get(color.strip().lower(),'#e8c8c4'),
            'card_url':variant_url(product.image_url),'worn_url':variant_url(product.worn_image_url),
            'side_url':f'/images/turn/{product.slug}-side{suffix}.webp' if (product.image_url or '').startswith('/images/') else '',
            'back_url':f'/images/turn/{product.slug}-back{suffix}.webp' if (product.image_url or '').startswith('/images/') else '',
            'size_stock':{s:product.stock for s in sizes}})
    return out

def effective_variants(product):
    stored=product.variants if isinstance(product.variants,list) else []
    stored=[v for v in stored if isinstance(v,dict) and str(v.get('color_en') or '').strip()]
    if stored: return stored
    if product.is_sample or (product.image_url or '').startswith('/images/'):
        return synthesize_variants(product)
    return []

class Product(models.Model):
    slug=models.SlugField(max_length=80,unique=True); category=models.ForeignKey(Category,on_delete=models.PROTECT,related_name='products')
    sku=models.CharField(max_length=64,blank=True,default='',db_index=True)
    name_ps=models.CharField(max_length=200,default=''); name_fa=models.CharField(max_length=200); name_en=models.CharField(max_length=200)
    desc_ps=models.TextField(blank=True,default=''); desc_fa=models.TextField(blank=True); desc_en=models.TextField(blank=True)
    fabric_en=models.CharField(max_length=300,blank=True,default=''); fabric_fa=models.CharField(max_length=300,blank=True,default='')
    care_en=models.CharField(max_length=500,blank=True,default=''); care_fa=models.CharField(max_length=500,blank=True,default='')
    fit_en=models.CharField(max_length=300,blank=True,default=''); fit_fa=models.CharField(max_length=300,blank=True,default='')
    composition_en=models.CharField(max_length=300,blank=True,default=''); composition_fa=models.CharField(max_length=300,blank=True,default='')
    price_afn=models.PositiveIntegerField(); compare_at_afn=models.PositiveIntegerField(null=True,blank=True)
    stock=models.PositiveIntegerField(default=10); sizes=models.JSONField(default=list); colors=models.JSONField(default=list)
    # variants: [{color_en,color_fa,hex,card_url,worn_url,side_url,back_url,
    #             size_stock:{S:int,...}}] — empty = legacy colors/sizes.
    variants=models.JSONField(default=list)
    image_url=models.CharField(max_length=500); worn_image_url=models.CharField(max_length=500)
    model_height_cm=models.PositiveIntegerField(default=0)  # 0 = not stated (honest)
    model_size=models.CharField(max_length=20,blank=True,default='')  # size the model wears
    is_sample=models.BooleanField(default=False); active=models.BooleanField(default=True); featured=models.BooleanField(default=False)
    video_url=models.CharField(max_length=500,blank=True); frames=models.JSONField(default=list); low_stock_threshold=models.PositiveIntegerField(default=3)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        indexes=[models.Index(fields=['active','featured','id'],name='prod_active_feat_idx'),models.Index(fields=['active','category'],name='prod_active_cat_idx'),models.Index(fields=['active','price_afn'],name='prod_active_price_idx'),models.Index(fields=['active','-created_at'],name='prod_active_new_idx')]
    def __str__(self): return self.name_en

class SiteSettings(models.Model):
    business_name=models.CharField(max_length=200,default='Sample Atelier')
    facebook_url=models.URLField(blank=True); telegram_url=models.URLField(blank=True); whatsapp_number=models.CharField(max_length=40,blank=True)
    delivery_note_ps=models.CharField(max_length=300,blank=True,default=''); delivery_note_fa=models.CharField(max_length=300,blank=True); delivery_note_en=models.CharField(max_length=300,blank=True)
    delivery_fee_afn=models.PositiveIntegerField(default=0)
    delivery_days_min=models.PositiveIntegerField(default=0)  # 0 = no estimate shown (honest until owner sets)
    delivery_days_max=models.PositiveIntegerField(default=0)
    payment_instructions_ps=models.TextField(blank=True,default=''); payment_instructions_fa=models.TextField(blank=True); payment_instructions_en=models.TextField(blank=True)
    bank_enabled=models.BooleanField(default=False); western_union_enabled=models.BooleanField(default=False)
    usd_rate_afn=models.PositiveIntegerField(default=0)  # AFN per 1 USD, admin-set; 0 = not offered
    eur_rate_afn=models.PositiveIntegerField(default=0)  # AFN per 1 EUR, admin-set; 0 = not offered
    image_cdn_base=models.URLField(blank=True)  # e.g. https://cdn.example.com (no trailing path)
    free_delivery_threshold_afn=models.PositiveIntegerField(default=0)  # subtotal-discount >= this => delivery fee waived; 0 = off
    @classmethod
    def load(cls):
        obj,_=cls.objects.get_or_create(pk=1); return obj

class DiscountCode(models.Model):
    code=models.CharField(max_length=40,unique=True); percent=models.PositiveIntegerField(default=10); active=models.BooleanField(default=True); max_uses=models.PositiveIntegerField(default=0); used=models.PositiveIntegerField(default=0)
    min_subtotal_afn=models.PositiveIntegerField(default=0)  # 0 = no minimum
    expires_at=models.DateTimeField(null=True,blank=True)  # null = never expires

class Order(models.Model):
    STATUS=[('new','New'),('confirmed','Confirmed'),('sewing','Sewing'),('ready','Ready'),('delivered','Delivered'),('cancelled','Cancelled')]
    code=models.CharField(max_length=20,unique=True); customer_name=models.CharField(max_length=200); phone=models.CharField(max_length=40)
    email=models.EmailField(blank=True,default='')
    city=models.CharField(max_length=120,blank=True); address=models.TextField(blank=True); note=models.TextField(blank=True)
    payment_method=models.CharField(max_length=20,default='cod'); status=models.CharField(max_length=20,choices=STATUS,default='new')
    subtotal_afn=models.PositiveIntegerField(default=0); discount_afn=models.PositiveIntegerField(default=0); delivery_fee_afn=models.PositiveIntegerField(default=0); total_afn=models.PositiveIntegerField(default=0)
    discount_code=models.CharField(max_length=40,blank=True); idempotency_key=models.CharField(max_length=128,null=True,blank=True,db_index=True); idempotency_fingerprint=models.CharField(max_length=64,blank=True,default=''); financially_restored=models.BooleanField(default=False); stock_restored=models.BooleanField(default=False); reservation_released=models.BooleanField(default=False); reserved_until=models.DateTimeField(null=True,blank=True); payment_status=models.CharField(max_length=20,default='unpaid'); gift_card_code=models.CharField(max_length=40,blank=True); gift_card_afn=models.PositiveIntegerField(default=0); loyalty_redeemed=models.PositiveIntegerField(default=0); loyalty_earned=models.PositiveIntegerField(default=0); loyalty_awarded=models.BooleanField(default=False); user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='orders')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['idempotency_key'],name='order_idempotency_uniq')]
        indexes=[models.Index(fields=['status','-created_at'],name='order_status_created_idx'),models.Index(fields=['phone','-created_at'],name='order_phone_created_idx'),models.Index(fields=['-created_at'],name='order_created_idx'),models.Index(fields=['user','-id'],name='order_user_idx')]

class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='items'); product=models.ForeignKey(Product,on_delete=models.PROTECT)
    product_name=models.CharField(max_length=200); size=models.CharField(max_length=40,blank=True); color=models.CharField(max_length=60,blank=True); qty=models.PositiveIntegerField(); unit_price_afn=models.PositiveIntegerField()
    class Meta:
        indexes=[models.Index(fields=['product_name'],name='item_name_idx')]

class PaymentRecord(models.Model):
    # Append-only money ledger. A refund is a new row, never an edit of the
    # payment row, so refunded money cannot be silently un-refunded.
    KIND=[('payment','Payment'),('refund','Refund')]
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='payments')
    kind=models.CharField(max_length=20,choices=KIND); amount_afn=models.PositiveIntegerField(default=0)
    method=models.CharField(max_length=40,blank=True,default='')
    actor=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='payment_records')
    note=models.CharField(max_length=300,blank=True,default=''); restock=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['id']
        indexes=[models.Index(fields=['order','kind'],name='payrec_order_kind_idx'),models.Index(fields=['-created_at'],name='payrec_created_idx')]

class EmailClaim(models.Model):
    # DB-level unique email for registration (auth.User.email is not unique,
    # so the view-level check alone races). One claim per lowercased email.
    email=models.EmailField(unique=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='email_claim')
    created_at=models.DateTimeField(auto_now_add=True)

class CustomOrder(models.Model):
    code=models.CharField(max_length=20,unique=True); customer_name=models.CharField(max_length=200); phone=models.CharField(max_length=40)
    category=models.CharField(max_length=80,blank=True); description=models.TextField(blank=True); measurements=models.JSONField(default=dict)
    reference_image=models.ImageField(upload_to='custom/',null=True,blank=True); reference_image_url=models.CharField(max_length=500,blank=True); status=models.CharField(max_length=20,choices=Order.STATUS,default='new')
    admin_note=models.TextField(blank=True,default=''); quoted_price_afn=models.PositiveIntegerField(null=True,blank=True)
    user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='custom_orders'); created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        indexes=[models.Index(fields=['status','-created_at'],name='custom_status_idx'),models.Index(fields=['phone'],name='custom_phone_idx')]

class Review(models.Model):
    # Verified-purchase only: a review must be tied to a DELIVERED order
    # containing the product (order+phone proof, or the logged-in buyer).
    # Legacy rows (pre-round17) have order=None / verified=False and can
    # no longer be approved or shown as verified.
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='reviews'); author_name=models.CharField(max_length=120)
    rating=models.PositiveIntegerField(default=5); text=models.TextField(); approved=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
    user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='reviews')
    order=models.ForeignKey(Order,null=True,blank=True,on_delete=models.SET_NULL,related_name='reviews')
    verified_purchase=models.BooleanField(default=False)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['order','product'],condition=models.Q(order__isnull=False),name='review_order_product_uniq')]
        indexes=[models.Index(fields=['product','approved','-created_at'],name='review_prod_appr_idx'),models.Index(fields=['approved','-id'],name='review_appr_idx')]

class Address(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='addresses')
    label=models.CharField(max_length=80,blank=True); customer_name=models.CharField(max_length=200); phone=models.CharField(max_length=40)
    city=models.CharField(max_length=120,blank=True); address=models.TextField(blank=True); is_default=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

class EmailOutbox(models.Model):
    to_email=models.EmailField(); subject=models.CharField(max_length=200); body=models.TextField()
    status=models.CharField(max_length=30,default='queued')  # queued|sent|queued_no_smtp|failed|subscribed
    attempts=models.PositiveIntegerField(default=0); last_error=models.CharField(max_length=300,blank=True,default='')
    next_attempt_at=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True); sent_at=models.DateTimeField(null=True,blank=True)
    class Meta:
        indexes=[models.Index(fields=['status'],name='outbox_status_idx')]

class StockNotify(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='stock_notifies')
    email=models.EmailField(blank=True); phone=models.CharField(max_length=40,blank=True)
    notified=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['product','email'],condition=~models.Q(email=''),name='stocknotify_product_email_uniq'),models.UniqueConstraint(fields=['product','phone'],condition=~models.Q(phone=''),name='stocknotify_product_phone_uniq')]

class GiftCard(models.Model):
    code=models.CharField(max_length=40,unique=True); amount_afn=models.PositiveIntegerField(); balance_afn=models.PositiveIntegerField()
    active=models.BooleanField(default=True); created_at=models.DateTimeField(auto_now_add=True)
    expires_at=models.DateTimeField(null=True,blank=True)  # null = never expires

class LoyaltyAccount(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='loyalty')
    points=models.PositiveIntegerField(default=0); updated_at=models.DateTimeField(auto_now=True)

class TotpDevice(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='totp')
    secret=models.CharField(max_length=64); confirmed=models.BooleanField(default=False)
    recovery_hashes=models.JSONField(default=list); created_at=models.DateTimeField(auto_now_add=True); confirmed_at=models.DateTimeField(null=True,blank=True)
    last_counter=models.BigIntegerField(default=0)  # last accepted TOTP counter: a code cannot be replayed

class UserSession(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='sessions')
    jti=models.CharField(max_length=64,unique=True); device=models.CharField(max_length=200,blank=True)
    ip=models.GenericIPAddressField(null=True,blank=True); user_agent=models.CharField(max_length=400,blank=True)
    created_at=models.DateTimeField(auto_now_add=True); last_seen_at=models.DateTimeField(auto_now=True); revoked_at=models.DateTimeField(null=True,blank=True)

class AuditLog(models.Model):
    actor=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='audit_logs')
    action=models.CharField(max_length=80); target=models.CharField(max_length=200,blank=True); detail=models.JSONField(default=dict)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-id']

class OrderStatusHistory(models.Model):
    order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='history')
    from_status=models.CharField(max_length=20,blank=True); to_status=models.CharField(max_length=20)
    actor=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL); note=models.CharField(max_length=300,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['id']

class ReturnRequest(models.Model):
    KIND=[('exchange','Exchange'),('return','Return'),('adjustment','Size adjustment')]
    STATUS=[('new','New'),('approved','Approved'),('received','Received'),('done','Done'),('rejected','Rejected')]
    code=models.CharField(max_length=20,unique=True); order=models.ForeignKey(Order,on_delete=models.CASCADE,related_name='returns')
    phone=models.CharField(max_length=40); kind=models.CharField(max_length=20,choices=KIND,default='exchange')
    reason=models.TextField(); status=models.CharField(max_length=20,choices=STATUS,default='new'); admin_note=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        indexes=[models.Index(fields=['status','-created_at'],name='return_status_idx')]

class SearchLog(models.Model):
    query=models.CharField(max_length=200); results=models.PositiveIntegerField(default=0); created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        indexes=[models.Index(fields=['results','query'],name='searchlog_res_idx')]

class AbandonedCart(models.Model):
    session_key=models.CharField(max_length=80,unique=True); email=models.EmailField(blank=True); phone=models.CharField(max_length=40,blank=True)
    items=models.JSONField(default=list); total_afn=models.PositiveIntegerField(default=0); recovered=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        indexes=[models.Index(fields=['recovered','-updated_at'],name='cart_rec_idx')]

class InventoryAlert(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='inventory_alerts')
    stock=models.PositiveIntegerField(); threshold=models.PositiveIntegerField(); acknowledged=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True); acknowledged_at=models.DateTimeField(null=True,blank=True)
    class Meta:
        indexes=[models.Index(fields=['acknowledged','product'],name='inv_alert_idx')]

class SizeProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='size_profile')
    size=models.CharField(max_length=20,blank=True); measurements=models.JSONField(default=dict)
    updated_at=models.DateTimeField(auto_now=True)

class PushSubscription(models.Model):
    user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='push_subscriptions')
    endpoint=models.URLField(max_length=600,unique=True); keys=models.JSONField(default=dict)
    lang=models.CharField(max_length=5,default='en'); created_at=models.DateTimeField(auto_now_add=True)

class ProductLike(models.Model):
    # One like per (product, first-party visitor_id). visitor_id is a random
    # id the browser stores itself (consent-gated frontend-side); it is NOT
    # a fingerprint and cannot name an anonymous visitor. user is attached
    # only when the liker happened to be logged in.
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='likes')
    visitor_id=models.CharField(max_length=80)
    user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='product_likes')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['product','visitor_id'],name='like_product_visitor_uniq')]
        indexes=[models.Index(fields=['product','-created_at'],name='like_prod_created_idx'),
                 models.Index(fields=['visitor_id','-created_at'],name='like_visitor_idx'),
                 models.Index(fields=['-created_at'],name='like_created_idx')]

class AnalyticsEvent(models.Model):
    # kind keeps the legacy funnel names (view_product/purchase/...) so old
    # rows and the existing funnel keep working; new beacons send
    # visit/product_view/like. 'order' is server-recorded only (stored as
    # the legacy 'purchase' kind, exposed as type='order' to admin).
    KINDS=[('visit','Visit'),('product_view','Product view'),('like','Like'),('order','Order'),
           ('view_product','View product'),('add_to_cart','Add to cart'),('begin_checkout','Begin checkout'),
           ('purchase','Purchase'),('search','Search'),('view_shop','View shop')]
    kind=models.CharField(max_length=30,choices=KINDS); session_key=models.CharField(max_length=80,blank=True)
    product_slug=models.CharField(max_length=120,blank=True); meta=models.JSONField(default=dict)
    visitor_id=models.CharField(max_length=80,blank=True,default='')
    user=models.ForeignKey(User,null=True,blank=True,on_delete=models.SET_NULL,related_name='analytics_events')
    path=models.CharField(max_length=300,blank=True,default='')
    product=models.ForeignKey(Product,null=True,blank=True,on_delete=models.SET_NULL,related_name='analytics_events')
    referrer=models.CharField(max_length=500,blank=True,default='')
    device=models.CharField(max_length=60,blank=True,default=''); browser=models.CharField(max_length=60,blank=True,default='')
    country=models.CharField(max_length=60,blank=True,default=''); city=models.CharField(max_length=120,blank=True,default='')
    ip_hash=models.CharField(max_length=64,blank=True,default='')  # salted SHA-256 hex (truncated); raw IP is never stored here
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: indexes=[models.Index(fields=['kind','created_at']),models.Index(fields=['product_slug','kind'],name='event_slug_idx'),
                         models.Index(fields=['kind','-created_at'],name='event_kind_created_idx'),
                         models.Index(fields=['-created_at'],name='event_created_idx'),
                         models.Index(fields=['visitor_id','-created_at'],name='event_visitor_idx'),
                         models.Index(fields=['product','kind'],name='event_product_kind_idx')]

class MediaAsset(models.Model):
    # DB-backed uploads: Vercel filesystem is ephemeral, so admin product
    # photos and custom-order reference images live here (resized JPEG,
    # max 1200px) and are served by /api/v1/media/<key>/.
    key=models.CharField(max_length=80,unique=True)
    kind=models.CharField(max_length=20,default='product')  # product|custom
    content_type=models.CharField(max_length=40,default='image/jpeg')
    data=models.BinaryField()
    width=models.PositiveIntegerField(default=0); height=models.PositiveIntegerField(default=0)
    size_bytes=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)

class GenerationJob(models.Model):
    # Auto-pipeline queue for owner uploads. Stage A (card/zoom) runs
    # instantly; stage B (AI worn/side/back) either runs unattended when
    # IMAGE_GEN_API_KEY is set, or waits as 'awaiting_generation' for the
    # agent runbook to generate + attach. Status is shown in Admin.
    STATUS=[('queued','Queued'),('processing','Processing'),
            ('awaiting_generation','Awaiting AI photos'),
            ('ready','Ready'),('failed','Failed')]
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='generation_jobs')
    status=models.CharField(max_length=24,choices=STATUS,default='queued',db_index=True)
    source_url=models.CharField(max_length=500,blank=True,default='')
    colours=models.JSONField(default=list)   # requested colourway names
    steps=models.JSONField(default=dict)     # {card:done, worn:pending, ...}
    prompts=models.JSONField(default=dict)   # exact generation prompts
    zoom_urls=models.JSONField(default=dict) # full/chest/sleeve/hem assets
    error=models.CharField(max_length=500,blank=True,default='')
    attempts=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=['-id']
        indexes=[models.Index(fields=['status','-created_at'],name='genjob_status_idx')]


class LoginThrottle(models.Model):
    # DB-backed failed-login lockout (serverless instances share no memory,
    # so a cache counter would not hold). key = sha256(scope:username:ip)
    # — no raw username/IP stored. 10 failures in a 15-min window locks
    # that username+IP pair for 15 minutes (see views._login_gate).
    key=models.CharField(max_length=64,unique=True)
    failures=models.PositiveIntegerField(default=0)
    window_start=models.DateTimeField(null=True,blank=True)
    locked_until=models.DateTimeField(null=True,blank=True)
    updated_at=models.DateTimeField(auto_now=True)
