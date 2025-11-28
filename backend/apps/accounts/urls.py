from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Page routes
    path('login/borrower/', views.borrower_login_view, name='borrower_login'),
    path('login/lender/', views.lender_login_view, name='lender_login'),

    # Borrower multi-step signup routes
    path('signup/borrower/', views.borrower_signup_view, name='borrower_signup'),
    path('signup/borrower/final/', views.borrower_signup_final_view, name='borrower_signup_final'),
    
    # Lender multi-step signup routes
    path('signup/lender/', views.lender_signup_view, name='lender_signup'),
    path('signup/lender/final/', views.lender_signup_final_view, name='lender_signup_final'),
    
    # API routes
    path('api/firebase-auth/', views.FirebaseRegisterLoginView.as_view(), name='firebase_auth'),
    path('api/complete-borrower-signup/', views.CompleteBorrowerSignupView.as_view(), name='complete_borrower_signup'),
    path('api/complete-lender-signup/', views.CompleteLenderSignupView.as_view(), name='complete_lender_signup'),
]