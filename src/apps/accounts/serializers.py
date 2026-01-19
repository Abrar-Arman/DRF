from rest_framework import serializers
from django.db import transaction
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token

CustomUser = get_user_model()

class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = CustomUser
        fields = ['email', 'username', 'password', 'password2']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return data

    @transaction.atomic 
    def create(self, validated_data):
        validated_data.pop('password2')

        user = CustomUser.objects.create_user(**validated_data)

        token, _ = Token.objects.get_or_create(user=user)

        user.token = token.key

        return user

    

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(
        required=True,
        write_only=True
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
    )

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

       
        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password.")

        if not user.check_password(password):
            raise serializers.ValidationError("Invalid email or password.")
        
        token, _ = Token.objects.get_or_create(user=user)
        data['user'] = user
        data['token'] = token.key
        return data

    

