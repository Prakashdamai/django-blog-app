from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
import razorpay
from django.conf import settings

from .models import Post, Author
from .forms import PostForm


# ========= POST DASHBOARD + CRUD (using Django auth) =========

@login_required
def dashboard(request):
    # show only posts of logged-in user, not soft-deleted
    posts = Post.objects.filter(author=request.user, is_deleted=False).order_by('-created_at')
    return render(request, 'blog/dashboard.html', {'posts': posts})


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user   # link post to logged-in user
            post.save()
            return redirect('dashboard')
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user, is_deleted=False)

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = PostForm(instance=post)

    return render(request, 'blog/post_form.html', {'form': form})


@login_required
def soft_delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user, is_deleted=False)
    post.is_deleted = True
    post.save()
    return redirect('dashboard')


# ========= REGISTRATION VIEW (User + Author) =========

def User_register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        # 1. Check empty fields
        if not username or not email or not password or not confirm_password:
            messages.error(request, "All fields are required.")
            return render(request, 'blog/registration.html')

        # 2. Email format validation
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Enter a valid email address.")
            return render(request, 'blog/registration.html')

        # 3. Password match
        if password != confirm_password:
            messages.error(request, "Password and Confirm Password must be same.")
            return render(request, 'blog/registration.html')

        # 4. Unique username check
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'blog/registration.html')

        # ✅ Create User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # ✅ Create Author using same view
        Author.objects.create(user=user)

        messages.success(request, "Registration successful! You can now log in.")
        return redirect('login')   # /accounts/login/

    # GET request
    return render(request, 'blog/registration.html')



def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            request.session['user_id'] = user.id  # store id in session for assignment
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'blog/login.html')


def logout_view(request):
    # log out user and clear session
    logout(request)          # Django auth logout
    request.session.flush()  # extra: clears all session data
    return redirect('login') # after logout, go to login page

# blog/views.py (add this function to the file where you keep other views)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
# ... your other imports and existing views ...

def subscription_page(request):
    """
    Renders the subscription plans page.
    (Static page — later you can add payment flows.)
    """
    return render(request, 'blog/subscription.html')


def basic_payment_page(request):
    """
    Shows payment page with 'Pay $99' and creates a Razorpay order in TEST mode.
    """
    amount_dollars = 99
    amount_paise = amount_dollars * 100  # Razorpay uses paise (INR smallest unit)

    # Create Razorpay client in TEST mode
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    # Create order dict
    order_data = {
        "amount": amount_paise,
        "currency": "INR",
        "payment_capture": 1,   # auto capture
    }

    order = client.order.create(order_data)  # returns dict with 'id'

    context = {
        "amount_display": amount_dollars,
        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
        "razorpay_order_id": order["id"],
        "amount_paise": amount_paise,
        "currency": "INR",
    }

    return render(request, "blog/payment_basic.html", context)


def basic_payment_page(request):
    # even a simple test version is fine for now
    return render(request, "blog/payment_basic.html", {
        "amount_display": 99,
        "razorpay_key_id": "test",
        "razorpay_order_id": "test",
        "amount_paise": 9900,
        "currency": "INR",
    })

from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect

def send_subscription_mail(request):
    # send email
    send_mail(
        subject="Subscription Activated!",
        message="Thank you for subscribing to the BASIC plan. Your payment was successful.",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[request.user.email],   # sends to logged-in user
        fail_silently=False,
    )

    return render(request, "blog/mail_success.html")

from django.core.mail import send_mail
from django.conf import settings

def mail_success(request):
    user_email = request.user.email if request.user.is_authenticated else "test@example.com"

    # ✅ Send Email
    send_mail(
        subject="Subscription Successful",
        message="Your subscription payment was successful!",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user_email],
        fail_silently=False,
    )

    return render(request, 'blog/mail_success.html')
