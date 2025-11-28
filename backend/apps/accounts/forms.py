from django import forms
from .models import LenderProfile, BorrowerProfile


class BorrowerStep1Form(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Define common Tailwind classes for all input fields
        common_classes = "mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
        
        # Apply the classes to all fields
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': common_classes})

    class Meta:
        model = BorrowerProfile
        fields = [
            'date_of_birth', 'gender', 'marital_status',
            'contact_information',
            'current_street_address', 'current_barangay', 'current_city', 'current_postal_code',
            'permanent_street_address', 'permanent_barangay', 'permanent_city', 'permanent_postal_code',
        ]
        # Set the widget type for the date field
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

class LenderStep1Form(forms.ModelForm):
    class Meta:
        model = LenderProfile
        fields = [
            'company_name', 'street_address', 'barangay', 
            'city', 'postal_code', 'contact_person', 'contact_information'
        ]

class LenderStep2Form(forms.ModelForm):
    class Meta:
        model = LenderProfile
        fields = ['sec_registration_number', 'certificate_of_authority', 'company_tin_number_image']

class LenderStep3Form(forms.ModelForm):
    class Meta:
        model = LenderProfile
        fields = ['loan_products_offered', 'interest_rates_and_fees', 'lending_policies']