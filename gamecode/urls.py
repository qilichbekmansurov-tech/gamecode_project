from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.accounts.urls')),
    # path('courses/', include('apps.courses.urls')),   # O'chirildi
    path('challenges/', include('apps.challenges.urls')),
    path('quizzes/', include('apps.quizzes.urls')),
    path('gamification/', include('apps.gamification.urls')),
    path('classroom/', include('apps.classroom.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('games/', include('apps.games.urls')),
    # path('api/', include('apps.courses.api_urls')),  # O'chirildi
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = 'GameCode Admin'
admin.site.site_title = 'GameCode'
admin.site.index_title = 'GameCode Administration'
