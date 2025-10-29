from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import student
from .serializers import *
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from rest_framework import generics
import datetime
from .helpers import save_pdf
from .fakers import generate_random_data
import pandas as pd
from django.conf import settings
import uuid
import os

class ExportImportExcel(APIView):

    def get(self, request):
        student_objs = student.objects.all()
        serializer = studentSerializer(student_objs, many=True)
        df = pd.DataFrame(serializer.data)
        filename = f'{uuid.uuid4()}.csv' 
        filepath = os.path.join(settings.MEDIA_ROOT, filename)
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
        df.to_csv(filepath, encoding='utf-8', index=False)
        
        return Response({
            'status': '200',
            'message': 'CSV exported successfully',
            'path': f'/media/{filename}'
        })

    def post(self, request):
        try:
            excel_file = request.FILES.get('excel_file')  
            
            if not excel_file:
                return Response({
                    'status': '400',
                    'message': 'No file uploaded'
                }, status=status.HTTP_400_BAD_REQUEST)
        
            excelupload_obj = Excelfileupload.objects.create(
                Excelfileupload=excel_file 
            )
            
            df = pd.read_csv(excelupload_obj.Excelfileupload.path)
            print(df.values.tolist())
            
            for index, row in df.iterrows():
                student.objects.create(
                    name=row['name'],
                    age=row['age'],
                    address=row.get('address', None),
                    father_name=row['father_name']
                )
            
            return Response({
                'status': '200',
                'message': 'CSV imported successfully',
                'rows_imported': len(df)
            })
            
        except Exception as e:
            return Response({
                'status': '400',
                'message': f'Error importing CSV: {str(e)}'
            }, status=status.HTTP_400_BAD_REQUEST)

class studentgeneric(generics.ListAPIView, generics.CreateAPIView):
    queryset = student.objects.all()
    serializer_class = studentSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

class studentgeneric1(generics.UpdateAPIView, generics.DestroyAPIView):
    queryset = student.objects.all()
    serializer_class = studentSerializer
    lookup_field = 'id'
    authentication_classes = [JWTAuthentication]


class Generatepdf(APIView):
    def get(self, request):
        student_objs = generate_random_data(50)
        params = {
            'today' : datetime.date.today(),
            'student_objs': student_objs
        } 
        file_name, status = save_pdf(params)

        if not status:
            return Response({'status': '400'})
        
        return Response({'status': '200', 'path': f'/media/{file_name}.pdf'})

class registeruser(APIView):

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            user = User.objects.get(username=serializer.data['username'])
            if not user.is_active:
                raise AuthenticationFailed("User is not active")
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class studentAPI(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    pagination_class = None
    search_fields = ['name', 'father_name']
    ordering_fields = ['age', 'name']

    def get(self, request, id=None):
        if id:
            # Get single student
            try:
                student_obj = student.objects.get(id=id)
                serializer = studentSerializer(student_obj)
                print(request.user)
                return Response(serializer.data)
            except student.DoesNotExist:
                return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Get all students
            students = student.objects.all()
            serializer = studentSerializer(students, many=True)
            print(request.user)
            return Response(serializer.data)   

    def post(self, request):
        serializer = studentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def put(self, request, id):
        try:
            student_obj = student.objects.get(id=id)
        except student.DoesNotExist:
            return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = studentSerializer(student_obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request, id):
        try:
            student_obj = student.objects.get(id=id)  # Fixed: use id from URL
        except student.DoesNotExist:
            return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = studentSerializer(student_obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, id):
        try:
            student_obj = student.objects.get(id=id)
        except student.DoesNotExist:
            return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
        
        student_obj.delete()
        return Response({'message': 'Student deleted successfully'}, status=status.HTTP_204_NO_CONTENT)