from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from .views import *
urlpatterns = [
    path("post-chate/", PosteChate.as_view(), name="post_chate"),
    path("api/me/", CurrentUser.as_view(), name="current_user"),
    path("post-user/", PostUser.as_view(), name="post_user"),
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('conversations/', include('conversations.urls')),

    ]