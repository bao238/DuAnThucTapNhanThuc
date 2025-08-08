from django.shortcuts import render
from django.http import HttpResponse, HttpResponseRedirect
from .forms import RegistrationForm
from ecommerce.models import Product
# Create your views here.
def index(request):
    products = Product.objects.filter(available=True)
    return render(request, 'page/home.html', {'products': products})
    
def contact(request):
    return render(request, 'page/contact.html')

def post(request):
    return render(request, 'page/post.html')

def error_404_view(request, exception):
    return render(request, '404.html', status=404)

def error_500_view(request):
    return render(request, '500.html', status=500)

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect('/')
    else:
        form = RegistrationForm()
    
    return render(request, 'page/register.html', {'form': form})
def search(request):
    return render(request, 'page/search.html')