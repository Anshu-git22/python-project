from django.shortcuts import render
from .models import Contact
from .models import User
from django.http import HttpResponse
from django.core.mail import send_mail
from django.conf import settings
import random
# Create your views here.
def index(request):
    return render(request,'index.html')

def contact(request):
    if request.method=="POST":
        Contact.objects.create(
            name=request.POST['name'],
            email=request.POST['email'],
            mobile=request.POST['mobile'],
            remarks=request.POST['remarks']
        )
        msg="Contact Saved Successfully"
        contacts=Contact.objects.all().order_by("-id")[:3]
        return render(request,'contact.html',{'msg':msg,'contacts':contacts})
    else:
        contacts=Contact.objects.all().order_by("-id")[:3]
        return render(request,'contact.html',{'contacts':contacts})

def signup(request):
    if request.method=="POST":
        try:
            User.objects.get(email=request.POST['email'])
            msg="Email Already registered..."
            return render(request,'signup.html',{"msg":msg})
        except:
            if request.POST['password']==request.POST['cpassword']:
                User.objects.create(
                fname=request.POST['fname'],
                lname=request.POST['lname'],
                email=request.POST['email'],
                mobile=request.POST['mobile'],
                password=request.POST['password'],
                address=request.POST['address'],
                profile_picture=request.FILES['profile_picture']  
                )
                msg="User Signup Successfully"
                return render(request,'signup.html',{"msg":msg})
            else:
                msg="Password Does not match"
                return render(request,'signup.html',{"msg":msg})
    else:
        return render(request,'signup.html')

def login(request):
    if request.method=="POST":
        try:
            user=User.objects.get(email=request.POST['email'])
            if user.password==request.POST['password']:
                request.session['email']=user.email
                request.session['fname']=user.fname
                request.session['profile_picture']=user.profile_picture.url
                return render(request,'login.html')
            else:
                msg="Incorrect Password"
                return render(request,'login.html',{'msg':msg})
        except:
            msg="Email not Registered..."
            return render(request,'login.html',{'msg':msg})
    else:
        return render(request,'login.html')

def logout(request):
    try:
        del request.session['email']
        del request.session['fname']
        msg="Logout Successfully"
        return render(request, 'login.html', {'msg':msg})
    except:
        msg="Logout Successfully"
        return render(request, 'login.html', {'msg':msg})
    
def profile(request):
    user=User.objects.get(email=request.session['email'])
    if request.method=="POST":
        user.fname=request.POST['fname']
        user.lname=request.POST['lname']
        user.mobile=request.POST['mobile']
        user.address=request.POST['address']
        try:
            user.profile_picture=request.FILES['profile_picture']
        except:
            pass
        user.save()
        request.session['profile_picture']=user.profile_picture.url
        request.session['fname']=user.fname
        msg="Profile Updated Successfully..."
        return render(request, 'profile.html',{'user':user,'msg':msg})
    else:
        return render(request, 'profile.html',{'user':user})
    
def change_password(request):
    user=User.objects.get(email=request.session['email'])
    if request.method=='POST':
        if user.password==request.POST['old_password']:
            if request.POST['new_password']==request.POST['cnew_password']:
                if user.password!=request.POST['new_password']:
                    user.password=request.POST['new_password']
                    user.save() 
                    del request.session['email']
                    del request.session['fname']
                    msg="Logout Successfully"
                    return render(request, 'login.html', {'msg':msg})
                else:
                    msg="your new password can not be from your old password"
                    return render(request, 'change-password.html', {'msg':msg})
            else:
                msg="your new password confirm new password does not match"
                return render(request, 'change-password.html', {'msg':msg})
        else:
            msg="old password does not matched"
            return render(request, 'change-password.html', {'msg':msg})
    else:
        return render(request, 'change-password.html')

def forgot_password(request):
    if request.method=="POST":
        try:
            user=User.objects.get(email=request.POST['email'])
            otp=random.randint(1000,9999)
            message="Your OTP for forget Password is"+str(otp)
            subject="OTP For Forget Password"
            address=request.POST['email']
            send_mail(subject,message,settings.EMAIL_HOST_USER,[address,])
            request.session['email_to']=user.email
            request.session['otp']=otp
            return render(request, 'otp.html')
        except:
            msg="Email Not Registered"
            return render(request,'forgot-password.html',{'msg':msg}) 
    else:
        return render(request,'forgot-password.html')

def verify_otp(request):
    if int(request.POST['otp'])==int(request.session['otp']):
        del request.session['otp']
        return render(request,'new-password.html')
    else:
        msg="Invalid otp"
        return render(request,'otp.html',{'msg':msg})

def new_password(request):
    if request.POST['new_password']==request.POST['cnew_password']:
        user=User.objects.get(email=request.session['email_to'])
        user.password=request.POST['new_password']
        del request.session['email_to']
        msg="Password Updated Successfully"
        return render(request, 'login.html')
    else:
        msg="New password and Confirm New password does not match"
        return render(request, 'new-password.html')