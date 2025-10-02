from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import RedirectView
from django.views.static import serve
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.views import UserViewSet
from vents.views import VentViewSet
from django.conf import settings
from django.conf.urls.static import static
import os

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'vents', VentViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/verify-email/<str:token>/', UserViewSet.as_view({'get': 'verify_email'}), name='verify-email'),
    path('api/forgot-password/', UserViewSet.as_view({'post': 'forgot_password'}), name='forgot-password'),
    path('api/reset-password/<str:uidb64>/<str:token>/', UserViewSet.as_view({'post': 'reset_password'}), name='reset-password'),
    re_path(r'^.*$', serve, {'document_root': os.path.join(settings.STATIC_ROOT, 'build'), 'path': 'index.html'}),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)