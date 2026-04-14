from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('college/', include('college.urls')),
    path('tutor/', include('tutor.urls')),
    path('student/', include('student.urls')),
    path('contests/', include('contests.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
