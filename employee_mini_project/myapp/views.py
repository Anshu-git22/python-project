from django.shortcuts import render, redirect
from .models import Contact, Employee
from django.core.mail import send_mail
from django.conf import settings
import random

def index(request):
    return render(request,'index.html')

def contact(request):
    if request.method=="POST":
        Contact.objects.create(
            ename=request.POST['ename'],
            email=request.POST['email'],
            mobile=request.POST['mobile'],
            remarks=request.POST['remarks']
        )
        msg="Employee contact saved successfully"
        contacts=Contact.objects.all().order_by('-id')[:3]
        return render(request,'contact.html',{'msg':msg,'contacts':contacts})
    contacts=Contact.objects.all().order_by('-id')[:3]
    return render(request,'contact.html',{'contacts':contacts})

def signup(request):
    if request.method=="POST":
        try:
            Employee.objects.get(email=request.POST['email'])
            msg="Email already registered"
            return render(request,'signup.html',{'msg':msg})
        except Employee.DoesNotExist:
            if request.POST['password']==request.POST['cpassword']:
                Employee.objects.create(
                    fname=request.POST['fname'],
                    ename=request.POST['ename'],
                    email=request.POST['email'],
                    mobile=request.POST['mobile'],
                    department=request.POST['department'],
                    password=request.POST['password'],
                    profile_picture=request.FILES['profile_picture']
                )
                msg="Employee signup successfully"
                return render(request,'signup.html',{'msg':msg})
            msg="Password does not match"
            return render(request,'signup.html',{'msg':msg})
    return render(request,'signup.html')

def login(request):
    if request.method=="POST":
        try:
            user=Employee.objects.get(email=request.POST['email'])
            if user.password==request.POST['password']:
                request.session['email']=user.email
                request.session['fname']=user.fname
                request.session['ename']=user.ename
                request.session['profile_picture']=user.profile_picture.url
                return redirect('profile')
            msg="Incorrect password"
            return render(request,'login.html',{'msg':msg})
        except Employee.DoesNotExist:
            msg="Email not registered"
            return render(request,'login.html',{'msg':msg})
    return render(request,'login.html')

def logout(request):
    request.session.flush()
    msg="Logout successfully"
    return render(request,'login.html',{'msg':msg})

def profile(request):
    if 'email' not in request.session:
        return redirect('login')
    user=Employee.objects.get(email=request.session['email'])
    if request.method=="POST":
        user.fname=request.POST['fname']
        user.ename=request.POST['ename']
        user.mobile=request.POST['mobile']
        user.department=request.POST['department']
        if 'profile_picture' in request.FILES:
            user.profile_picture=request.FILES['profile_picture']
        user.save()
        request.session['profile_picture']=user.profile_picture.url
        request.session['fname']=user.fname
        request.session['ename']=user.ename
        msg="Profile updated successfully"
        return render(request,'profile.html',{'user':user,'msg':msg})
    return render(request,'profile.html',{'user':user})

def change_password(request):
    if 'email' not in request.session:
        return redirect('login')
    user=Employee.objects.get(email=request.session['email'])
    if request.method=='POST':
        if user.password==request.POST['old_password']:
            if request.POST['new_password']==request.POST['cnew_password']:
                if user.password!=request.POST['new_password']:
                    user.password=request.POST['new_password']
                    user.save()
                    request.session.flush()
                    msg="Password changed successfully, please login again"
                    return render(request,'login.html',{'msg':msg})
                msg="New password can not be same as old password"
                return render(request,'change-password.html',{'msg':msg})
            msg="New password and confirm password do not match"
            return render(request,'change-password.html',{'msg':msg})
        msg="Old password does not match"
        return render(request,'change-password.html',{'msg':msg})
    return render(request,'change-password.html')

def forgot_password(request):
    if request.method=="POST":
        try:
            user=Employee.objects.get(email=request.POST['email'])
            otp=random.randint(1000,9999)
            message="Your OTP for forgot password is " + str(otp)
            subject="OTP For Forgot Password"
            address=request.POST['email']
            send_mail(subject, message, settings.EMAIL_HOST_USER, [address])
            request.session['email_to']=user.email
            request.session['otp']=otp
            msg="OTP sent successfully"
            return render(request,'otp.html',{'msg':msg})
        except Employee.DoesNotExist:
            msg="Email not registered"
            return render(request,'forgot-password.html',{'msg':msg})
    return render(request,'forgot-password.html')

def verify_otp(request):
    if int(request.POST['otp'])==int(request.session['otp']):
        del request.session['otp']
        return render(request,'new-password.html')
    msg="Invalid otp"
    return render(request,'otp.html',{'msg':msg})

def new_password(request):
    if request.POST['new_password']==request.POST['cnew_password']:
        user=Employee.objects.get(email=request.session['email_to'])
        user.password=request.POST['new_password']
        user.save()
        del request.session['email_to']
        msg="Password updated successfully"
        return render(request,'login.html',{'msg':msg})
    msg="New password and confirm password do not match"
    return render(request,'new-password.html',{'msg':msg})
