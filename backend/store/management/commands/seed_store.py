from django.core.management.base import BaseCommand
from store.models import Category, Product, SiteSettings, DiscountCode
CATS=[('traditional','سنتی افغانی','Afghan Traditional',1),('wedding','عروسی و محفل','Wedding & Occasion',2),('everyday','روزمره','Everyday',3),('abaya','عبایه','Abaya',4)]
# Sample designs only; get_or_create so re-seeding never resets real stock/prices.
# — owner replaces photos/prices/details tomorrow. Prices labelled sample in UI.
ITEMS=[
 ('burgundy-traditional','traditional','پیراهن سنتی عنابی','Burgundy Traditional Dress',6500,12,True),
 ('ivory-wedding','wedding','لباس عروسی سفید','Ivory Wedding Gown',18000,5,True),
 ('dusty-rose-occasion','wedding','پیراهن محفل صورتی','Dusty Rose Occasion Dress',8500,9,True),
 ('black-abaya','abaya','عبایه سیاه','Black Embroidered Abaya',4200,20,True),
 ('navy-traditional','traditional','پیراهن سنتی سرمه‌ای','Navy Traditional Dress',6800,11,False),
 ('cream-everyday','everyday','پیراهن روزمره کرمی','Cream Everyday Dress',3800,25,False),
 ('plum-velvet','wedding','پیراهن مخمل بنفش','Plum Velvet Gown',9800,7,False),
 ('terracotta-traditional','traditional','پیراهن سنتی آجری','Terracotta Traditional Dress',6200,14,False),
]
COLORS={'burgundy-traditional':['Burgundy','Navy','Plum','Charcoal'],'ivory-wedding':['Ivory','Blush','Champagne','Dusty Blue'],'dusty-rose-occasion':['Dusty Rose','Burgundy','Lilac','Ivory'],'black-abaya':['Black','Navy','Burgundy','Plum'],'navy-traditional':['Navy','Burgundy','Plum','Charcoal'],'cream-everyday':['Cream','Dusty Rose','Lilac','Dusty Blue'],'plum-velvet':['Plum','Burgundy','Navy','Black'],'terracotta-traditional':['Terracotta','Burgundy','Mustard','Plum']}
class Command(BaseCommand):
    help='Seed sample categories/designs (labelled sample; replace with real data)'
    def handle(self,*a,**k):
        cats={}
        for slug,fa,en,sort in CATS:
            # get_or_create only: re-seeding never overwrites owner edits
            # (category names, colours, settings, delivery notes, prices).
            cats[slug],_=Category.objects.get_or_create(slug=slug,defaults=dict(name_fa=fa,name_en=en,sort=sort))
        for slug,cat,fa,en,price,stock,feat in ITEMS:
            Product.objects.get_or_create(slug=slug,defaults=dict(category=cats[cat],name_fa=fa,name_en=en,
              desc_fa='طرح نمونه.',desc_en='Sample design.',
              price_afn=price,stock=stock,sizes=['S','M','L','XL','Custom'],colors=COLORS.get(slug,[]),image_url=f'/images/card/{slug}.webp',worn_image_url=f'/images/worn/{slug}.webp',is_sample=True,active=True,featured=feat))
        # Delivery notes: fill only when blank — never overwrite the owner's.
        s=SiteSettings.load(); changed=[]
        if not s.delivery_note_fa: s.delivery_note_fa='تحویل: جزئیات به‌زودی اعلام می‌شود'; changed.append('delivery_note_fa')
        if not s.delivery_note_en: s.delivery_note_en='Delivery details coming soon'; changed.append('delivery_note_en')
        if changed: s.save(update_fields=changed)
        # Seeded INACTIVE: a sample promo must not be live money. The owner
        # activates it deliberately in admin. get_or_create only: re-seeding
        # must never reactivate/reset a code the owner changed.
        DiscountCode.objects.get_or_create(code='WELCOME10',defaults=dict(percent=10,active=False))
        self.stdout.write(self.style.SUCCESS(f'Seeded {Product.objects.count()} sample designs'))
