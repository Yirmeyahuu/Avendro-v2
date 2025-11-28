import json
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from firebase_admin import auth

from .serializers import FirebaseUserSerializer
from .forms import LenderStep1Form, LenderStep2Form, LenderStep3Form, BorrowerStep1Form
from .models import LenderProfile, BorrowerProfile

User = get_user_model()

# --- Helper Functions ---

def get_firebase_config():
    """Helper function to build the Firebase config dictionary."""
    return {
        "apiKey": settings.FIREBASE_API_KEY,
        "authDomain": settings.FIREBASE_AUTH_DOMAIN,
        "projectId": settings.FIREBASE_PROJECT_ID,
        "storageBucket": settings.FIREBASE_STORAGE_BUCKET,
        "messagingSenderId": settings.FIREBASE_MESSAGING_SENDER_ID,
        "appId": settings.FIREBASE_APP_ID,
    }

# --- Standard Page Views ---

def borrower_login_view(request): # Rename this view
    context = {'firebase_config': get_firebase_config()}
    return render(request, 'accounts/login.html', context)

def lender_login_view(request): # Add this new view
    """Renders the login page for Lenders."""
    context = {'firebase_config': get_firebase_config()}
    return render(request, 'accounts/lender_login.html', context)


# --- Lender Multi-step Signup View ---

LENDER_FORMS = [
    ("step1", LenderStep1Form),
    ("step2", LenderStep2Form),
    ("step3", LenderStep3Form),
]

def lender_signup_view(request):
    step = request.GET.get('step', 'step1')
    
    # Get the form for the current step
    current_step_index = next((i for i, (key, _) in enumerate(LENDER_FORMS) if key == step), 0)
    form_key, form_class = LENDER_FORMS[current_step_index]

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            # Store form data in the session
            session_data = request.session.get('lender_signup_data', {})
            session_data.update(form.cleaned_data)
            request.session['lender_signup_data'] = session_data

            # Redirect to the next step or the final step
            if current_step_index + 1 < len(LENDER_FORMS):
                next_form_key, _ = LENDER_FORMS[current_step_index + 1]
                return redirect(f"{request.path}?step={next_form_key}")
            else:
                # Go to the final account creation step
                return redirect('accounts:lender_signup_final')
    else:
        form = form_class()

    return render(request, f'accounts/lender_signup_{step}.html', {'form': form})


def lender_signup_final_view(request):
    """The final step where the user creates their Firebase account."""
    # Pass all session data to the template
    lender_data = request.session.get('lender_signup_data', {})
    if not lender_data:
        return redirect('accounts:lender_signup') # Redirect if session is empty

    context = {
        'firebase_config': get_firebase_config(),
        'lender_data': json.dumps(lender_data, default=str) # Convert to JSON for JS
    }
    return render(request, 'accounts/lender_signup_step4.html', context)

# --- Borrower Multi-step Signup Views ---

def borrower_signup_view(request):
    """Handles the first step of borrower registration (Personal Info)."""
    if request.method == 'POST':
        form = BorrowerStep1Form(request.POST)
        if form.is_valid():
            request.session['borrower_signup_data'] = form.cleaned_data
            return redirect('accounts:borrower_signup_final')
    else:
        form = BorrowerStep1Form()
    return render(request, 'accounts/borrower_signup_step1.html', {'form': form})

def borrower_signup_final_view(request):
    """The final step where the borrower creates their Firebase account."""
    borrower_data = request.session.get('borrower_signup_data', {})
    if not borrower_data:
        return redirect('accounts:borrower_signup')

    context = {
        'firebase_config': get_firebase_config(),
        'borrower_data': json.dumps(borrower_data, default=str)
    }
    return render(request, 'accounts/borrower_signup_step2.html', context)


# --- API Views ---

class FirebaseRegisterLoginView(APIView):
    """Handles basic user login/registration (e.g., for Borrowers)."""
    permission_classes = [permissions.AllowAny]
    serializer_class = FirebaseUserSerializer
    # ... (This view remains the same as before, no changes needed)


class CompleteBorrowerSignupView(APIView):
    """API endpoint to finalize Borrower registration."""
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        id_token = request.data.get('id_token')
        borrower_data = request.data.get('borrower_data', {})

        if not id_token or not borrower_data:
            return Response({'error': 'Missing ID token or borrower data.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            decoded_token = auth.verify_id_token(id_token)
            uid = decoded_token['uid']
            email = decoded_token['email']
            full_name = decoded_token.get('name', '')

            user, created = User.objects.get_or_create(
                uid=uid,
                defaults={'email': email, 'full_name': full_name, 'role': User.Role.BORROWER}
            )

            if created:
                BorrowerProfile.objects.create(user=user, **borrower_data)

            if 'borrower_signup_data' in request.session:
                del request.session['borrower_signup_data']

            return Response({'message': 'Borrower account created successfully.'}, status=status.HTTP_201_CREATED)

        except auth.InvalidIdTokenError:
            return Response({'error': 'Invalid Firebase ID token.'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CompleteLenderSignupView(APIView):
    """
    API endpoint to finalize Lender registration.
    Receives Firebase token AND lender profile data.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        id_token = request.data.get('id_token')
        lender_data = request.data.get('lender_data', {})

        if not id_token or not lender_data:
            return Response({'error': 'Missing ID token or lender data.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 1. Verify Firebase token
            decoded_token = auth.verify_id_token(id_token)
            uid = decoded_token['uid']
            email = decoded_token['email']
            full_name = decoded_token.get('name', '')

            # 2. Create the UserAccount
            user, created = User.objects.get_or_create(
                uid=uid,
                defaults={
                    'email': email,
                    'full_name': full_name,
                    'role': User.Role.LENDER # Set the role to Lender
                }
            )

            if not created and hasattr(user, 'lender_profile'):
                 return Response({'message': 'User already exists and is a lender.'}, status=status.HTTP_200_OK)

            # 3. Create the LenderProfile
            LenderProfile.objects.update_or_create(
                user=user,
                defaults=lender_data
            )
            
            # 4. Clear session data
            if 'lender_signup_data' in request.session:
                del request.session['lender_signup_data']

            return Response({'message': 'Lender account created successfully.'}, status=status.HTTP_201_CREATED)

        except auth.InvalidIdTokenError:
            return Response({'error': 'Invalid Firebase ID token.'}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
