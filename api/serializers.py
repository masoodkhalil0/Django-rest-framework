from rest_framework import serializers
from .models import *
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password']

    def create(self, validated_data):
        user = User.objects.create(username=validated_data['username'])
        user.set_password(validated_data['password'])
        user.save()
        return user


class studentSerializer(serializers.ModelSerializer):

    User = UserSerializer(read_only=True)
    categories = serializers.StringRelatedField(many=True, read_only=True)
    # books= bookSerializer(many=True, read_only=True)
    class Meta:
        model = student
        fields = '__all__'

    def validate(self, data):
        if data ['age'] <18:
            raise serializers.ValidationError("Age must be at least 18")
        return data
    def validate_name(self, value):
        if type(value) != str or len(value) <3:
            raise serializers.ValidationError("Name should not contain numbers and  must be at least 3 characters long")
        return value
    def validate_father_name(self, value):
        if type(value) != str or len(value) <3:
            raise serializers.ValidationError("Father's Name should not contain numbers and  must be at least 3 characters long")
        return value
    
class categorySerializer(serializers.ModelSerializer):

    student = studentSerializer(many=True, read_only=True)
    class Meta:
        model = category
    
        fields = '__all__'


class bookSerializer(serializers.ModelSerializer):
    category = categorySerializer()
    student = studentSerializer(many=True, read_only=True)
    class Meta:
        model = book
        fields = '__all__'