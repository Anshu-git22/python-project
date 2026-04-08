from django.db import models

class Contact(models.Model):
    ename = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    remarks = models.TextField()

    def __str__(self):
        return self.ename

class Employee(models.Model):
    fname = models.CharField(max_length=50)
    ename = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=15)
    department = models.CharField(max_length=100)
    password = models.CharField(max_length=50)
    profile_picture = models.ImageField(upload_to="profile_picture/")

    def __str__(self):
        return self.fname + " " + self.ename
