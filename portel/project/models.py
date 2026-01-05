from django.db import models

class student(models.Model):
    Username = models.CharField(max_length=100)
    Email = models.EmailField(unique=True)
    Password = models.CharField(max_length=128)
    Roll = models.CharField(max_length=100, default='student')
    image = models.ImageField( upload_to="student_image/", blank=True,null=True,default="student_image/default.png")
    status = models.CharField(default="active")


class Course(models.Model):
    course_name = models.CharField(max_length=100)
    description = models.TextField()
    course_duration = models.CharField(max_length=100)
    fees = models.BigIntegerField()

    


class Purchase(models.Model):
    std = models.ForeignKey(student, on_delete=models.CASCADE)
    cou = models.ForeignKey(Course, on_delete=models.CASCADE)
    registar_no = models.CharField(max_length=100)
    date = models.DateField(auto_now_add=True)

    






