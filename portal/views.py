import requests
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponseRedirect

def login_view(request):
    """Shows the login page. If already logged in, redirect to dashboard."""
    if request.COOKIES.get('access_token'):
        return redirect('dashboard')
    return render(request, 'portal/login.html')

def dashboard_view(request):
    """Fetches profiles from the backend API using the user's cookie."""
    token = request.COOKIES.get('access_token')
    if not token:
        return redirect('login')

    # Get the current page from the URL (default to 1)
    page = request.GET.get('page', 1)
    
    # Talk to our Backend API
    headers = {
        'Authorization': f'Bearer {token}',
        'X-API-Version': '1'
    }
    
    response = requests.get(f"{settings.BACKEND_API_URL}/api/profiles?page={page}&limit=10", headers=headers)

    # If the token expired, send them back to login
    if response.status_code == 401:
        response = redirect('login')
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        return response

    data = response.json()
    
    # Render the HTML template with the data
    context = {
        'profiles': data.get('data', []),
        'meta': data  # Contains total_pages, current page, links, etc.
    }
    return render(request, 'portal/dashboard.html', context)

def logout_view(request):
    """Calls the backend logout API, then clears local cookies."""
    token = request.COOKIES.get('refresh_token')
    if token:
        requests.post(f"{settings.BACKEND_API_URL}/auth/logout", json={'refresh_token': token})
    
    response = redirect('login')
    response.delete_cookie('access_token')
    response.delete_cookie('refresh_token')
    return response

def search_view(request):
    """Hits the /api/profiles/search endpoint."""
    token = request.COOKIES.get('access_token')
    if not token: return redirect('login')

    query = request.GET.get('q', '')
    context = {'query': query, 'profiles': [], 'meta': None, 'error': None}

    if query:
        headers = {'Authorization': f'Bearer {token}', 'X-API-Version': '1'}
        response = requests.get(f"{settings.BACKEND_API_URL}/api/profiles/search?q={query}", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            context['profiles'] = data.get('data', [])
            context['meta'] = data
        else:
            context['error'] = response.json().get('message', 'Search failed.')

    return render(request, 'portal/search.html', context)


def profile_detail_view(request, profile_id):
    """Hits the /api/profiles/{id} endpoint."""
    token = request.COOKIES.get('access_token')
    if not token: return redirect('login')

    headers = {'Authorization': f'Bearer {token}', 'X-API-Version': '1'}
    response = requests.get(f"{settings.BACKEND_API_URL}/api/profiles/{profile_id}", headers=headers)

    if response.status_code == 200:
        profile_data = response.json().get('data', {})
        return render(request, 'portal/detail.html', {'profile': profile_data})
    
    return render(request, 'portal/detail.html', {'error': 'Profile not found.'})


def account_view(request):
    """Hits the /auth/me endpoint."""
    token = request.COOKIES.get('access_token')
    if not token: return redirect('login')

    headers = {'Authorization': f'Bearer {token}', 'X-API-Version': '1'}
    response = requests.get(f"{settings.BACKEND_API_URL}/auth/me", headers=headers)

    if response.status_code == 200:
        user_data = response.json().get('data', {})
        return render(request, 'portal/account.html', {'user': user_data})
    
    return redirect('login')