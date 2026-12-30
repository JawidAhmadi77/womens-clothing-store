from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from rest_framework.test import APIClient as _APIClient
from django.core.management import call_command
from django.conf import settings as _dj_settings
from .models import Product, Order, Review, SiteSettings

# Legacy suites order the seeded SAMPLE catalogue, so demo ordering is on
# for them; the gate itself is tested with override_settings(False) below.
# Checkout also requires city+address now: default them in the test client
# (explicit payloads in new tests override / omit on purpose via raw calls).
_dj_settings.ALLOW_SAMPLE_ORDERS=True
class APIClient(_APIClient):
    def post(self,path,data=None,*a,**k):
        if path=='/api/v1/orders/' and isinstance(data,dict):
            data={'city':'Kabul','address':'Test street 1',**data}
        return super().post(path,data,*a,**k)

class StoreTests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient(); self.p=Product.objects.get(slug='burgundy-traditional')
    def test_products_and_settings(self):
        r=self.c.get('/api/v1/products/'); self.assertEqual(r.status_code,200); self.assertEqual(len(r.data),8)
        r=self.c.get('/api/v1/products/?category=abaya'); self.assertEqual(len(r.data),1)
        r=self.c.get('/api/v1/settings/'); self.assertIn('business_name',r.data)
    def test_order_stock_and_duplicate_oversell(self):
        stock=self.p.stock
        r=self.c.post('/api/v1/orders/',{'customer_name':'Test','phone':'0700000000','items':[{'product':self.p.id,'qty':2,'size':'M'},{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,201); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-3)
        self.assertEqual(r.data['total_afn'],self.p.price_afn*3)
        # duplicate lines that together exceed stock must fail, stock unchanged
        r=self.c.post('/api/v1/orders/',{'customer_name':'Test','phone':'0700000000','items':[{'product':self.p.id,'qty':self.p.stock,'size':'M'},{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,400); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-3)
    def test_discount_and_track_privacy(self):
        from .models import DiscountCode
        DiscountCode.objects.filter(code='WELCOME10').update(active=True)  # owner activation
        r=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0711111111','discount_code':'WELCOME10','items':[{'product':self.p.id,'qty':1,'size':'S'}]},format='json')
        self.assertEqual(r.status_code,201); code=r.data['code']
        self.assertEqual(r.data['discount_afn'],self.p.price_afn//10)
        ok=self.c.get(f'/api/v1/orders/track/?code={code}&phone=0711111111'); self.assertEqual(ok.status_code,200)
        bad=self.c.get(f'/api/v1/orders/track/?code={code}&phone=0799999999'); self.assertEqual(bad.status_code,404)
    def test_invalid_discount_does_not_leak_stock(self):
        stock=self.p.stock
        r=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0711111111','discount_code':'NOPE','items':[{'product':self.p.id,'qty':2,'size':'S'}]},format='json')
        self.assertEqual(r.status_code,400); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)
        # same product, different sizes, together exceeding stock must fail too
        r=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0711111111','items':[{'product':self.p.id,'qty':stock,'size':'S'},{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,400); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)
    def test_custom_order_and_review_moderation(self):
        r=self.c.post('/api/v1/custom-orders/',{'customer_name':'B','phone':'0722222222','category':'traditional','measurements':{'chest':'90','waist':'70'}},format='json')
        self.assertEqual(r.status_code,201); self.assertTrue(r.data['code'].startswith('CU-'))
        # unverified (anonymous, no order proof) reviews are rejected outright
        r=self.c.post('/api/v1/reviews/',{'product':self.p.id,'author_name':'C','rating':5,'text':'Nice'},format='json')
        self.assertEqual(r.status_code,403); self.assertEqual(r.data['code'],'review_not_verified')
        # verified purchase: delivered order code + phone
        o=self.c.post('/api/v1/orders/',{'customer_name':'C','phone':'0722222222','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        Order.objects.filter(pk=o.data['id']).update(status='delivered',payment_status='paid')
        r=self.c.post('/api/v1/reviews/',{'product':self.p.id,'author_name':'C','rating':5,'text':'Nice',
            'order_code':o.data['code'],'phone':'0722222222'},format='json')
        self.assertEqual(r.status_code,201,r.data); self.assertTrue(r.data['verified_purchase'])
        detail=self.c.get(f'/api/v1/products/{self.p.slug}/'); self.assertEqual(detail.data['reviews'],[])  # unapproved hidden
    def test_admin_auth(self):
        self.assertEqual(self.c.get('/api/v1/admin/stats/').status_code,401)
        User.objects.create_superuser('owner','o@x.com','ownerpass123')
        tok=self.c.post('/api/v1/auth/login/',{'username':'owner','password':'ownerpass123'},format='json')
        self.assertEqual(tok.status_code,200)
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        self.assertEqual(self.c.get('/api/v1/admin/stats/').status_code,200)
        r=self.c.put('/api/v1/admin/settings/',{'business_name':'Real Name','facebook_url':'https://facebook.com/example'},format='json')
        self.assertEqual(r.data['business_name'],'Real Name')
    def test_register_and_me(self):
        r=self.c.post('/api/v1/auth/register/',{'username':'cust1','password':'custpass123'},format='json')
        self.assertEqual(r.status_code,201)
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+r.data['access'])
        self.assertEqual(self.c.get('/api/v1/auth/me/').data['username'],'cust1')

class AuditFixTests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient(); self.p=Product.objects.get(slug='burgundy-traditional')
    def test_invalid_size_phone_qty_rejected(self):
        for payload in [
            {'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'XXL'}]},
            {'customer_name':'A','phone':'abc','items':[{'product':self.p.id,'qty':1,'size':'M'}]},
            {'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':99,'size':'M'}]},
            {'customer_name':'A','phone':'0700000000','items':'nope'},
        ]:
            self.assertEqual(self.c.post('/api/v1/orders/',payload,format='json').status_code,400)
    def test_discount_validate_and_track_names(self):
        from .models import DiscountCode
        DiscountCode.objects.filter(code='WELCOME10').update(active=True)
        r=self.c.post('/api/v1/discounts/validate/',{'code':'welcome10','subtotal_afn':1000},format='json')
        self.assertEqual((r.status_code,r.data['discount_afn']),(200,100))
        o=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        t=self.c.get(f"/api/v1/orders/track/?code={o.data['code']}&phone=0700000000")
        self.assertNotIn('name_ps',t.data['items'][0])
    def test_cancel_restocks_once(self):
        stock=self.p.stock
        o=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':2,'size':'M'}]},format='json')
        User.objects.create_superuser('boss','b@x.com','bosspass123')
        tok=self.c.post('/api/v1/auth/login/',{'username':'boss','password':'bosspass123'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        oid=o.data['id']
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'cancelled'},format='json').status_code,200)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)
        self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'cancelled'},format='json')
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)
    def test_weak_password_and_bad_measurements(self):
        self.assertEqual(self.c.post('/api/v1/auth/register/',{'username':'weak1','password':'password'},format='json').status_code,400)
        r=self.c.post('/api/v1/custom-orders/',{'customer_name':'B','phone':'0700000000','measurements':{'chest':'9999'}},format='json')
        self.assertEqual(r.status_code,400)

class NewFeatureTests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient(); self.p=Product.objects.get(slug='burgundy-traditional')
        self.user=User.objects.create_user(username='cust1',password='Str0ngPass!9',email='cust1@example.com')
        tok=self.c.post('/api/v1/auth/login/',{'username':'cust1','password':'Str0ngPass!9'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
    def test_filters_and_suggest(self):
        r=self.c.get('/api/v1/products/?size=M&color=Burgundy&min_price=6000&max_price=7000')
        # colourway-aware: every garment offering Burgundy in range matches
        self.assertEqual({x['slug'] for x in r.data},
                         {'burgundy-traditional','navy-traditional','terracotta-traditional'})
        r=self.c.get('/api/v1/search/suggest/?q=burg'); self.assertEqual(r.data[0]['slug'],'burgundy-traditional')
    def test_address_book_isolated(self):
        r=self.c.post('/api/v1/auth/addresses/',{'customer_name':'Cust','phone':'0700000000','city':'Kabul','address':'Street 1','is_default':True},format='json')
        self.assertEqual(r.status_code,201)
        self.c.credentials(); self.assertEqual(self.c.get('/api/v1/auth/addresses/').status_code,401)
    def test_password_reset_outbox_and_confirm(self):
        from .models import EmailOutbox
        r=self.c.post('/api/v1/auth/password-reset/',{'email':'cust1@example.com'},format='json')
        self.assertEqual(r.status_code,200); self.assertFalse(r.data['email_configured'])
        body=EmailOutbox.objects.latest('id').body
        import re; m=re.search(r'uid=([^&]+)&token=(\S+)',body)
        r=self.c.post('/api/v1/auth/password-reset/confirm/',{'uid':m.group(1),'token':m.group(2),'password':'NewStr0ng!9'},format='json')
        self.assertEqual(r.status_code,200)
        self.c.credentials()
        self.assertEqual(self.c.post('/api/v1/auth/login/',{'username':'cust1','password':'NewStr0ng!9'},format='json').status_code,200)
    def test_gift_card_loyalty_and_payment_gate(self):
        from .models import GiftCard, LoyaltyAccount, SiteSettings
        GiftCard.objects.create(code='GIFT1000',amount_afn=1000,balance_afn=1000)
        LoyaltyAccount.objects.create(user=self.user,points=500)
        # bank not enabled -> rejected, no stock leak
        stock=self.p.stock
        r=self.c.post('/api/v1/orders/',{'customer_name':'C','phone':'0700000000','payment_method':'bank','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,400); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)
        r=self.c.post('/api/v1/orders/',{'customer_name':'C','phone':'0700000000','gift_card_code':'GIFT1000','loyalty_redeem':500,'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,201); self.assertEqual(r.data['total_afn'],6500-1000-500)
        self.assertEqual(GiftCard.objects.get(code='GIFT1000').balance_afn,0)
        self.assertEqual(LoyaltyAccount.objects.get(user=self.user).points,0)
    def test_stock_notify_and_admin_tools(self):
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'email':'a@example.com'},format='json'); self.assertEqual(r.status_code,201)
        admin=User.objects.create_superuser(username='boss',password='Str0ngPass!9')
        tok=self.c.post('/api/v1/auth/login/',{'username':'boss','password':'Str0ngPass!9'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        self.assertEqual(self.c.get('/api/v1/admin/analytics/').status_code,200)
        r=self.c.get('/api/v1/admin/orders.csv'); self.assertEqual(r.status_code,200); self.assertIn('text/csv',r['Content-Type'])
        import io; from PIL import Image; from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO(); Image.new('RGB',(10,10),(110,36,52)).save(buf,'PNG')
        r=self.c.post('/api/v1/admin/upload/',{'image':SimpleUploadedFile('x.png',buf.getvalue(),content_type='image/png')},format='multipart')
        self.assertEqual(r.status_code,201); self.assertIn('/api/v1/media/',r.data['url'])
        served=self.c.get(r.data['path']); self.assertEqual(served.status_code,200); self.assertEqual(served['Content-Type'],'image/jpeg')
        r=self.c.post('/api/v1/admin/upload/',{'image':SimpleUploadedFile('x.png',b'notanimage',content_type='image/png')},format='multipart')
        self.assertEqual(r.status_code,400)

class Round3Tests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient(); self.p=Product.objects.get(slug='burgundy-traditional')
        self.user=User.objects.create_user(username='cust3',password='Str0ng'+'Pass!9',email='c3@example.com')
    def login(self,u='cust3',pw='Str0ngPass!9'):
        from django.core.cache import cache; cache.clear()
        return self.c.post('/api/v1/auth/login/',{'username':u,'password':pw},format='json')
    def test_2fa_flow_and_recovery(self):
        from .views import _totp_code
        tok=self.login(); self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        setup=self.c.post('/api/v1/auth/2fa/setup/',{},format='json'); self.assertEqual(setup.status_code,200)
        code=_totp_code(setup.data['secret'])
        conf=self.c.post('/api/v1/auth/2fa/confirm/',{'code':code},format='json')
        self.assertEqual(conf.status_code,200); self.assertEqual(len(conf.data['recovery_codes']),8)
        self.c.credentials()
        r=self.login(); self.assertTrue(r.data['requires_2fa']); self.assertNotIn('access',r.data)
        bad=self.c.post('/api/v1/auth/login/2fa/',{'challenge':r.data['challenge'],'code':'000000'},format='json')
        self.assertEqual(bad.status_code,401)
        ok=self.c.post('/api/v1/auth/login/2fa/',{'challenge':r.data['challenge'],'code':_totp_code(setup.data['secret'])},format='json')
        self.assertEqual(ok.status_code,200); self.assertIn('access',ok.data)
        # recovery code works once
        r=self.login()
        ok=self.c.post('/api/v1/auth/login/2fa/',{'challenge':r.data['challenge'],'code':conf.data['recovery_codes'][0]},format='json')
        self.assertEqual(ok.status_code,200)
        r=self.login()
        again=self.c.post('/api/v1/auth/login/2fa/',{'challenge':r.data['challenge'],'code':conf.data['recovery_codes'][0]},format='json')
        self.assertEqual(again.status_code,401)
    def test_session_rotation_and_revoke(self):
        tok=self.login(); refresh=tok.data['refresh']
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        sessions=self.c.get('/api/v1/auth/sessions/'); self.assertEqual(len(sessions.data),1)
        rot=self.c.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json')
        self.assertEqual(rot.status_code,200); self.assertNotEqual(rot.data['refresh'],refresh)
        # old refresh is blacklisted after rotation
        self.assertEqual(self.c.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json').status_code,401)
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+rot.data['access'])
        sid=self.c.get('/api/v1/auth/sessions/').data[0]['id']
        self.assertEqual(self.c.post(f'/api/v1/auth/sessions/{sid}/revoke/',{},format='json').status_code,200)
        self.assertEqual(self.c.post('/api/v1/auth/refresh/',{'refresh':rot.data['refresh']},format='json').status_code,401)
    def test_returns_and_timeline(self):
        o=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201)
        t=self.c.get(f"/api/v1/orders/track/?code={o.data['code']}&phone=0700000000")
        self.assertEqual(t.data['timeline'][0]['to_status'],'new')
        r=self.c.post('/api/v1/returns/',{'order_code':o.data['code'],'phone':'0700000000','kind':'adjustment','reason':'Sleeve long'},format='json')
        self.assertEqual(r.status_code,201); self.assertTrue(r.data['code'].startswith('RT-'))
        self.assertEqual(self.c.post('/api/v1/returns/',{'order_code':o.data['code'],'phone':'0799999999','kind':'exchange','reason':'x'},format='json').status_code,404)
    def test_fit_recommender(self):
        r=self.c.post('/api/v1/fit/recommend/',{'chest':92,'waist':74,'hips':98},format='json')
        self.assertEqual((r.status_code,r.data['size'],r.data['confidence']),(200,'M','high'))
        r=self.c.post('/api/v1/fit/recommend/',{'chest':500},format='json'); self.assertEqual(r.status_code,400)
        self.assertEqual(self.c.get('/api/v1/size-chart/').status_code,200)
    def test_bulk_import_alerts_audit_abandoned_searchlog(self):
        from .models import AuditLog, SearchLog
        # zero-result search is logged (and q search itself works)
        r=self.c.get('/api/v1/products/?q=zzzznope'); self.assertEqual(r.data,[])
        self.assertTrue(SearchLog.objects.filter(query='zzzznope',results=0).exists())
        r=self.c.get('/api/v1/products/?q=burgundy'); self.assertEqual(len(r.data),1)
        # abandoned cart sync + recovery on order
        r=self.c.post('/api/v1/cart/sync/',{'session_key':'sess-1','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(r.data['total_afn'],self.p.price_afn)
        admin=User.objects.create_superuser(username='boss3',password='Str0ng'+'Pass!9')
        tok=self.login('boss3'); self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        self.assertEqual(len(self.c.get('/api/v1/admin/abandoned-carts/').data),1)
        csv_text='slug,category,name_en,name_fa,price_afn,stock,sizes,colors\nnew-dress,traditional,New Dress,جدید,7000,2,S|M|Custom,Burgundy\nbad,unknown,X,X,1,1,,\n'
        r=self.c.post('/api/v1/admin/products/import/',{'csv':csv_text},format='json')
        self.assertEqual((r.data['created'],len(r.data['errors'])),(1,1))
        new=Product.objects.get(slug='new-dress'); self.assertEqual(new.sizes,['S','M','Custom'])
        r=self.c.post('/api/v1/admin/products/bulk/',{'ids':[new.id],'price_percent':10},format='json')
        new.refresh_from_db(); self.assertEqual(new.price_afn,7700)
        # low stock alert (stock 2 <= threshold 3) + ack
        alerts=self.c.get('/api/v1/admin/inventory-alerts/').data
        mine=[a for a in alerts if a['product']=='new-dress']; self.assertEqual(len(mine),1)
        self.assertEqual(self.c.post(f"/api/v1/admin/inventory-alerts/{mine[0]['id']}/ack/",{},format='json').status_code,200)
        self.assertTrue(AuditLog.objects.filter(action='products.import').exists())
        self.assertEqual(self.c.get('/api/v1/admin/audit/').status_code,200)
        analytics=self.c.get('/api/v1/admin/analytics/').data
        self.assertIn('zero_searches',analytics); self.assertGreaterEqual(analytics['abandoned_carts'],1)
    def test_round4_stock_sizes_cancel_and_admin_patch_guard(self):
        stock=self.p.stock
        r=self.c.post('/api/v1/orders/',{'customer_name':'=cmd','phone':'0700000000','items':[{'product':self.p.id,'qty':2,'size':'S'},{'product':self.p.id,'qty':3,'size':'M'}]},format='json')
        self.assertEqual(r.status_code,201); self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-5)
        admin=User.objects.create_superuser(username='boss4',password='Boss'+'4Pass!9')
        tok=self.login('boss4','Boss4Pass!9'); self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        oid=r.data['id']
        # admin cannot rewrite totals/customer via PATCH
        self.c.patch(f'/api/v1/admin/orders/{oid}/',{'total_afn':1,'customer_name':'Hacked','status':'cancelled'},format='json')
        o=Order.objects.get(pk=oid); self.assertNotEqual(o.total_afn,1); self.assertEqual(o.customer_name,'=cmd')
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)  # full restock both sizes
        csv=self.c.get('/api/v1/admin/orders.csv').content.decode()
        self.assertIn("'=cmd",csv)  # formula injection escaped
    def test_round4_recommendations_profile_push_funnel_export_health(self):
        r=self.c.get('/api/v1/recommendations/?recent=burgundy-traditional&size=M')
        self.assertEqual(r.status_code,200); self.assertNotIn('burgundy-traditional',[x['slug'] for x in r.data])
        self.assertIn('image_cdn_url',r.data[0])
        h=self.c.get('/api/v1/health/'); self.assertTrue(h.data['ok']); self.assertNotIn('push_configured',h.data); self.assertNotIn('email_configured',h.data); self.assertNotIn('card_configured',h.data)
        self.assertIn('X-Request-Id',h.headers)
        self.assertEqual(self.c.get('/api/v1/push/config/').data['configured'],False)
        bad=self.c.post('/api/v1/push/subscribe/',{'endpoint':'http://x.example/p','keys':{'p256dh':'a','auth':'b'}},format='json')
        self.assertEqual(bad.status_code,400)
        ok=self.c.post('/api/v1/push/subscribe/',{'endpoint':'https://push.example/p/1','keys':{'p256dh':'a','auth':'b'},'lang':'fa'},format='json')
        self.assertEqual(ok.status_code,201)
        self.assertEqual(self.c.post('/api/v1/analytics/event/',{'kind':'purchase'},format='json').status_code,400)
        self.assertEqual(self.c.post('/api/v1/analytics/event/',{'kind':'view_product','product_slug':'black-abaya','session_key':'s1'},format='json').status_code,201)
        # size profile needs auth + validates
        self.assertEqual(self.c.get('/api/v1/auth/size-profile/').status_code,401)
        reg=self.c.post('/api/v1/auth/register/',{'username':'round4user','password':'Str0ng!Pass9','email':'r4@example.com'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+reg.data['access'])
        put=self.c.put('/api/v1/auth/size-profile/',{'size':'M','measurements':{'chest':92,'waist':999}},format='json')
        self.assertEqual(put.status_code,400)
        put=self.c.put('/api/v1/auth/size-profile/',{'size':'M','measurements':{'chest':92,'waist':74}},format='json')
        self.assertEqual((put.status_code,put.data['size']),(200,'M'))
        # export is staff-only and secret-free
        self.assertEqual(self.c.get('/api/v1/admin/export/').status_code,403)
        User.objects.create_superuser(username='boss5',password='Boss'+'5Pass!9')
        tok=self.login('boss5','Boss5Pass!9'); self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        exp=self.c.get('/api/v1/admin/export/')
        self.assertEqual(exp.status_code,200); self.assertEqual(len(exp.data['products']),8)
        blob=str(exp.data).lower()
        self.assertNotIn('password',blob); self.assertNotIn('totp',blob)
        analytics=self.c.get('/api/v1/admin/analytics/').data
        self.assertGreaterEqual(analytics['funnel']['view_product'],1)
    def test_round4_currency_settings_and_cdn(self):
        from .models import SiteSettings
        s=SiteSettings.load(); s.usd_rate_afn=70; s.image_cdn_base='https://cdn.example.com'; s.save()
        r=self.c.get('/api/v1/settings/'); self.assertEqual(r.data['usd_rate_afn'],70)
        p=self.c.get('/api/v1/products/black-abaya/')
        self.assertTrue(p.data['image_cdn_url'].startswith('https://cdn.example.com/images/'))

class PerfPaginationTests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient()
    def test_products_pagination_envelope_and_legacy_array(self):
        legacy=self.c.get('/api/v1/products/')
        self.assertIsInstance(legacy.data,list); self.assertEqual(legacy.headers['X-Total-Count'],'8')
        self.assertIn('stale-while-revalidate',legacy.headers['Cache-Control'])
        page=self.c.get('/api/v1/products/?page=2&page_size=3')
        self.assertEqual(page.data['count'],8); self.assertEqual(len(page.data['results']),3)
        self.assertEqual(page.data['next'],3); self.assertEqual(page.data['previous'],1)
        slugs=self.c.get('/api/v1/products/?slugs=black-abaya,ivory-wedding')
        self.assertEqual({p['slug'] for p in slugs.data},{'black-abaya','ivory-wedding'})
    def test_public_cache_headers_not_on_private(self):
        for url in ('/api/v1/categories/','/api/v1/settings/','/api/v1/products/black-abaya/'):
            self.assertIn('public',self.c.get(url).headers['Cache-Control'],url)
        self.assertEqual(self.c.get('/api/v1/health/').headers['Cache-Control'],'no-store')
    def test_product_list_query_count_flat(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        from .models import Category
        cat=Category.objects.first()
        Product.objects.bulk_create([Product(slug=f'bulk-{i}',category=cat,name_ps='x',name_fa='x',name_en=f'Bulk {i}',
            price_afn=1000,stock=5,sizes=['M'],colors=['Black'],image_url='/i.webp',worn_image_url='/w.webp') for i in range(200)])
        with CaptureQueriesContext(connection) as ctx:
            r=self.c.get('/api/v1/products/?page=1&page_size=24')
        self.assertEqual(len(r.data['results']),24)
        self.assertLessEqual(len(ctx.captured_queries),6)  # was ~2 per product (CDN settings)
    def test_admin_lists_paginated(self):
        User.objects.create_superuser('owner2','o2@x.com','ownerpass123')
        tok=self.c.post('/api/v1/auth/login/',{'username':'owner2','password':'ownerpass123'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
        r=self.c.get('/api/v1/admin/orders/?page=1&page_size=2')
        self.assertIn('results',r.data); self.assertIn('count',r.data)
        r=self.c.get('/api/v1/admin/products/')
        self.assertEqual(r.data['count'],8)

class Round6Tests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient()
    def test_no_pashto_fields_in_api(self):
        for url in ('/api/v1/products/','/api/v1/categories/','/api/v1/settings/','/api/v1/search/suggest/?q=dress'):
            body=str(self.c.get(url).data)
            self.assertNotIn('name_ps',body,url); self.assertNotIn('desc_ps',body,url)
    def test_newsletter_and_on_sale(self):
        r=self.c.post('/api/v1/newsletter/',{'email':'a@b.com'},format='json'); self.assertEqual(r.status_code,201)
        r=self.c.post('/api/v1/newsletter/',{'email':'a@b.com'},format='json'); self.assertEqual(r.status_code,200)
        self.assertEqual(self.c.post('/api/v1/newsletter/',{'email':'bad'},format='json').status_code,400)
        Product.objects.filter(slug='black-abaya').update(compare_at_afn=6000)
        r=self.c.get('/api/v1/products/?on_sale=1')
        self.assertEqual([p['slug'] for p in r.data],['black-abaya'])

class Round7Tests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient()
    def test_delivery_days_settings_roundtrip(self):
        r=self.c.get('/api/v1/settings/')
        self.assertEqual(r.data['delivery_days_min'],0)  # honest: no estimate until owner sets
        s=SiteSettings.load(); s.delivery_days_min=2; s.delivery_days_max=4; s.save()
        r=self.c.get('/api/v1/settings/')
        self.assertEqual((r.data['delivery_days_min'],r.data['delivery_days_max']),(2,4))

class AuditRound8Tests(TestCase):
    def setUp(self):
        from django.core.cache import cache; cache.clear()
        call_command('seed_store'); self.c=APIClient(); self.p=Product.objects.get(slug='burgundy-traditional')
    def make_user(self,name='cust8',pw='Str0ngPass!9',**kw):
        u=User.objects.create_user(username=name,password=pw,email=kw.pop('email',f'{name}@example.com'),**kw)
        tok=self.c.post('/api/v1/auth/login/',{'username':name,'password':pw},format='json')
        return u,tok
    def auth(self,tok): self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])

    def test_2fa_overwrite_guard(self):
        from .views import _totp_code
        u,tok=self.make_user(); self.auth(tok)
        setup=self.c.post('/api/v1/auth/2fa/setup/',{},format='json'); self.assertEqual(setup.status_code,200)
        secret1=setup.data['secret']
        conf=self.c.post('/api/v1/auth/2fa/confirm/',{'code':_totp_code(secret1)},format='json')
        self.assertEqual(conf.status_code,200)
        # silent overwrite with only the access token must fail, device intact
        r=self.c.post('/api/v1/auth/2fa/setup/',{},format='json'); self.assertEqual(r.status_code,403)
        r=self.c.post('/api/v1/auth/2fa/setup/',{'password':'Str0ngPass!9','code':'000000'},format='json'); self.assertEqual(r.status_code,403)
        r=self.c.post('/api/v1/auth/2fa/setup/',{'password':'wrong-password','code':_totp_code(secret1)},format='json'); self.assertEqual(r.status_code,403)
        from .models import TotpDevice
        dev=TotpDevice.objects.get(user=u); self.assertTrue(dev.confirmed); self.assertEqual(dev.secret,secret1)
        # re-confirm without setup must not regenerate recovery codes
        r=self.c.post('/api/v1/auth/2fa/confirm/',{'code':_totp_code(secret1)},format='json'); self.assertEqual(r.status_code,400)
        # password + current code allows replacement
        r=self.c.post('/api/v1/auth/2fa/setup/',{'password':'Str0ngPass!9','code':_totp_code(secret1)},format='json')
        self.assertEqual(r.status_code,200); self.assertNotEqual(r.data['secret'],secret1)

    def test_cancel_refund_restores_everything_once_and_claws_back(self):
        from .models import GiftCard, LoyaltyAccount, DiscountCode
        u,tok=self.make_user(); self.auth(tok)
        from .models import DiscountCode as _DC
        _DC.objects.filter(code='WELCOME10').update(active=True)
        GiftCard.objects.create(code='GIFT-TEST-1000',amount_afn=1000,balance_afn=1000)
        LoyaltyAccount.objects.create(user=u,points=500)
        stock=self.p.stock
        o=self.c.post('/api/v1/orders/',{'customer_name':'C','phone':'0700000000','discount_code':'WELCOME10',
            'gift_card_code':'GIFT-TEST-1000','loyalty_redeem':500,
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201)
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,0)
        self.assertEqual(LoyaltyAccount.objects.get(user=u).points,0)
        self.assertEqual(DiscountCode.objects.get(code='WELCOME10').used,1)
        earned=o.data['loyalty_earned']; self.assertGreater(earned,0)
        boss,btok=self.make_user('boss8',is_staff=True,is_superuser=True); self.auth(btok)
        oid=o.data['id']
        # deliver -> loyalty awarded
        r=self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'delivered'},format='json'); self.assertEqual(r.status_code,200)
        self.assertEqual(LoyaltyAccount.objects.get(user=u).points,earned)
        # refund -> gift/loyalty-redeemed/discount restored, award clawed back
        r=self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'refunded'},format='json'); self.assertEqual(r.status_code,200)
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,1000)
        self.assertEqual(LoyaltyAccount.objects.get(user=u).points,500)
        self.assertEqual(DiscountCode.objects.get(code='WELCOME10').used,0)
        # second refund patch: no double restore
        self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'refunded'},format='json')
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,1000)
        self.assertEqual(LoyaltyAccount.objects.get(user=u).points,500)
        # cancel path on a fresh order restocks + restores exactly once
        self.auth(tok)
        o2=self.c.post('/api/v1/orders/',{'customer_name':'C','phone':'0700000000','gift_card_code':'GIFT-TEST-1000',
            'items':[{'product':self.p.id,'qty':2,'size':'M'}]},format='json')
        self.assertEqual(o2.status_code,201)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-1-2)
        self.auth(btok)
        self.c.patch(f"/api/v1/admin/orders/{o2.data['id']}/",{'status':'cancelled'},format='json')
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-1)
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,1000)
        self.c.patch(f"/api/v1/admin/orders/{o2.data['id']}/",{'status':'cancelled'},format='json')
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-1)
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,1000)
        # un-cancel re-deducts stock and gift balance
        r=self.c.patch(f"/api/v1/admin/orders/{o2.data['id']}/",{'status':'confirmed'},format='json'); self.assertEqual(r.status_code,200)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-1-2)
        self.assertEqual(GiftCard.objects.get(code='GIFT-TEST-1000').balance_afn,0)

    def test_order_idempotency_replay(self):
        stock=self.p.stock
        payload={'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'M'}]}
        r1=self.c.post('/api/v1/orders/',payload,format='json',HTTP_IDEMPOTENCY_KEY='checkout-abc-1')
        self.assertEqual(r1.status_code,201)
        r2=self.c.post('/api/v1/orders/',payload,format='json',HTTP_IDEMPOTENCY_KEY='checkout-abc-1')
        self.assertEqual(r2.status_code,200); self.assertEqual(r2.data['code'],r1.data['code'])
        self.assertEqual(Order.objects.count(),1)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock-1)
        r3=self.c.post('/api/v1/orders/',payload,format='json',HTTP_IDEMPOTENCY_KEY='checkout-abc-2')
        self.assertEqual(r3.status_code,201); self.assertEqual(Order.objects.count(),2)

    def test_stock_notify_second_phone_and_email(self):
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'phone':'0700000001'},format='json'); self.assertEqual(r.status_code,201)
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'phone':'0700000002'},format='json'); self.assertEqual(r.status_code,201)
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'phone':'0700000001'},format='json'); self.assertEqual(r.status_code,200)
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'email':'one@example.com'},format='json'); self.assertEqual(r.status_code,201)
        r=self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'email':'two@example.com'},format='json'); self.assertEqual(r.status_code,201)

    def test_malformed_payloads_are_400_not_500(self):
        cases=[
            ('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':{'product':self.p.id}}),
            ('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':'2','size':'M'}]}),
            ('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':True,'size':'M'}]}),
            ('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':['nope']}),
            ('/api/v1/orders/',['not','a','dict']),
            ('/api/v1/reviews/',{'product':'abc','author_name':'C','rating':5,'text':'x'}),
            ('/api/v1/reviews/',{'product':self.p.id,'author_name':'C','rating':'5','text':'x'}),
            ('/api/v1/stock-notify/',{'product':'abc','email':'a@example.com'}),
            ('/api/v1/auth/register/',{'username':123,'password':'Str0ngPass!9'}),
            ('/api/v1/cart/sync/',{'session_key':'s','items':[{'product':self.p.id,'qty':'1'}]}),
            ('/api/v1/discounts/validate/',{'code':'WELCOME10','subtotal_afn':'1000'}),
        ]
        for url,payload in cases:
            r=self.c.post(url,payload,format='json')
            self.assertEqual(r.status_code,400,(url,payload,r.status_code))

    def test_status_transition_map(self):
        o=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        boss,btok=self.make_user('boss8t',is_staff=True,is_superuser=True); self.auth(btok)
        oid=o.data['id']
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'ready'},format='json').status_code,200)
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'confirmed'},format='json').status_code,400)
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'delivered'},format='json').status_code,200)
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'new'},format='json').status_code,400)
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'cancelled'},format='json').status_code,400)
        self.assertEqual(Order.objects.get(pk=oid).status,'delivered')

    def test_staff_forbidden_owner_actions(self):
        staff,stok=self.make_user('staff8',is_staff=True); self.auth(stok)
        self.assertEqual(self.c.get('/api/v1/admin/export/').status_code,403)
        self.assertEqual(self.c.get('/api/v1/admin/orders.csv').status_code,403)
        self.assertEqual(self.c.put('/api/v1/admin/settings/',{'business_name':'X'},format='json').status_code,403)
        self.assertEqual(self.c.post('/api/v1/admin/products/import/',{'csv':'slug,category,name_en,price_afn\nx-dress,traditional,X,100\n'},format='json').status_code,403)
        self.assertEqual(self.c.delete(f'/api/v1/admin/products/{self.p.id}/').status_code,403)
        # staff can still do day-to-day admin work
        self.assertEqual(self.c.get('/api/v1/admin/orders/').status_code,200)
        self.assertEqual(self.c.get('/api/v1/admin/settings/').status_code,200)
        boss,btok=self.make_user('boss8s',is_staff=True,is_superuser=True); self.auth(btok)
        self.assertEqual(self.c.get('/api/v1/admin/export/').status_code,200)

    def test_bulk_strict_bool_and_bounds(self):
        boss,btok=self.make_user('boss8b',is_staff=True,is_superuser=True); self.auth(btok)
        r=self.c.post('/api/v1/admin/products/bulk/',{'ids':[self.p.id],'active':'false'},format='json')
        self.assertEqual(r.status_code,400); self.p.refresh_from_db(); self.assertTrue(self.p.active)
        r=self.c.post('/api/v1/admin/products/bulk/',{'ids':[self.p.id],'active':False},format='json')
        self.assertEqual(r.status_code,200); self.p.refresh_from_db(); self.assertFalse(self.p.active)
        r=self.c.post('/api/v1/admin/products/bulk/',{'ids':[self.p.id],'price_afn':0},format='json'); self.assertEqual(r.status_code,400)
        r=self.c.post('/api/v1/admin/products/bulk/',{'ids':['x'],'active':True},format='json'); self.assertEqual(r.status_code,400)

    def test_csv_injection_in_items_escaped(self):
        Product.objects.filter(pk=self.p.pk).update(name_en='=2+5+cmd')
        o=self.c.post('/api/v1/orders/',{'customer_name':'@evil','phone':'0700000000','items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201)
        boss,btok=self.make_user('boss8c',is_staff=True,is_superuser=True); self.auth(btok)
        body=self.c.get('/api/v1/admin/orders.csv').content.decode()
        self.assertIn("'=2+5+cmd",body); self.assertIn("'@evil",body)

    def test_db_media_upload_and_custom_reference(self):
        import io; from PIL import Image; from django.core.files.uploadedfile import SimpleUploadedFile
        boss,btok=self.make_user('boss8m',is_staff=True,is_superuser=True); self.auth(btok)
        buf=io.BytesIO(); Image.new('RGB',(2400,1200),(110,36,52)).save(buf,'PNG')
        r=self.c.post('/api/v1/admin/upload/',{'image':SimpleUploadedFile('big.png',buf.getvalue(),content_type='image/png')},format='multipart')
        self.assertEqual(r.status_code,201); self.assertTrue(r.data['url'].startswith('http'))
        served=self.c.get(r.data['path']); self.assertEqual(served.status_code,200)
        im=Image.open(io.BytesIO(served.content)); self.assertLessEqual(max(im.size),1200); self.assertEqual(im.format,'JPEG')
        self.c.credentials()
        buf=io.BytesIO(); Image.new('RGB',(100,100),(10,20,30)).save(buf,'JPEG')
        r=self.c.post('/api/v1/custom-orders/',{'customer_name':'B','phone':'0700000000',
            'reference_image':SimpleUploadedFile('ref.jpg',buf.getvalue(),content_type='image/jpeg')},format='multipart')
        self.assertEqual(r.status_code,201); self.assertIn('/api/v1/media/',r.data['reference_image'])
        from urllib.parse import urlparse
        ref_path=urlparse(r.data['reference_image']).path
        self.assertEqual(self.c.get(ref_path).status_code,403)  # anonymous: private
        self.auth(btok)
        self.assertEqual(self.c.get(ref_path).status_code,200)  # staff can view
        self.c.credentials()
        r=self.c.post('/api/v1/custom-orders/',{'customer_name':'B','phone':'0700000000',
            'reference_image':SimpleUploadedFile('ref.jpg',b'notanimage',content_type='image/jpeg')},format='multipart')
        self.assertEqual(r.status_code,400)

    def test_seed_never_reactivates_welcome10_and_health_minimal(self):
        from .models import DiscountCode
        DiscountCode.objects.filter(code='WELCOME10').update(active=False,percent=25)
        call_command('seed_store')
        dc=DiscountCode.objects.get(code='WELCOME10')
        self.assertFalse(dc.active); self.assertEqual(dc.percent,25)
        h=self.c.get('/api/v1/health/')
        self.assertEqual(set(h.data),{'ok','service','db'})
        self.assertIn('Content-Security-Policy',h.headers); self.assertIn('Permissions-Policy',h.headers)

    def test_register_email_unique_lowercased(self):
        r=self.c.post('/api/v1/auth/register/',{'username':'first8','password':'Str0ngPass!9','email':'Person@Example.com'},format='json')
        self.assertEqual(r.status_code,201); self.assertEqual(User.objects.get(username='first8').email,'person@example.com')
        r=self.c.post('/api/v1/auth/register/',{'username':'second8','password':'Str0ngPass!9','email':'PERSON@example.com'},format='json')
        self.assertEqual(r.status_code,400)
        # similarity validator: password too close to username
        r=self.c.post('/api/v1/auth/register/',{'username':'similaruser','password':'similaruser1'},format='json')
        self.assertEqual(r.status_code,400)

    def test_password_reset_revokes_sessions_and_subject_en_fa(self):
        from .models import EmailOutbox
        u,tok=self.make_user(); refresh=tok.data['refresh']
        r=self.c.post('/api/v1/auth/password-reset/',{'email':'cust8@example.com'},format='json')
        self.assertEqual(r.status_code,200)
        subject=EmailOutbox.objects.latest('id').subject
        self.assertIn('Password reset',subject); self.assertNotIn('پټنوم',subject)
        body=EmailOutbox.objects.latest('id').body
        import re; m=re.search(r'uid=([^&]+)&token=(\S+)',body)
        r=self.c.post('/api/v1/auth/password-reset/confirm/',{'uid':m.group(1),'token':m.group(2),'password':'NewStr0ng!9'},format='json')
        self.assertEqual(r.status_code,200)
        self.assertEqual(self.c.post('/api/v1/auth/refresh/',{'refresh':refresh},format='json').status_code,401)

    def test_category_crud_filters_and_code_entropy(self):
        boss,btok=self.make_user('boss8k',is_staff=True,is_superuser=True); self.auth(btok)
        r=self.c.post('/api/v1/admin/categories/',{'slug':'party','name_en':'Party','name_fa':'محفل','sort':9},format='json')
        self.assertEqual(r.status_code,201); self.assertNotIn('name_ps',r.data)
        r=self.c.get('/api/v1/admin/categories/?q=party'); self.assertEqual(r.data['count'],1)
        r=self.c.get('/api/v1/admin/products/?q=burgundy&active=true'); self.assertEqual(r.data['count'],1)
        r=self.c.get('/api/v1/admin/orders/?status=new&q=nobody'); self.assertEqual(r.data['count'],0)
        # short/low-entropy codes rejected on create
        self.assertEqual(self.c.post('/api/v1/admin/discounts/',{'code':'SALE','percent':10},format='json').status_code,400)
        self.assertEqual(self.c.post('/api/v1/admin/discounts/',{'code':'SPRING-2027-X','percent':10},format='json').status_code,201)
        self.assertEqual(self.c.post('/api/v1/admin/gift-cards/',{'code':'GIFT1','amount_afn':1000,'balance_afn':1000},format='json').status_code,400)
        self.assertEqual(self.c.post('/api/v1/admin/gift-cards/',{'code':'GIFT-8K2P-77','amount_afn':1000,'balance_afn':1000},format='json').status_code,201)

    def test_serializer_validation(self):
        boss,btok=self.make_user('boss8v',is_staff=True,is_superuser=True); self.auth(btok)
        base={'slug':'valid-dress','category':self.p.category_id,'name_en':'Valid','name_fa':'معتبر',
              'price_afn':5000,'stock':3,'sizes':['M'],'colors':['Red'],
              'image_url':'/images/card/x.webp','worn_image_url':'/images/worn/x.webp'}
        for patch in [{'price_afn':0},{'compare_at_afn':4000},{'sizes':'M'},{'sizes':[1,2]},
                      {'colors':['Red',5]},{'image_url':'javascript:alert(1)'},{'image_url':'http://x.example/a.jpg'}]:
            r=self.c.post('/api/v1/admin/products/',{**base,**patch},format='json')
            self.assertEqual(r.status_code,400,patch)
        self.assertEqual(self.c.post('/api/v1/admin/products/',base,format='json').status_code,201)
        r=self.c.put('/api/v1/admin/settings/',{'delivery_days_min':5,'delivery_days_max':2},format='json')
        self.assertEqual(r.status_code,400)
        r=self.c.put('/api/v1/admin/settings/',{'delivery_days_min':2,'delivery_days_max':5},format='json')
        self.assertEqual(r.status_code,200)

    def test_import_url_scheme_and_only_provided_columns(self):
        boss,btok=self.make_user('boss8i',is_staff=True,is_superuser=True); self.auth(btok)
        before=Product.objects.get(slug='burgundy-traditional')
        csv_text=('slug,category,name_en,price_afn,image_url\n'
                  'burgundy-traditional,traditional,Renamed Dress,7000,javascript:alert(1)\n'
                  'burgundy-traditional,traditional,Renamed Dress,7000,https://cdn.example.com/a.jpg\n')
        r=self.c.post('/api/v1/admin/products/import/',{'csv':csv_text},format='json')
        self.assertEqual((r.data['updated'],len(r.data['errors'])),(1,1))
        after=Product.objects.get(slug='burgundy-traditional')
        self.assertEqual(after.name_en,'Renamed Dress'); self.assertEqual(after.price_afn,7000)
        # columns absent from the CSV keep their existing values
        self.assertEqual(after.stock,before.stock); self.assertEqual(after.sizes,before.sizes)
        self.assertEqual(after.colors,before.colors); self.assertEqual(after.worn_image_url,before.worn_image_url)

class Round10ColourTests(TestCase):
    def setUp(self):
        self.c=APIClient(); call_command('seed_store',verbosity=0)
    def test_every_garment_has_colourways(self):
        for p in Product.objects.all():
            self.assertGreaterEqual(len(p.colors),3,p.slug)
    def test_order_records_colour_and_rejects_bad_colour(self):
        p=Product.objects.get(slug='burgundy-traditional')
        base={'customer_name':'T','phone':'0700000000','city':'Kabul','address':'Street 1, Kabul','payment_method':'cod'}
        r=self.c.post('/api/v1/orders/',{**base,'items':[{'product':p.id,'size':'M','color':'Navy','qty':1}]},format='json')
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['items'][0]['color'],'Navy')
        r=self.c.post('/api/v1/orders/',{**base,'items':[{'product':p.id,'size':'M','color':'Neon','qty':1}]},format='json')
        self.assertEqual(r.status_code,400)

class VisitorLikeAnalyticsTests(TestCase):
    def setUp(self):
        call_command('seed_store',verbosity=0); self.c=APIClient()
        self.p=Product.objects.get(slug='burgundy-traditional')
    def _login(self,username,password):
        tok=self.c.post('/api/v1/auth/login/',{'username':username,'password':password},format='json')
        self.assertEqual(tok.status_code,200)
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
    def test_like_toggle_and_serializer_count(self):
        url=f'/api/v1/products/{self.p.slug}/like/'
        self.assertEqual(self.c.post(url,{},format='json').status_code,400)
        self.assertEqual(self.c.post(url,{'visitor_id':'bad id!'},format='json').status_code,400)
        self.assertEqual(self.c.post('/api/v1/products/no-such/like/',{'visitor_id':'visitor-1234'},format='json').status_code,404)
        r=self.c.post(url,{'visitor_id':'visitor-1234'},format='json')
        self.assertEqual((r.status_code,r.data['likes'],r.data['liked']),(200,1,True))
        # same visitor again = unlike; a second visitor is a separate like
        r=self.c.post(url,{'visitor_id':'visitor-1234'},format='json')
        self.assertEqual((r.data['likes'],r.data['liked']),(0,False))
        self.c.post(url,{'visitor_id':'visitor-aaaa'},format='json')
        self.c.post(url,{'visitor_id':'visitor-bbbb'},format='json')
        detail=self.c.get(f'/api/v1/products/{self.p.slug}/')
        self.assertEqual(detail.data['likes'],2)
        listing=self.c.get('/api/v1/products/')
        self.assertEqual({x['slug']:x['likes'] for x in listing.data}[self.p.slug],2)
        # logged-in liker is attached to the row
        User.objects.create_user('liker','liker@x.com','LikerPass!9')
        self._login('liker','LikerPass!9')
        self.c.post(url,{'visitor_id':'visitor-cccc'},format='json')
        from .models import ProductLike
        self.assertEqual(ProductLike.objects.get(visitor_id='visitor-cccc').user.username,'liker')
    def test_analytics_ingest_new_and_legacy_shapes(self):
        from .models import AnalyticsEvent
        ua='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
        r=self.c.post('/api/v1/analytics/event/',
            {'type':'visit','path':'/','referrer':'https://facebook.com/','visitor_id':'visitor-1234'},
            format='json',HTTP_USER_AGENT=ua,HTTP_X_VERCEL_IP_COUNTRY='AF',HTTP_X_VERCEL_IP_CITY='Kabul',
            REMOTE_ADDR='203.0.113.9')
        self.assertEqual(r.status_code,201)
        e=AnalyticsEvent.objects.get(kind='visit')
        self.assertEqual((e.visitor_id,e.country,e.city,e.device,e.browser),
                         ('visitor-1234','AF','Kabul','iPhone','Safari'))
        self.assertTrue(e.ip_hash); self.assertNotIn('203.0.113.9',e.ip_hash)
        r=self.c.post('/api/v1/analytics/event/',
            {'type':'product_view','path':f'/product/{self.p.slug}','product_slug':self.p.slug,'visitor_id':'visitor-1234'},
            format='json')
        self.assertEqual(r.status_code,201)
        self.assertEqual(AnalyticsEvent.objects.get(kind='product_view').product_id,self.p.id)
        # legacy funnel shape still works; clients cannot fake orders
        self.assertEqual(self.c.post('/api/v1/analytics/event/',
            {'kind':'view_product','product_slug':self.p.slug,'session_key':'cs-legacy1'},format='json').status_code,201)
        for bad in [{'type':'order'},{'type':'purchase'},{'type':'nope'},
                    {'type':'visit','visitor_id':'bad id!'},{'type':'visit','path':'https://evil.example/'}]:
            self.assertEqual(self.c.post('/api/v1/analytics/event/',bad,format='json').status_code,400,bad)
    def test_admin_visitors_auth_and_data(self):
        from .models import AnalyticsEvent
        self.assertEqual(self.c.get('/api/v1/admin/visitors/').status_code,401)
        User.objects.create_user('shopper','shopper@x.com','ShopperPass!9',first_name='Maryam')
        self._login('shopper','ShopperPass!9')
        self.assertEqual(self.c.get('/api/v1/admin/visitors/').status_code,403)  # customer, not staff
        # logged-in visit + like, anonymous visit, then a COD order
        self.c.post('/api/v1/analytics/event/',{'type':'visit','path':'/shop','visitor_id':'visitor-shop'},format='json')
        self.c.post(f'/api/v1/products/{self.p.slug}/like/',{'visitor_id':'visitor-shop'},format='json')
        self.c.credentials()
        self.c.post('/api/v1/analytics/event/',{'type':'visit','path':'/','visitor_id':'visitor-anon'},
                    format='json',HTTP_X_VERCEL_IP_COUNTRY='AF',HTTP_X_VERCEL_IP_CITY='Herat')
        o=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000','visitor_id':'visitor-anon',
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201)
        self.assertTrue(AnalyticsEvent.objects.filter(kind='purchase',visitor_id='visitor-anon').exists())
        User.objects.create_superuser('owner9','o9@x.com','OwnerPass!9')
        self._login('owner9','OwnerPass!9')
        r=self.c.get('/api/v1/admin/visitors/?limit=2')
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.data['today']['visits'],2)
        self.assertEqual(r.data['today']['unique_visitors'],2)
        self.assertEqual(r.data['today']['likes'],1)
        self.assertEqual(r.data['today']['orders'],1)
        self.assertEqual(len(r.data['recent']),2)  # limit honoured
        self.assertGreaterEqual(r.data['recent_total'],4)
        self.assertEqual(r.data['top_liked'][0]['slug'],self.p.slug)
        self.assertEqual(r.data['top_liked'][0]['likes'],1)
        full=self.c.get('/api/v1/admin/visitors/?limit=50').data
        named=[x for x in full['recent'] if not x['who']['anonymous']]
        anon=[x for x in full['recent'] if x['who']['anonymous']]
        self.assertTrue(any(x['who']['name']=='Maryam' and x['who']['email']=='shopper@x.com' for x in named))
        self.assertTrue(all(x['who']['name']=='Anonymous' for x in anon))
        self.assertTrue(any(x['city']=='Herat' for x in anon))
        self.assertTrue(any(x['type']=='order' for x in full['recent']))
        self.assertTrue(any(x['type']=='like' and x['product']['slug']==self.p.slug for x in full['recent']))

class BackendHardeningTests(TestCase):
    def setUp(self):
        from django.core.cache import cache; cache.clear()
        call_command('seed_store',verbosity=0); self.c=APIClient()
        self.p=Product.objects.get(slug='burgundy-traditional')
        self.owner=User.objects.create_superuser('owner-h','oh@x.com','OwnerPass!9')
        self.staff=User.objects.create_user('staff-h',password='StaffPass!9',is_staff=True)
    def login(self,u,pw):
        from django.core.cache import cache; cache.clear()
        tok=self.c.post('/api/v1/auth/login/',{'username':u,'password':pw},format='json')
        self.assertEqual(tok.status_code,200,tok.data)
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
    def real_product(self,**kw):
        from .models import Category
        defaults=dict(slug='real-dress',category=Category.objects.first(),name_en='Real Dress',
            name_fa='لباس واقعی',price_afn=5000,stock=10,sizes=['S','M'],colors=['Red','Blue'],
            image_url='https://cdn.example.com/card.jpg',worn_image_url='https://cdn.example.com/worn.jpg',
            is_sample=False,sku='RD-001',fabric_en='Velvet',fabric_fa='مخمل',
            variants=[{'color_en':'Red','color_fa':'سرخ','hex':'#8a2a35',
                       'card_url':'https://cdn.example.com/red.jpg','worn_url':'https://cdn.example.com/red-worn.jpg',
                       'side_url':'https://cdn.example.com/red-side.jpg','back_url':'https://cdn.example.com/red-back.jpg',
                       'size_stock':{'S':2,'M':3}},
                      {'color_en':'Blue','color_fa':'آبی','hex':'#22355e',
                       'card_url':'https://cdn.example.com/blue.jpg','worn_url':'https://cdn.example.com/blue-worn.jpg',
                       'side_url':'','back_url':'','size_stock':{'S':1,'M':4}}])
        defaults.update(kw)
        return Product.objects.create(**defaults)
    def order_payload(self,product,**kw):
        base={'customer_name':'Maryam','phone':'0701234567','city':'Kabul',
              'address':'Street 4, house 2','items':[{'product':product.id,'qty':1,'size':'M','color':'Red'}]}
        base.update(kw); return base

    def test_sample_gate_and_welcome_inactive_and_seed_no_overwrite(self):
        from .models import DiscountCode
        self.assertFalse(DiscountCode.objects.get(code='WELCOME10').active)
        with override_settings(ALLOW_SAMPLE_ORDERS=False):
            r=self.c.post('/api/v1/orders/',self.order_payload(self.p,items=[{'product':self.p.id,'qty':1,'size':'M','color':'Burgundy'}]),format='json')
            self.assertEqual(r.status_code,400); self.assertIn('sample',r.data['detail'])
        # seed never overwrites owner edits
        s=SiteSettings.load(); s.delivery_note_en='Owner note'; s.business_name='Real Shop'; s.save()
        Product.objects.filter(pk=self.p.pk).update(colors=['OwnerColour'])
        from .models import Category
        Category.objects.filter(slug='traditional').update(name_en='Owner Cat')
        call_command('seed_store',verbosity=0)
        s.refresh_from_db(); self.assertEqual((s.delivery_note_en,s.business_name),('Owner note','Real Shop'))
        self.p.refresh_from_db(); self.assertEqual(self.p.colors,['OwnerColour'])
        self.assertEqual(Category.objects.get(slug='traditional').name_en,'Owner Cat')

    def test_variants_synthesized_and_threshold_hidden(self):
        r=self.c.get(f'/api/v1/products/{self.p.slug}/')
        self.assertNotIn('low_stock_threshold',r.data)
        variants=r.data['variants']; self.assertEqual(len(variants),4)
        navy=[v for v in variants if v['color_en']=='Navy'][0]
        self.assertTrue(navy['card_url'].endswith('--navy.webp'))
        self.assertTrue(navy['side_url'].endswith('-side--navy.webp'))
        self.assertEqual(navy['color_fa'],'سرمه‌ای'); self.assertIn('M',navy['size_stock'])
        self.assertIn('updated_at',r.data); self.assertIn('fabric_en',r.data); self.assertIn('sku',r.data)
        self.login('staff-h','StaffPass!9')
        r=self.c.get(f'/api/v1/admin/products/{self.p.id}/')
        self.assertIn('low_stock_threshold',r.data)

    def test_variant_checkout_decrements_and_cancel_restores(self):
        prod=self.real_product()
        r=self.c.post('/api/v1/orders/',self.order_payload(prod,items=[{'product':prod.id,'qty':2,'size':'M','color':'سرخ'}]),format='json')
        self.assertEqual(r.status_code,201,r.data)
        self.assertEqual(r.data['items'][0]['color'],'Red')  # canonical EN stored
        prod.refresh_from_db(); self.assertEqual(prod.stock,8)
        self.assertEqual(prod.variants[0]['size_stock']['M'],1)
        # variant size stock exhausted even though total stock remains
        r=self.c.post('/api/v1/orders/',self.order_payload(prod,phone='0701234568',
            items=[{'product':prod.id,'qty':2,'size':'M','color':'Red'}]),format='json')
        self.assertEqual(r.status_code,400)
        # bad colour / bad size / Custom all rejected
        for item in ({'product':prod.id,'qty':1,'size':'M','color':'Green'},
                     {'product':prod.id,'qty':1,'size':'XL','color':'Red'},
                     {'product':prod.id,'qty':1,'size':'Custom','color':'Red'}):
            r=self.c.post('/api/v1/orders/',self.order_payload(prod,phone='0701234569',items=[item]),format='json')
            self.assertEqual(r.status_code,400,item)
        oid=Order.objects.latest('id').id
        self.login('owner-h','OwnerPass!9')
        r=self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'cancelled'},format='json')
        self.assertEqual(r.status_code,200,r.data)
        prod.refresh_from_db(); self.assertEqual(prod.stock,10)
        self.assertEqual(prod.variants[0]['size_stock']['M'],3)

    def test_checkout_validation_and_velocity(self):
        prod=self.real_product()
        raw=_APIClient()
        for patch in ({'city':''},{'address':'x'},{'email':'not-an-email'},
                      {'phone':'0700abc'},{'phone':'0000000'},{'phone':'123'}):
            payload=self.order_payload(prod,**patch)
            r=raw.post('/api/v1/orders/',payload,format='json')
            self.assertEqual(r.status_code,400,patch)
        with override_settings(ORDER_PHONE_LIMIT_24H=2):
            for i in range(2):
                r=self.c.post('/api/v1/orders/',self.order_payload(prod),format='json')
                self.assertEqual(r.status_code,201,r.data)
            r=self.c.post('/api/v1/orders/',self.order_payload(prod),format='json')
            self.assertEqual(r.status_code,429)
            r=self.c.post('/api/v1/orders/',self.order_payload(prod,phone='0709999999'),format='json')
            self.assertEqual(r.status_code,201)

    def test_idempotency_fingerprint_conflict_409(self):
        prod=self.real_product()
        payload=self.order_payload(prod)
        r1=self.c.post('/api/v1/orders/',payload,format='json',HTTP_IDEMPOTENCY_KEY='key-1')
        self.assertEqual(r1.status_code,201)
        r2=self.c.post('/api/v1/orders/',payload,format='json',HTTP_IDEMPOTENCY_KEY='key-1')
        self.assertEqual((r2.status_code,r2.data['code']),(200,r1.data['code']))
        changed=self.order_payload(prod,items=[{'product':prod.id,'qty':2,'size':'M','color':'Red'}])
        r3=self.c.post('/api/v1/orders/',changed,format='json',HTTP_IDEMPOTENCY_KEY='key-1')
        self.assertEqual(r3.status_code,409)
        self.assertEqual(Order.objects.count(),1)

    def test_bank_reservation_expiry_releases_stock(self):
        from django.utils import timezone
        from datetime import timedelta
        prod=self.real_product()
        s=SiteSettings.load(); s.bank_enabled=True; s.save()
        r=self.c.post('/api/v1/orders/',self.order_payload(prod,payment_method='bank',
            items=[{'product':prod.id,'qty':3,'size':'M','color':'Blue'}]),format='json')
        self.assertEqual(r.status_code,201,r.data); self.assertIsNotNone(r.data['reserved_until'])
        prod.refresh_from_db(); self.assertEqual(prod.stock,7)
        Order.objects.filter(pk=r.data['id']).update(reserved_until=timezone.now()-timedelta(hours=1))
        # next checkout lazily releases the expired reservation
        r2=self.c.post('/api/v1/orders/',self.order_payload(prod,phone='0705555555',
            items=[{'product':prod.id,'qty':1,'size':'S','color':'Red'}]),format='json')
        self.assertEqual(r2.status_code,201,r2.data)
        old=Order.objects.get(pk=r.data['id'])
        self.assertEqual(old.status,'cancelled'); self.assertTrue(old.reservation_released)
        prod.refresh_from_db(); self.assertEqual(prod.stock,9)  # 10 -1 (second order)
        self.assertEqual(prod.variants[1]['size_stock']['M'],4)

    def test_payment_ledger_refund_and_stats_exclude_refunded(self):
        from .models import PaymentRecord
        prod=self.real_product()
        r=self.c.post('/api/v1/orders/',self.order_payload(prod),format='json')
        oid=r.data['id']
        self.login('staff-h','StaffPass!9')
        # staff cannot touch money state
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'paid'},format='json').status_code,403)
        self.login('owner-h','OwnerPass!9')
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'status':'delivered'},format='json').status_code,200)
        stats=self.c.get('/api/v1/admin/stats/').data
        self.assertEqual(stats['revenue_afn'],5000)
        r=self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'refunded','restock':True},format='json')
        self.assertEqual(r.status_code,200,r.data)
        records=list(PaymentRecord.objects.filter(order_id=oid).values_list('kind','amount_afn','restock'))
        self.assertEqual(records,[('payment',5000,False),('refund',5000,True)])
        prod.refresh_from_db(); self.assertEqual(prod.stock,10)  # restocked
        stats=self.c.get('/api/v1/admin/stats/').data
        self.assertEqual((stats['revenue_afn'],stats['orders']),(0,0))
        # un-refund forbidden, second refund creates no second record
        self.assertEqual(self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'paid'},format='json').status_code,400)
        self.c.patch(f'/api/v1/admin/orders/{oid}/',{'payment_status':'refunded'},format='json')
        self.assertEqual(PaymentRecord.objects.filter(order_id=oid,kind='refund').count(),1)

    def test_staff_cannot_mint_money_or_reprice(self):
        prod=self.real_product()
        self.login('staff-h','StaffPass!9')
        self.assertEqual(self.c.post('/api/v1/admin/gift-cards/',{'code':'GIFT-STAFF-99','amount_afn':1000,'balance_afn':1000},format='json').status_code,403)
        self.assertEqual(self.c.post('/api/v1/admin/discounts/',{'code':'STAFF-DEAL-99','percent':50},format='json').status_code,403)
        self.assertEqual(self.c.post('/api/v1/admin/products/bulk/',{'ids':[prod.id],'price_percent':-50},format='json').status_code,403)
        self.assertEqual(self.c.patch(f'/api/v1/admin/products/{prod.id}/',{'price_afn':1},format='json').status_code,403)
        self.assertEqual(self.c.patch(f'/api/v1/admin/products/{prod.id}/',{'is_sample':True},format='json').status_code,403)
        # staff day-to-day edit still works and bumps updated_at
        r=self.c.patch(f'/api/v1/admin/products/{prod.id}/',{'name_en':'Real Dress v2'},format='json')
        self.assertEqual(r.status_code,200,r.data); self.assertEqual(r.data['name_en'],'Real Dress v2')
        self.login('owner-h','OwnerPass!9')
        self.assertEqual(self.c.post('/api/v1/admin/gift-cards/',{'code':'GIFT-OWNER-99','amount_afn':1000,'balance_afn':1000},format='json').status_code,201)

    def test_order_emails_queued_and_outbox_admin_retry_redact(self):
        from .models import EmailOutbox
        prod=self.real_product()
        with override_settings(ADMIN_ORDER_EMAIL='owner@example.com'):
            r=self.c.post('/api/v1/orders/',self.order_payload(prod,email='buyer@example.com'),format='json')
        self.assertEqual(r.status_code,201,r.data)
        rows=EmailOutbox.objects.filter(subject__icontains=r.data['code'])
        self.assertEqual(rows.count(),2)  # customer + admin
        self.assertTrue(all(x.status=='queued_no_smtp' for x in rows))  # honest, no SMTP
        self.login('staff-h','StaffPass!9')
        self.assertEqual(self.c.get('/api/v1/admin/email-outbox/').status_code,403)
        self.login('owner-h','OwnerPass!9')
        listing=self.c.get('/api/v1/admin/email-outbox/')
        self.assertEqual(listing.status_code,200); self.assertNotIn('body',listing.data[0])
        # with SMTP "configured" (locmem backend) retry sends + redacts
        with override_settings(EMAIL_HOST='smtp.example.com',
                               EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            call_command('retry_email_outbox',verbosity=0)
        rows=EmailOutbox.objects.filter(subject__icontains=r.data['code'])
        self.assertTrue(all(x.status=='sent' and x.body=='[sent — body redacted]' for x in rows))
        self.assertEqual(self.c.post(f'/api/v1/admin/email-outbox/{rows[0].id}/resend/',{},format='json').status_code,400)

    def test_sitemap_robots_exclude_samples(self):
        prod=self.real_product()
        r=self.c.get('/sitemap.xml'); self.assertEqual(r.status_code,200)
        body=r.content.decode()
        self.assertIn('/product/real-dress',body); self.assertNotIn('burgundy-traditional',body)
        self.assertIn('<lastmod>',body)
        r=self.c.get('/robots.txt'); self.assertEqual(r.status_code,200)
        self.assertIn('Disallow: /admin',r.content.decode())
        self.assertEqual(self.c.get('/api/v1/sitemap.xml').status_code,200)

    def test_csv_import_defaults_and_per_row_errors(self):
        self.login('owner-h','OwnerPass!9')
        csv_text=('slug,category,name_en,price_afn,sku\n'
                  'imported-dress,traditional,Imported,7000,IMP-001\n'
                  'this-slug-is-far-too-long-for-the-column-limit-and-must-be-rejected-by-validation-x,traditional,Long,7000,\n'
                  'dupe-sku,traditional,Dupe,7000,IMP-001\n'
                  'after-error,traditional,After,7000,\n')
        r=self.c.post('/api/v1/admin/products/import/',{'csv':csv_text},format='json')
        self.assertEqual(r.status_code,200,r.data)
        self.assertEqual(r.data['created'],2)  # rows after errors still applied
        self.assertEqual(len(r.data['errors']),2)
        imported=Product.objects.get(slug='imported-dress')
        self.assertFalse(imported.is_sample)  # explicit default: real product
        self.assertEqual(imported.sku,'IMP-001')

    def test_category_protect_and_analytics_strip_and_top_viewed(self):
        from .models import Category, AnalyticsEvent
        self.login('owner-h','OwnerPass!9')
        cat=Category.objects.get(slug='traditional')
        r=self.c.delete(f'/api/v1/admin/categories/{cat.id}/')
        self.assertEqual(r.status_code,400)
        self.assertTrue(Category.objects.filter(pk=cat.id).exists())
        self.c.credentials()
        r=self.c.post('/api/v1/analytics/event/',{'type':'product_view','product_slug':self.p.slug,
            'path':f'/product/{self.p.slug}?email=secret@example.com&phone=0700',
            'referrer':'https://facebook.com/post?token=abc','visitor_id':'visitor-hard1',
            'meta':{'email':'secret@example.com','size':'M'}},format='json')
        self.assertEqual(r.status_code,201)
        e=AnalyticsEvent.objects.latest('id')
        self.assertNotIn('?',e.path); self.assertNotIn('secret',e.path+e.referrer+str(e.meta))
        self.login('owner-h','OwnerPass!9')
        visitors=self.c.get('/api/v1/admin/visitors/').data
        self.assertEqual(visitors['top_viewed'][0]['slug'],self.p.slug)

    def test_register_email_claim_and_cors_header(self):
        from django.conf import settings as dj
        self.assertIn('idempotency-key',[h.lower() for h in dj.CORS_ALLOW_HEADERS])
        r=self.c.post('/api/v1/auth/register/',{'username':'claim1','password':'Str0ngPass!9','email':'Claim@Example.com'},format='json')
        self.assertEqual(r.status_code,201)
        from .models import EmailClaim
        self.assertTrue(EmailClaim.objects.filter(email='claim@example.com').exists())
        r=self.c.post('/api/v1/auth/register/',{'username':'claim2','password':'Str0ngPass!9','email':'CLAIM@example.com'},format='json')
        self.assertEqual(r.status_code,400)

    def test_production_fails_closed_without_secret(self):
        import os, subprocess, sys
        env={k:v for k,v in os.environ.items()
             if k not in ('DJANGO_SECRET_KEY','MYSQL_HOST','MYSQL_USER','MYSQL_PASSWORD','DJANGO_ALLOWED_HOSTS')}
        env['VERCEL']='1'
        proc=subprocess.run([sys.executable,'-c','import config.settings'],
                            cwd=str(_dj_settings.BASE_DIR),env=env,
                            capture_output=True,text=True,timeout=60)
        self.assertNotEqual(proc.returncode,0)
        self.assertIn('DJANGO_SECRET_KEY',proc.stderr)

class AutoPipelineTests(TestCase):
    def setUp(self):
        call_command('seed_store'); self.c=APIClient()
        User.objects.create_superuser('pipeowner','p@x.com','ownerpass123')
        tok=self.c.post('/api/v1/auth/login/',{'username':'pipeowner','password':'ownerpass123'},format='json')
        self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
    def _photo(self,color=(112,22,39)):
        import io
        from PIL import Image, ImageDraw
        from django.core.files.uploadedfile import SimpleUploadedFile
        im=Image.new('RGB',(600,800),(250,247,242)); d=ImageDraw.Draw(im)
        d.polygon([(300,80),(210,760),(390,760)],fill=color)      # dress shape
        d.ellipse([272,30,328,96],fill=(232,184,150))             # face (skin)
        buf=io.BytesIO(); im.save(buf,'JPEG')
        return SimpleUploadedFile('garment.jpg',buf.getvalue(),content_type='image/jpeg')
    def test_auto_product_queues_and_attach_finishes(self):
        r=self.c.post('/api/v1/admin/auto-product/',{
            'image':self._photo(),'name_en':'Test Auto Dress','name_fa':'لباس آزمایشی',
            'price_afn':'5000','stock':'7','sizes':'["S","M"]',
            'colours':'["Burgundy","Navy"]'},format='multipart')
        self.assertEqual(r.status_code,201,r.data)
        job=r.data['job']; self.assertEqual(job['status'],'awaiting_generation')
        self.assertEqual(job['steps']['card'],'done'); self.assertIn('chest',job['zoom_urls'])
        p=Product.objects.get(slug=r.data['slug'])
        self.assertFalse(p.active); self.assertFalse(p.is_sample); self.assertTrue(p.featured)
        # not public while building
        self.assertEqual(self.c.get(f"/api/v1/products/{p.slug}/").status_code,404)
        r2=self.c.post(f"/api/v1/admin/generation-jobs/{job['id']}/attach/",{
            'worn':self._photo(),'side':self._photo(),'back':self._photo()},format='multipart')
        self.assertEqual(r2.status_code,200,r2.data)
        self.assertEqual(r2.data['job']['status'],'ready')
        p.refresh_from_db()
        self.assertTrue(p.worn_image_url); self.assertEqual(len(p.variants),2)
        self.assertTrue(all(v['side_url'] and v['back_url'] for v in p.variants))
        self.assertNotEqual(p.variants[0]['worn_url'],p.variants[1]['worn_url'])
        # publish -> public with variants (hero/rail/shop pick it up)
        r3=self.c.patch(f'/api/v1/admin/products/{p.id}/',{'active':True},format='json')
        self.assertEqual(r3.status_code,200)
        detail=APIClient().get(f'/api/v1/products/{p.slug}/')
        self.assertEqual(detail.status_code,200)
        self.assertEqual(len(detail.data['variants']),2)
    def test_auto_product_requires_staff_and_fields(self):
        anon=APIClient()
        self.assertEqual(anon.post('/api/v1/admin/auto-product/',{},format='multipart').status_code,401)
        r=self.c.post('/api/v1/admin/auto-product/',{'name_en':'X'},format='multipart')
        self.assertEqual(r.status_code,400)
    def test_recolour_protects_skin(self):
        import numpy as np
        from . import pipeline
        im=pipeline.load_image(self._photo().read())
        out=np.asarray(pipeline.recolour_garment(im,'#22355e')).astype(int)
        orig=np.asarray(im).astype(int)
        face_diff=abs(out[45:80,285:315]-orig[45:80,285:315]).mean()
        dress=out[600:700,280:320].reshape(-1,3).mean(axis=0)
        self.assertLess(face_diff,6)          # face essentially unchanged
        self.assertGreater(dress[2],dress[0]) # dress now blue-dominant

class Round17Tests(TestCase):
    def setUp(self):
        call_command('seed_store',verbosity=0); self.c=APIClient()
        self.p=Product.objects.get(slug='burgundy-traditional')
    def make_user(self,name='r17cust',pw='Str0ngPass!9',**kw):
        u=User.objects.create_user(username=name,password=pw,email=f'{name}@example.com',**kw)
        tok=self.c.post('/api/v1/auth/login/',{'username':name,'password':pw},format='json')
        return u,tok
    def auth(self,tok): self.c.credentials(HTTP_AUTHORIZATION='Bearer '+tok.data['access'])
    def delivered_order(self,phone='0700000000',user=None):
        if user: self.auth(user[1])
        o=self.c.post('/api/v1/orders/',{'customer_name':'Buyer','phone':phone,
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201,o.data)
        Order.objects.filter(pk=o.data['id']).update(status='delivered',payment_status='paid')
        return o

    def test_verified_review_enforcement_and_edit(self):
        # wrong phone / not-yet-delivered / logged-in non-buyer all rejected
        o=self.c.post('/api/v1/orders/',{'customer_name':'B','phone':'0700000000',
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        base={'product':self.p.id,'author_name':'B','rating':5,'text':'Lovely'}
        r=self.c.post('/api/v1/reviews/',{**base,'order_code':o.data['code'],'phone':'0700000000'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(403,'review_order_not_delivered'))
        Order.objects.filter(pk=o.data['id']).update(status='delivered',payment_status='paid')
        r=self.c.post('/api/v1/reviews/',{**base,'order_code':o.data['code'],'phone':'0799999999'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(403,'review_not_verified'))
        r=self.c.post('/api/v1/reviews/',{**base,'order_code':o.data['code']},format='json')
        self.assertEqual(r.data['code'],'review_proof_incomplete')
        r=self.c.post('/api/v1/reviews/',{**base,'order_code':o.data['code'],'phone':'0700 000 000'},format='json')
        self.assertEqual(r.status_code,201,r.data)
        # re-post edits the same review and returns it to moderation
        Review.objects.filter(pk=r.data['id']).update(approved=True)
        r2=self.c.post('/api/v1/reviews/',{**base,'rating':4,'text':'Updated',
            'order_code':o.data['code'],'phone':'0700000000'},format='json')
        self.assertEqual((r2.status_code,r2.data['updated']),(200,True))
        self.assertEqual(Review.objects.filter(order_id=o.data['id']).count(),1)
        rev=Review.objects.get(pk=r.data['id'])
        self.assertEqual((rev.rating,rev.approved,rev.verified_purchase),(4,False,True))
        # admin approves verified; legacy unverified can never be approved
        boss,btok=self.make_user('r17boss',is_staff=True,is_superuser=True); self.auth(btok)
        legacy=Review.objects.create(product=self.p,author_name='Old',rating=5,text='legacy')
        r=self.c.patch(f'/api/v1/admin/reviews/{legacy.id}/',{'approved':True},format='json')
        self.assertEqual((r.status_code,r.data['code']),(400,'review_not_verified'))
        r=self.c.patch(f'/api/v1/admin/reviews/{rev.id}/',{'approved':True},format='json')
        self.assertEqual(r.status_code,200)
        self.c.credentials()
        detail=self.c.get(f'/api/v1/products/{self.p.slug}/')
        self.assertEqual(len(detail.data['reviews']),1)
        self.assertTrue(detail.data['reviews'][0]['verified_purchase'])
        self.assertNotIn('order_code',detail.data['reviews'][0])  # credential stays private
        self.assertEqual(detail.data['review_count'],1)

    def test_checkout_quote_discount_gift_expiry_and_free_delivery(self):
        from .models import DiscountCode, GiftCard
        from django.utils import timezone
        from datetime import timedelta
        SiteSettings.objects.filter(pk=1).update(delivery_fee_afn=500,free_delivery_threshold_afn=1000)
        DiscountCode.objects.create(code='R17-SAVE-10',percent=10,active=True,min_subtotal_afn=999999)
        items=[{'product':self.p.id,'qty':1,'size':'M'}]
        r=self.c.post('/api/v1/checkout/quote/',{'items':items,'discount_code':'R17-SAVE-10'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(400,'discount_min_subtotal'))
        self.assertEqual(r.data['params']['min_subtotal_afn'],999999)
        DiscountCode.objects.filter(code='R17-SAVE-10').update(min_subtotal_afn=0,
            expires_at=timezone.now()-timedelta(days=1))
        r=self.c.post('/api/v1/checkout/quote/',{'items':items,'discount_code':'R17-SAVE-10'},format='json')
        self.assertEqual(r.data['code'],'discount_expired')
        DiscountCode.objects.filter(code='R17-SAVE-10').update(expires_at=None)
        GiftCard.objects.create(code='R17-GIFT-99',amount_afn=1000,balance_afn=1000,
            expires_at=timezone.now()-timedelta(days=1))
        r=self.c.post('/api/v1/checkout/quote/',{'items':items,'gift_card_code':'R17-GIFT-99'},format='json')
        self.assertEqual(r.data['code'],'gift_card_expired')
        GiftCard.objects.filter(code='R17-GIFT-99').update(expires_at=None)
        stock=self.p.stock
        r=self.c.post('/api/v1/checkout/quote/',{'items':items,'discount_code':'R17-SAVE-10',
            'gift_card_code':'R17-GIFT-99'},format='json')
        self.assertEqual(r.status_code,200,r.data)
        self.assertEqual(r.data['delivery_fee_afn'],0)  # free-delivery threshold met
        self.assertEqual(r.data['total_afn'],
            self.p.price_afn-self.p.price_afn//10-1000)
        self.p.refresh_from_db(); self.assertEqual(self.p.stock,stock)  # quote mutates nothing
        self.assertEqual(GiftCard.objects.get(code='R17-GIFT-99').balance_afn,1000)
        # checkout itself applies the same free-delivery rule
        o=self.c.post('/api/v1/orders/',{'customer_name':'Q','phone':'0700000000','items':items},format='json')
        self.assertEqual(o.data['delivery_fee_afn'],0)

    def test_structured_error_codes_everywhere(self):
        r=self.c.get('/api/v1/products/no-such-slug/')
        self.assertEqual((r.status_code,r.data['code']),(404,'not_found'))
        r=self.c.post('/api/v1/orders/',{'customer_name':'A','phone':'0700000000',
            'items':[{'product':self.p.id,'qty':1,'size':'XXL'}]},format='json')
        self.assertEqual(r.data['code'],'invalid_size'); self.assertIn('product',r.data['params'])
        r=self.c.post('/api/v1/auth/login/',{'username':'nobody','password':'whatever123'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(401,'invalid_credentials'))
        r=self.c.get('/api/v1/admin/stats/')
        self.assertEqual(r.status_code,401); self.assertIn(r.data['code'],('not_authenticated','unauthenticated'))
        boss,btok=self.make_user('r17err',is_staff=True,is_superuser=True); self.auth(btok)
        r=self.c.post('/api/v1/admin/products/',{'slug':'x'},format='json')
        self.assertEqual(r.data['code'],'validation_error'); self.assertIn('fields',r.data)
        # private responses are no-store; public catalogue stays cacheable
        r=self.c.get('/api/v1/admin/stats/')
        self.assertIn('no-store',r.headers.get('Cache-Control',''))
        self.c.credentials()
        r=self.c.get('/api/v1/products/')
        self.assertIn('public',r.headers.get('Cache-Control',''))
        self.assertEqual(r.headers.get('Cross-Origin-Opener-Policy'),'same-origin')

    def test_login_lockout_and_totp_replay_and_disable_password(self):
        from .views import _totp_code
        from django.core.cache import cache
        u,tok=self.make_user('r17lock')
        self.c.credentials(); cache.clear()
        for _ in range(10):
            r=self.c.post('/api/v1/auth/login/',{'username':'r17lock','password':'wrong-pass-1'},format='json')
        self.assertIn(r.status_code,(401,429))
        cache.clear()  # IP throttle window passes; DB lockout must persist
        r=self.c.post('/api/v1/auth/login/',{'username':'r17lock','password':'Str0ngPass!9'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(429,'login_locked'))
        # 2FA: same code cannot be replayed for a second login
        cache.clear()
        u2,tok2=self.make_user('r17totp'); self.auth(tok2)
        setup=self.c.post('/api/v1/auth/2fa/setup/',{},format='json')
        code=_totp_code(setup.data['secret'])
        self.assertEqual(self.c.post('/api/v1/auth/2fa/confirm/',{'code':code},format='json').status_code,200)
        # disable needs the password too
        r=self.c.post('/api/v1/auth/2fa/disable/',{'code':code},format='json')
        self.assertEqual((r.status_code,r.data['code']),(403,'two_factor_password_required'))
        self.c.credentials()
        ch=self.c.post('/api/v1/auth/login/',{'username':'r17totp','password':'Str0ngPass!9'},format='json')
        ok=self.c.post('/api/v1/auth/login/2fa/',{'challenge':ch.data['challenge'],'code':code},format='json')
        self.assertEqual(ok.status_code,200,ok.data)
        ch=self.c.post('/api/v1/auth/login/',{'username':'r17totp','password':'Str0ngPass!9'},format='json')
        replay=self.c.post('/api/v1/auth/login/2fa/',{'challenge':ch.data['challenge'],'code':code},format='json')
        self.assertEqual(replay.status_code,401)

    def test_admin_tabs_backend(self):
        boss,btok=self.make_user('r17admin',is_staff=True,is_superuser=True)
        cust,ctok=self.make_user('r17buyer')
        o=self.delivered_order(user=(cust,ctok))
        self.c.credentials(); self.c.post('/api/v1/newsletter/',{'email':'sub@example.com'},format='json')
        self.c.post('/api/v1/stock-notify/',{'product':self.p.id,'email':'wait@example.com'},format='json')
        self.auth(btok)
        r=self.c.get('/api/v1/admin/customers/')
        self.assertEqual(r.status_code,200); self.assertTrue(any(x['username']=='r17buyer' and x['orders']==1 for x in r.data['results']))
        r=self.c.get('/api/v1/admin/newsletter/')
        self.assertEqual(r.data['count'],1)
        r=self.c.get('/api/v1/admin/stock-notify/?pending=1')
        self.assertEqual(len(r.data),1)
        r=self.c.post(f"/api/v1/admin/stock-notify/{r.data[0]['id']}/ack/",{},format='json')
        self.assertTrue(r.data['notified'])
        r=self.c.get('/api/v1/admin/stats/')
        for k in ('new_orders','returns_pending','subscribers','customers','generation_pending'):
            self.assertIn(k,r.data)
        # order contact correction + validation
        r=self.c.patch(f"/api/v1/admin/orders/{o.data['id']}/",{'phone':'0799 888 777','city':'Herat'},format='json')
        self.assertEqual((r.status_code,r.data['phone'],r.data['city']),(200,'0799888777','Herat'))
        r=self.c.patch(f"/api/v1/admin/orders/{o.data['id']}/",{'phone':'abc'},format='json')
        self.assertEqual((r.status_code,r.data['code']),(400,'invalid_phone'))
        # custom order quote/note + transition guard; note hidden from customers
        self.c.credentials()
        co=self.c.post('/api/v1/custom-orders/',{'customer_name':'C','phone':'0700000000','category':'abaya'},format='json')
        self.assertNotIn('admin_note',co.data)
        self.auth(btok)
        r=self.c.patch(f"/api/v1/admin/custom-orders/{co.data['id']}/",
            {'quoted_price_afn':9000,'admin_note':'call first','status':'confirmed'},format='json')
        self.assertEqual((r.status_code,r.data['quoted_price_afn']),(200,9000))
        r=self.c.patch(f"/api/v1/admin/custom-orders/{co.data['id']}/",{'status':'new'},format='json')
        self.assertEqual(r.data['code'],'invalid_status_transition')
        # audit pagination envelope only when asked
        r=self.c.get('/api/v1/admin/audit/')
        self.assertIsInstance(r.data,list)
        r=self.c.get('/api/v1/admin/audit/?limit=5&offset=0')
        self.assertIn('results',r.data); self.assertIn('count',r.data)
        # staff (non-owner) cannot list customers/newsletter
        staff,stok=self.make_user('r17staff',is_staff=True); self.auth(stok)
        self.assertEqual(self.c.get('/api/v1/admin/customers/').status_code,403)
        self.assertEqual(self.c.get('/api/v1/admin/newsletter/').status_code,403)

    def test_media_signed_custom_and_etag_and_delete_guard(self):
        import io
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf=io.BytesIO(); Image.new('RGB',(60,80),(120,30,60)).save(buf,'JPEG')
        img=SimpleUploadedFile('ref.jpg',buf.getvalue(),content_type='image/jpeg')
        co=self.c.post('/api/v1/custom-orders/',{'customer_name':'C','phone':'0700000000',
            'reference_image':img},format='multipart')
        self.assertEqual(co.status_code,201,co.data)
        boss,btok=self.make_user('r17media',is_staff=True,is_superuser=True); self.auth(btok)
        lst=self.c.get('/api/v1/admin/custom-orders/').data['results']
        signed=lst[0]['reference_image']
        self.assertIn('?t=',signed)
        self.c.credentials()
        # unsigned = forbidden; signed staff link works without a header
        path=signed.split('/api/v1')[1]
        self.assertEqual(self.c.get('/api/v1'+path.split('?')[0]).status_code,403)
        r=self.c.get('/api/v1'+path)
        self.assertEqual(r.status_code,200)
        self.assertIn('no-store',r.headers.get('Cache-Control',''))
        # public media: ETag conditional GET
        self.auth(btok)
        buf.seek(0)
        up=self.c.post('/api/v1/admin/upload/',{'image':SimpleUploadedFile('p.jpg',buf.getvalue(),content_type='image/jpeg')},format='multipart')
        self.assertEqual(up.status_code,201,up.data)
        self.c.credentials()
        r=self.c.get(up.data['path'])
        self.assertEqual(r.status_code,200); etag=r.headers.get('ETag'); self.assertTrue(etag)
        r=self.c.get(up.data['path'],HTTP_IF_NONE_MATCH=etag)
        self.assertEqual(r.status_code,304)
        # media library + delete (unreferenced ok)
        self.auth(btok)
        r=self.c.get('/api/v1/admin/media/?kind=product')
        self.assertTrue(any(x['key']==up.data['key'] for x in r.data['results']))
        r=self.c.delete(f"/api/v1/admin/media/{up.data['key']}/")
        self.assertEqual(r.status_code,200)

    def test_saved_address_checkout_and_track_estimate(self):
        cust,ctok=self.make_user('r17addr'); self.auth(ctok)
        a=self.c.post('/api/v1/auth/addresses/',{'customer_name':'Addr Buyer','phone':'0700000000',
            'city':'Kabul','address':'Street 9, Kabul','is_default':True},format='json')
        self.assertEqual(a.status_code,201,a.data)
        SiteSettings.objects.filter(pk=1).update(delivery_days_min=2,delivery_days_max=4)
        o=self.c.post('/api/v1/orders/',{'address_id':a.data['id'],
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual(o.status_code,201,o.data)
        self.assertEqual((o.data['customer_name'],o.data['city']),('Addr Buyer','Kabul'))
        # someone else's address id is not usable
        other,otok=self.make_user('r17addr2'); self.auth(otok)
        r=self.c.post('/api/v1/orders/',{'address_id':a.data['id'],
            'items':[{'product':self.p.id,'qty':1,'size':'M'}]},format='json')
        self.assertEqual((r.status_code,r.data['code']),(400,'address_not_found'))
        self.c.credentials()
        t=self.c.get(f"/api/v1/orders/track/?code={o.data['code']}&phone=0700000000")
        self.assertEqual(t.status_code,200)
        self.assertIsNotNone(t.data['delivery_estimate'])
        self.assertEqual(t.data['items'][0]['product_slug'],self.p.slug)
        self.assertFalse(t.data['items'][0]['can_review'])  # not delivered yet
