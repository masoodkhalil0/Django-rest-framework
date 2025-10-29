from argparse import Namespace
from django.contrib import admin
from django.urls import path, include
from rest_framework import views
from api.views import *

urlpatterns = [

    path('excel/', ExportImportExcel.as_view()),
    path('pdf/', Generatepdf.as_view()),
    path('generic-student/', studentgeneric.as_view()),
    path('generic-student/<int:id>/', studentgeneric1.as_view()),
    path('student/',studentAPI.as_view()),
    path('student/<int:id>/',studentAPI.as_view()),
    path('register/',registeruser.as_view()),
]

