from django import forms
from .models import student
class regi(forms.ModelForm):

    conps=forms.CharField(widget=forms.PasswordInput)


    class Meta:
        model=student
        fields =['Username', 'Email', 'Password' ]

class login(forms.Form):
    username=forms.CharField(max_length=100)
    password=forms.CharField(widget=forms.PasswordInput)

class adminforms(forms.ModelForm):

    class Meta:
        model=student
        fields =['Username', 'Email', 'Password' ] 