from django import forms
from .models import Account, UserProfile
from django.core.exceptions import ValidationError
import re


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Enter Password"})
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm Password"})
    )

    class Meta:
        model = Account
        fields = ["first_name", "last_name", "phone", "email", "password"]

    def __init__(self, *args, **kwargs):
        super(RegistrationForm, self).__init__(*args, **kwargs)
        # Sabai fields ma placeholder set gardai
        self.fields["first_name"].widget.attrs["placeholder"] = "Enter First Name"
        self.fields["last_name"].widget.attrs["placeholder"] = "Enter Last Name"
        self.fields["phone"].widget.attrs["placeholder"] = "Enter Phone Number"
        self.fields["email"].widget.attrs["placeholder"] = "Enter Email Address"

        # confirm_password samet sabai field ma Bootstrap class halne
        for field in self.fields:
            self.fields[field].widget.attrs["class"] = "form-control"

    # Validation ka niyam haru
    def clean_first_name(self):
        name = self.cleaned_data.get("first_name")
        if not name.isalpha():
            raise ValidationError("First name should contain only letters.")
        return name

    def clean_last_name(self):
        name = self.cleaned_data.get("last_name")
        if not name.isalpha():
            raise ValidationError("Last name should contain only letters.")
        return name

    # Yo clean_email method RegistrationForm vitra ho
    def clean_email(self):
        email = self.cleaned_data.get(
            "email"
        ).lower()  # Convert to lowercase to be safe
        if Account.objects.filter(email=email).exists():
            raise ValidationError(
                "A user with this email address already exists in GymHub."
            )
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        if not phone.isdigit() or len(phone) != 10:
            raise ValidationError("Phone number must be exactly 10 digits.")

        # Phone pahilai register cha ki chaina check
        if Account.objects.filter(phone=phone).exists():
            raise ValidationError(
                "This phone number is already linked to another GymHub account."
            )
        return phone

    # ... (aru clean methods pahilai jastai chan)

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 digits.")

        # Password ma kamti ma 3 kisim character hunuparcha
        count = 0
        if re.search(r"[A-Z]", password):
            count += 1
        if re.search(r"[a-z]", password):
            count += 1
        if re.search(r"[0-9]", password):
            count += 1
        if re.search(r"[@#$%^&+=!]", password):
            count += 1

        if count < 3:
            raise ValidationError(
                "Password needs at least 3 types (Upper, Lower, Number, or Special)."
            )
        return password

    def clean(self):
        cleaned_data = super(RegistrationForm, self).clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # Duitai password ayeko bela matra match check garne
        if password and confirm_password:
            if password != confirm_password:
                # Password valid tara farak huda matra yo error dekhaune
                raise ValidationError("Passwords do not match.")


class UserForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ("first_name", "last_name", "phone")

    def __init__(self, *args, **kwargs):
        super(UserForm, self).__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs["class"] = "form-control"


class UserProfileForm(forms.ModelForm):
    profile_picture = forms.ImageField(
        required=False,
        error_messages={"invalid": ("Image files only")},
        widget=forms.FileInput,
    )

    class Meta:
        model = UserProfile
        fields = (
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "country",
            "profile_picture",
        )

    def __init__(self, *args, **kwargs):
        super(UserProfileForm, self).__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs["class"] = "form-control"
