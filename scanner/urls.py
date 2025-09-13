from django.urls import path
from . import views

app_name = 'scanner'

urlpatterns = [
    path('', views.scanner_home, name='scanner_home'),
    path('mobile/', views.create_mobile_session, name='create_mobile_session'),
    path('status/<str:session_id>/', views.scanner_status, name='scanner_status'),
    path('mobile/<str:session_id>/', views.mobile_scanner, name='mobile_scanner'),
    path('connect/<str:session_id>/', views.connect_mobile_scanner, name='connect_mobile_scanner'),
    path('heartbeat/<str:session_id>/', views.mobile_scanner_heartbeat, name='mobile_scanner_heartbeat'),
    path('barcode/<str:session_id>/', views.receive_barcode, name='receive_barcode'),
]