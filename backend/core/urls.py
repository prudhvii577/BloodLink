from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views as v
from .views import inventory, transfers

urlpatterns = [
    # Hospital-to-hospital stock and transfer endpoints.
    path('api/hospital/inventory/', inventory.inventory),
    path('api/hospital/stock-search/', inventory.find_stock),
    path('api/hospital/transfers/', transfers.transfers),
    path('api/hospital/transfers/<int:pk>/<str:action>/', transfers.transfer_action),

    path('api/users/register/', v.register),
    path('api/users/login/', TokenObtainPairView.as_view()),
    path('api/token/', TokenObtainPairView.as_view()),
    path('api/token/refresh/', TokenRefreshView.as_view()),
    path('api/users/logout/', v.logout),
    path('api/users/profile/', v.profile),
    path('api/components/', v.components),
    path('api/compatibility/', v.compatibility),
    path('api/requests/', v.requests),
    path('api/requests/<int:pk>/', v.request_detail),
    path('api/pledges/', v.pledges),
    path('api/pledges/<int:pk>/', v.pledge_detail),
    path('api/pledges/<int:pk>/withdraw/', v.withdraw),
    path('api/hospital/dashboard/', v.dashboard),
    path('api/hospital/requests/', v.hospital_requests),
    path('api/hospital/requests/<int:pk>/', v.hospital_detail),
    path('api/hospital/requests/<int:pk>/donors/', v.donors),
    path('api/hospital/requests/<int:pk>/pledges/', v.hospital_pledges),
    path('api/hospital/requests/<int:pk>/<str:action>/', v.lifecycle),
    path('api/hospital/pledges/<int:pk>/donate/', v.donate),
]
