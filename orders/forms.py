import re
from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    NAME_RE = re.compile(r"^[A-Za-z][A-Za-z\s'\-]{1,49}$")
    PLACE_RE = re.compile(r"^[A-Za-z][A-Za-z\s'\-]{1,49}$")
    ADDRESS_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\s,\.\-/#]{4,99}$")

    class Meta:
        model = Order
        fields = [
            "first_name",
            "last_name",
            "phone",
            "email",
            "address_line_1",
            "address_line_2",
            "country",
            "state",
            "city",
            "order_note",
        ]
        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "2",
                    "maxlength": "50",
                    "pattern": "[A-Za-z][A-Za-z\\s'\\-]{1,49}",
                    "title": "Enter at least 2 letters. Numbers are not allowed.",
                    "required": True,
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "2",
                    "maxlength": "50",
                    "pattern": "[A-Za-z][A-Za-z\\s'\\-]{1,49}",
                    "title": "Enter at least 2 letters. Numbers are not allowed.",
                    "required": True,
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "maxlength": "50",
                    "required": True,
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "maxlength": "10",
                    "minlength": "10",
                    "pattern": "\\d{10}",
                    "inputmode": "numeric",
                    "title": "Enter a valid 10-digit phone number.",
                    "required": True,
                }
            ),
            "address_line_1": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "5",
                    "maxlength": "50",
                    "required": True,
                }
            ),
            "address_line_2": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "maxlength": "50",
                }
            ),
            "city": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "2",
                    "maxlength": "50",
                    "pattern": "[A-Za-z][A-Za-z\\s'\\-]{1,49}",
                    "title": "City should contain letters only.",
                    "required": True,
                }
            ),
            "state": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "2",
                    "maxlength": "50",
                    "pattern": "[A-Za-z][A-Za-z\\s'\\-]{1,49}",
                    "title": "State should contain letters only.",
                    "required": True,
                }
            ),
            "country": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "minlength": "2",
                    "maxlength": "50",
                    "pattern": "[A-Za-z][A-Za-z\\s'\\-]{1,49}",
                    "title": "Country should contain letters only.",
                    "required": True,
                }
            ),
            "order_note": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "maxlength": "100",
                }
            ),
        }

    def clean_first_name(self):
        first_name = self.cleaned_data.get("first_name", "").strip()
        if not self.NAME_RE.fullmatch(first_name):
            raise forms.ValidationError(
                "First name must contain at least 2 letters and no numbers."
            )
        return first_name.title()

    def clean_last_name(self):
        last_name = self.cleaned_data.get("last_name", "").strip()
        if not self.NAME_RE.fullmatch(last_name):
            raise forms.ValidationError(
                "Last name must contain at least 2 letters and no numbers."
            )
        return last_name.title()

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "")
        digits_only = "".join(ch for ch in phone if ch.isdigit())
        if len(digits_only) != 10 or not digits_only.isdigit():
            raise forms.ValidationError("Phone number must be exactly 10 digits.")
        return digits_only

    def clean_address_line_1(self):
        address_line_1 = self.cleaned_data.get("address_line_1", "").strip()
        if not self.ADDRESS_RE.fullmatch(address_line_1):
            raise forms.ValidationError(
                "Address line 1 must be at least 5 characters and valid text."
            )
        return address_line_1

    def clean_address_line_2(self):
        address_line_2 = self.cleaned_data.get("address_line_2", "").strip()
        if address_line_2 and not re.fullmatch(
            r"^[A-Za-z0-9][A-Za-z0-9\s,\.\-/#]{2,49}$", address_line_2
        ):
            raise forms.ValidationError("Please enter a valid address line 2.")
        return address_line_2

    def clean_city(self):
        city = self.cleaned_data.get("city", "").strip()
        if not self.PLACE_RE.fullmatch(city):
            raise forms.ValidationError(
                "City must contain at least 2 letters and no numbers."
            )
        return city.title()

    def clean_state(self):
        state = self.cleaned_data.get("state", "").strip()
        if not self.PLACE_RE.fullmatch(state):
            raise forms.ValidationError(
                "State must contain at least 2 letters and no numbers."
            )
        return state.title()

    def clean_country(self):
        country = self.cleaned_data.get("country", "").strip()
        if not self.PLACE_RE.fullmatch(country):
            raise forms.ValidationError(
                "Country must contain at least 2 letters and no numbers."
            )
        return country.title()
