from django.shortcuts import render, redirect, get_object_or_404
from .forms import regi, login,adminforms
from .models import student, Course, Purchase
import random
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import re
from django.contrib.auth.hashers import make_password
from django.urls import reverse
from .midlware import redirect_if_logged_in,block_check
from django.contrib.auth.hashers import check_password







@redirect_if_logged_in
def registration(request):
    if request.method == "POST":
        form = regi(request.POST)
        if form.is_valid():
            password = form.cleaned_data["Password"]
            confirm = form.cleaned_data["conps"]
            if password != confirm:
                form.add_error("conps", "Password not match")
            elif (
                len(password) < 8 or
                not re.search(r"[A-Z]", password) or
                not re.search(r"[a-z]", password) or
                not re.search(r"\d", password) or
                not re.search(r"[!@#$%^&*()_+=\-{}[\]:;\"'<>,.?/]", password)
            ):
                form.add_error(
                    "Password",
                    "Password must be 8+ characters and include uppercase, lowercase, number & special character"
                )
            else:
                user = form.save(commit=False)
                user.Password = make_password(password)
                user.save()
                send_mail(
                    subject="Registration Successful",
                    message=(
                        f"Hi {user.Username},\n\n"
                        "Your registration was successful.\n"
                        "You can now login using your email.\n\n"
                        "Thank you!"
                    ),
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[user.Email],
                    fail_silently=False,
                )
                messages.success(
                    request,
                    "Registration successful. Please check your email."
                )
                return redirect('Login')
    else:
        form = regi()
    return render(request, 'Registration.html', {"form": form})






@redirect_if_logged_in
def Login(request):
    form = login(request.POST or None)

    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]

        try:
            user = student.objects.get(Username=username)

          
            if check_password(password, user.Password):

                if user.status != "active":
                    messages.error(request, "Account is inactive")
                    return render(request, "login.html", {"form": form})

        
                request.session["user_id"] = user.id
                request.session["user_role"] = user.Roll
                request.session["profile_image"] = user.image.url if user.image else None

                if user.Roll == "admin":
                    redirect_url = reverse("new_admin")
                else:
                    redirect_url = reverse("home")

                messages.success(request, "Login successful")

                return render(request,"login.html",{"form": form,"redirect_url": redirect_url})

            else:
                messages.error(request, "Username or password is wrong")

        except student.DoesNotExist:
            messages.error(request, "User does not exist")

    return render(request, "login.html", {"form": form})



@block_check
def home(request):
    return render(request, "home.html")


@block_check
def course_view(request):
    courses = Course.objects.all()
    return render(request, "course.html", {"cou": courses})



@block_check
def purchase_course(request, course_id):
    if not request.session.get("user_id"):
        messages.error(request, "Please login to purchase courses")
        return redirect("Login")

    std = student.objects.get(id=request.session["user_id"])
    cou = Course.objects.get(id=course_id)

    if request.method == "POST":
        if Purchase.objects.filter(std=std, cou=cou).exists():
            messages.warning(request, "You already purchased this course")
        else:
            Purchase.objects.create(
                std=std,
                cou=cou,
                registar_no=f"AN{random.randint(1000, 9999)}"
            )
            messages.success(request, "Course purchased successfully")

        return redirect("course")

    return redirect("course")





@block_check
def contacts(request):
    return render(request, "contacts.html")


@block_check
def profile(request):
    if not request.session.get("user_id"):
        return redirect('Login')

    st = student.objects.get(id=request.session["user_id"])
    pr = Purchase.objects.filter(std=st)

    return render(request, "profile.html", {"st": st, "pr": pr})


@block_check
def edit_profile(request):
    if not request.session.get("user_id"):
        return redirect('Login')

    st = student.objects.get(id=request.session["user_id"])

    if request.method == "POST":
        st.Username = request.POST.get("username")
        st.Email = request.POST.get("email")

        if request.FILES.get("image"):
            st.image = request.FILES.get("image")
            request.session["profile_image"] = st.image.url

        st.save()
        return redirect('profile')

    return render(request, "edit.html", {"st": st})


def logout(request):
    request.session.flush()
    return redirect('home')

@block_check
def deletes(request, id):
    if not request.session.get("user_id"):
        messages.error(request, "Please login first")
        return redirect('Login')

    std = student.objects.get(id=request.session["user_id"])
    purchase = get_object_or_404(Purchase, id=id, std=std)

    purchase.delete()

 
    messages.success(request, "Course deleted")

    return redirect('profile')



def admin_page(request):

    if request.session.get("user_role") != "admin":
        return redirect('Login')

    students = student.objects.all()
    courses = Course.objects.all()
    purchases = Purchase.objects.select_related('std','cou')

    return render(request, "admin.html", {"students": students,"courses": courses,"purchases":purchases})


def admin_course_page(request):
  
    if request.session.get("user_role") != "admin":
        return redirect('Login')

    courses = Course.objects.all()


    if request.method == "POST":
        Course.objects.create(
            course_name=request.POST.get("course_name"),
            description=request.POST.get("description"),
            course_duration=request.POST.get("course_duration"),
            fees=request.POST.get("fees"),
        )
        return redirect('admin_course_page')

    return render(request, "admincourse.html", {
        "courses": courses
    })


def admin_delete_course(request, id):
    Course.objects.get(id=id).delete()
    return redirect('admin_course_page')


def status(request, id):
    if request.session.get("user_role") != "admin":
        return redirect("Login")

    user = get_object_or_404(student, id=id)

    if user.status == "active":
        user.status = "blocked"
        messages.success(request, f"{user.Username} has been blocked")
    else:
        user.status = "active"
        messages.success(request, f"{user.Username} has been unblocked")

    user.save()
    return redirect("new_admin")


def admin_delete_user(request,id):
    student.objects.get(id=id).delete()
    return redirect('new_admin')


def admin_add_admin(request):
    if request.method == "POST":
        form = adminforms(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.Password = make_password(form.cleaned_data["Password"])
            user.Roll = "admin"
            user.status = "active"
            user.save()

            return redirect('new_admin')
    else:
        form = adminforms()

    return render(request, "addadmin.html", {"form": form})




