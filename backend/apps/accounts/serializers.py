from rest_framework import serializers

class FirebaseUserSerializer(serializers.Serializer):
    """
    Serializer for validating the Firebase ID token sent from the frontend.
    """
    id_token = serializers.CharField(max_length=2500, help_text="Firebase ID Token")