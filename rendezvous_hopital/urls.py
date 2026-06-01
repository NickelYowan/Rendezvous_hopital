from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from rendezvous_hopital.views import RendezVousViewSet, DocumentViewSet, creneaux_disponibles
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.contrib.auth import views as auth_views

# Définition du router DRF
router = routers.DefaultRouter()
router.register(r'reservations', RendezVousViewSet)
router.register(r'documents', DocumentViewSet)

# URLs disponibles
urlpatterns = [
    path('admin/', admin.site.urls),     # interface d’administration Django
    path('', include(router.urls)),      # endpoints REST exposés par DRF
    path('auth/', include('dj_rest_auth.urls')),
    path('auth/registration/', include('dj_rest_auth.registration.urls')),
    path("api/creneaux/", creneaux_disponibles),

    # JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Password reset
    path('password-reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
