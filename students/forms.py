from django import forms
from .models import Student, Group, Club


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name', 'last_name', 'age', 'group', 'photo', 'clubs']


class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ['name', 'curator']