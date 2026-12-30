from django.contrib import admin
from django.urls import path, include
from store import views as store_views
urlpatterns=[path('django-admin/',admin.site.urls),path('api/v1/',include('store.urls')),
             path('sitemap.xml',store_views.sitemap_xml),path('robots.txt',store_views.robots_txt)]
