from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # หน้าแรกของเว็บ → เด้งไปหน้า login
    path('', RedirectView.as_view(pattern_name='accounts:login', permanent=False), name='root'),

    # auth
    path('accounts/', include(('accounts.urls', 'accounts'), namespace='accounts')),

    # ย้ายหน้าหลักของระบบไปอยู่ใต้ /home/ (ชื่อ route ยังใช้ 'home' เหมือนเดิม)
    path('home/', include('reservation.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
