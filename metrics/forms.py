from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['profile_picture']

        widgets = {
            'profile_picture': forms.FileInput(
                attrs={
                    'class': 'profile-file-input',
                    'accept': 'image/*'
                }
            )
        }