from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, MaintenanceLog

class CustomCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')

class MaintenanceLogForm(forms.ModelForm):
    class Meta:
        model = MaintenanceLog
        fields = ['service_date', 'description', 'cost']
        widgets = {
            # 'type': 'date' ensures the browser shows a calendar picker
            'service_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What was repaired?'}),
            'cost': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00'}),
        }