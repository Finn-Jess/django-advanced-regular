from django.urls import path
from .views import (
    OperatorLoginView,
    OperatorLogoutView,
    OperatorProfileDetailView,
    OperatorProfileUpdateView,
    OperatorRegisterView,
)

app_name = 'accounts'

urlpatterns = [
    path('register/', OperatorRegisterView.as_view(), name='register'),
    path('login/', OperatorLoginView.as_view(), name='login'),
    path('logout/', OperatorLogoutView.as_view(), name='logout'),
    path('profile/', OperatorProfileDetailView.as_view(), name='profile_detail'),
    path('profile/edit/', OperatorProfileUpdateView.as_view(), name='profile_edit'),
]