import firebase_admin
from firebase_admin import credentials
from django.conf import settings

def initialize_firebase():
    """
    Initializes the Firebase Admin SDK if it hasn't been initialized yet.
    """
    if not firebase_admin._apps:
        cred = credentials.Certificate(settings.FIREBASE_SERVICE_ACCOUNT_KEY)
        firebase_admin.initialize_app(cred)

# Call the function to initialize on Django startup
initialize_firebase()