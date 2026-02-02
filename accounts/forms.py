from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile


class UserForm(UserCreationForm):
    """Form for creating new users"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    role = forms.ChoiceField(choices=UserProfile.ROLE_CHOICES, required=True)
    phone = forms.CharField(max_length=15, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2', 'role', 'phone')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Completely remove password validators
        self.fields['password1'].validators = []
        self.fields['password2'].validators = []
        # Remove help text
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None
        # Make username less restrictive (remove help text)
        self.fields['username'].help_text = None
    
    def _post_clean(self):
        """Override to skip Django's password validation"""
        # Call ModelForm's _post_clean but skip UserCreationForm's password validation
        super(forms.ModelForm, self)._post_clean()
        # Only check if passwords match, no other validation
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error('password2', forms.ValidationError("The two password fields didn't match."))
    
    def clean_password1(self):
        """Override to skip all password validators"""
        password1 = self.cleaned_data.get("password1")
        # No validation - accept any password
        return password1
    
    def clean_password2(self):
        """Override to only check password match"""
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("The two password fields didn't match.")
        return password2
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Get or create profile (signal may have already created it)
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': self.cleaned_data['role'],
                    'phone': self.cleaned_data.get('phone', '')
                }
            )
            # Update profile if it already existed
            if not created:
                profile.role = self.cleaned_data['role']
                profile.phone = self.cleaned_data.get('phone', '')
                profile.save()
        return user


class UserEditForm(forms.ModelForm):
    """Form for editing existing users (without password)"""
    role = forms.ChoiceField(choices=UserProfile.ROLE_CHOICES, required=True)
    phone = forms.CharField(max_length=15, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_active')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            try:
                profile = self.instance.profile
                self.fields['role'].initial = profile.role
                self.fields['phone'].initial = profile.phone
            except UserProfile.DoesNotExist:
                pass
    
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            # Update profile
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': self.cleaned_data['role'],
                    'phone': self.cleaned_data.get('phone', '')
                }
            )
            if not created:
                profile.role = self.cleaned_data['role']
                profile.phone = self.cleaned_data.get('phone', '')
                profile.save()
        return user
