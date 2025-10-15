from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

# ✅ ใช้ view ตรงเพื่อผูกชื่อ 'home'
from reservation import views as rviews

urlpatterns = [
    path('admin/', admin.site.urls),

    # ใครเข้า '/' ให้ไปหน้า login ของเรา
    path('', RedirectView.as_view(pattern_name='accounts:login', permanent=False), name='root'),

    # ✅ คง 'home' ระดับโปรเจกต์
    path('home/', rviews.venues_list, name='home'),

    # ✅ include เส้นทางย่อยของ reservation (มี namespace = 'reservation' เพราะใน reservation/urls.py มี app_name)
    path('home/', include('reservation.urls')),

    # เส้นทางบัญชีผู้ใช้ของคุณ
    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),

    # ✅ allauth (จำเป็นสำหรับปุ่ม Google)
    path('accounts/', include('allauth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
