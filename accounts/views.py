from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth import authenticate, login

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import LoginForm
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache

from .captcha import render_captcha_png, store_captcha_in_session, verify_captcha
from .forms import CustomUserCreationForm, LoginForm

from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
@never_cache
def home(request):
    if request.user.is_authenticated:
        logout(request)  # 👤 Force logout of active sessions
        
    # Serves the public hero/landing template
    return render(request, 'accounts/home.html')
    
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('myapp:dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@never_cache
def captcha_image_view(request):
    """Generate a new CAPTCHA image and store its code in the session."""
    code = store_captcha_in_session(request)
    png_bytes = render_captcha_png(code)
    response = HttpResponse(png_bytes, content_type='image/png')
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    return response

@never_cache
def login_view(request):
    if request.user.is_authenticated:
        logout(request)
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            captcha_ok, captcha_error = verify_captcha(
                request, form.cleaned_data['captcha']
            )
            if not captcha_ok:
                form.add_error('captcha', captcha_error)
            else:
                username = form.cleaned_data['username']
                password = form.cleaned_data['password']
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user)
                    if user.user_type == 'vtc':
                        return redirect('vtc:dashboard')
                    elif user.user_type == 'mm':
                        return redirect('mm:dashboard')
                    elif user.user_type == 'aso':
                        return redirect('aso:dashboard')
                    elif user.user_type == 'sub':
                        return redirect('sub:dashboard')
                    elif user.user_type == 'cil':
                        return redirect('cil:dashboard')
                    elif user.is_superuser:
                        return redirect('/admin/')
                    else:
                        return redirect('accounts:home')
                else:
                    form.add_error(None, 'Invalid username or password')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


from django.contrib.auth import logout
from django.shortcuts import redirect

def custom_logout_view(request):
    logout(request)  # Logs out the user
    return redirect('accounts:login')  # Redirects to login page (you can change this)


