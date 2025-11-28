import uuid
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from .managers import CustomUserManager

class UserAccount(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        BORROWER = 'BORROWER', 'Borrower'
        LENDER = 'LENDER', 'Lender'
        ADMIN = 'ADMIN', 'Admin'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    uid = models.CharField(max_length=150, unique=True, help_text="Firebase UID")
    email = models.EmailField(unique=True, blank=False)
    full_name = models.CharField(max_length=255, blank=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.BORROWER)
    
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['uid', 'full_name']

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = 'User Account'
        verbose_name_plural = 'User Accounts'


# New Model for Borrower Details
class BorrowerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        primary_key=True,
        related_name='borrower_profile'
    )
    
    # Personal Information
    date_of_birth = models.DateField()
    
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    
    MARITAL_STATUS_CHOICES = [
        ('S', 'Single'), ('M', 'Married'), 
        ('D', 'Divorced'), ('W', 'Widowed')
    ]
    marital_status = models.CharField(max_length=1, choices=MARITAL_STATUS_CHOICES)
    
    # Addresses
    current_street_address = models.CharField(max_length=255)
    current_barangay = models.CharField(max_length=100)
    current_city = models.CharField(max_length=100)
    current_postal_code = models.CharField(max_length=10)
    
    permanent_street_address = models.CharField(max_length=255, blank=True, help_text="Leave blank if same as current address")
    permanent_barangay = models.CharField(max_length=100, blank=True)
    permanent_city = models.CharField(max_length=100, blank=True)
    permanent_postal_code = models.CharField(max_length=10, blank=True)
    
    # Contact
    contact_information = models.CharField(max_length=20, help_text="e.g., +639171234567")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.full_name}'s Borrower Profile"

# New Model for Lender Details
class LenderProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        primary_key=True,
        related_name='lender_profile'
    )
    
    # Page 1: Company Info
    company_name = models.CharField(max_length=255)
    street_address = models.CharField(max_length=255, blank=True, default='')
    barangay = models.CharField(max_length=100, blank=True, default='')
    city = models.CharField(max_length=100, blank=True, default='')
    postal_code = models.CharField(max_length=10, blank=True, default='')
    contact_person = models.CharField(max_length=255)
    contact_information = models.CharField(max_length=100, blank=True, default='')

    # Page 2: Regulatory Info
    sec_registration_number = models.CharField(max_length=100)
    certificate_of_authority = models.FileField(upload_to='lender/certificates/')
    company_tin_number_image = models.FileField(upload_to='lender/tin/')

    # Page 3: Operational Details
    loan_products_offered = models.TextField(help_text="Describe the types of loans you offer.")
    interest_rates_and_fees = models.TextField(help_text="Provide details on interest rates, fees, etc.")
    lending_policies = models.TextField(help_text="Summarize your lending policies and criteria.")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.company_name} Profile"