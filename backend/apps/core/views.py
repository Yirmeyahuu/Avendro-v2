from django.shortcuts import render

def landing_page(request):
    """
    Render the main landing page
    """
    context = {
        'page_title': 'Avendro - Modern Lending Platform',
        'meta_description': 'Connect borrowers and lenders seamlessly on Avendro',
    }
    return render(request, 'landing/index.html', context)