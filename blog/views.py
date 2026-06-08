from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Blog


def home(request):
    blogs = Blog.objects.all().order_by('-created_at')[:4]
    return render(request, 'home.html', {'blogs': blogs})


def blog_list(request):
    query = request.GET.get('q', '')
    blogs = Blog.objects.all().order_by('-created_at')

    if query:
        blogs = blogs.filter(title__icontains=query)

    return render(request, 'blog_list.html', {'blogs': blogs, 'query': query})


def blog_detail(request, id):
    blog = get_object_or_404(Blog, id=id)
    return render(request, 'blog_detail.html', {'blog': blog})


def register_page(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Account created successfully. Please login.")
        return redirect('login')

    return render(request, 'register.html')


def login_page(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')


def logout_page(request):
    logout(request)
    return redirect('home')


@login_required
def add_blog(request):
    if request.method == "POST":
        Blog.objects.create(
            title=request.POST.get('title'),
            category=request.POST.get('category'),
            content=request.POST.get('content'),
            image=request.FILES.get('image'),
            author=request.user
        )
        messages.success(request, "Blog published successfully.")
        return redirect('home')

    return render(request, 'add_blog.html')


@login_required
def my_blogs(request):
    blogs = Blog.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'my_blogs.html', {'blogs': blogs})


@login_required
def edit_blog(request, id):
    blog = get_object_or_404(Blog, id=id, author=request.user)

    if request.method == "POST":
        blog.title = request.POST.get('title')
        blog.category = request.POST.get('category')
        blog.content = request.POST.get('content')

        if request.FILES.get('image'):
            blog.image = request.FILES.get('image')

        blog.save()
        messages.success(request, "Blog updated successfully.")
        return redirect('my_blogs')

    return render(request, 'edit_blog.html', {'blog': blog})


@login_required
def delete_blog(request, id):
    blog = get_object_or_404(Blog, id=id, author=request.user)
    blog.delete()
    messages.success(request, "Blog deleted successfully.")
    return redirect('my_blogs')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')