from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('import-csv/', views.import_csv, name='import_csv'),
    path('update-api/', views.update_api, name='update_api'),
    path('update-weather/', views.update_weather, name='update_weather'),
    path('update-trafic/',views.update_trafic, name='update_trafic'),
    path('update-trafic/',views.update_trafic,name='update_trafic'),
    path("map/",views.map_view,name="map"),
    path('logout/', views.logout_view, name='logout'),
]
