from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('missions.urls')),
    path('accounts/', include('accounts.urls')),
    path('fleet/', include('fleet.urls')),
    path('maintenance/', include('maintenance.urls')),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'missions.views.custom_404_view'
handler500 = 'missions.views.custom_500_view'