from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Order,Profile,MyUserProfile

from django.contrib.auth.forms import UserCreationForm,AuthenticationForm,UsernameField,PasswordChangeForm,PasswordResetForm,SetPasswordForm
from django.utils.translation import gettext,gettext_lazy as _
from django.contrib.auth.models import User
from django.contrib.auth import password_validation




class CustomerRegistrationForm(UserCreationForm):
    password1 = forms.CharField(label='password',widget=forms.PasswordInput(attrs={'class':'form-control'}))
    password2 = forms.CharField(label='Confirm Password (again)',widget=forms.PasswordInput(attrs={'class':'form-control'}))
    email = forms.CharField(required=True, widget=forms.EmailInput(attrs={'class':'form-control'}))
    first_name = forms.CharField(required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={'class':'form-control'}))


    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2','first_name','last_name']
        labels = {'email' : 'Email'}
        widgets = {'username': forms.TextInput(attrs={'class': 'form-control'})}



class LoginForm(AuthenticationForm):
    username = UsernameField(widget=forms.TextInput(attrs={'autofocus':True,'class':'form-control'}))
    password = forms.CharField(label=_("Password"),strip=False,widget=forms.PasswordInput(attrs={'autocomplete':'current-password','class' : 'form-control'}))

class MyPasswordChangeForm(PasswordChangeForm):
 old_password = forms.CharField(label=_("Old Password"), strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'current-password', 'autofocus':True,  'class':'form-control'}))
 new_password1 = forms.CharField(label=_("New Password"), strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'class':'form-control'}), help_text=password_validation.password_validators_help_text_html())
 new_password2 = forms.CharField(label=_("Confirm New Password"), strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password','class':'form-control'}))

class MyPasswordResetForm(PasswordResetForm):
 email = forms.EmailField(label=_("Email"), max_length=254, widget=forms.EmailInput(attrs={'autocomplete': 'email', 'class':'form-control'}))

class MySetPasswordForm(SetPasswordForm):
 new_password1 = forms.CharField(label=_("New Password"), strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'class':'form-control'}), help_text=password_validation.password_validators_help_text_html())
 new_password2 = forms.CharField(label=_("Confirm New Password"), strip=False, widget=forms.PasswordInput(attrs={'autocomplete': 'new-password','class':'form-control'}))





CLIENT_CHOICES = [
    ('Client', 'Client'),
    # Add more if needed, e.g. ('ClientA', 'Client A'), etc.
]

DOWNLOAD_TO = [
    ('pdf', 'PDF'),
    ('xlsx', 'XLSX'),
    # Add more if needed, e.g. ('ClientA', 'Client A'), etc.
]

PRODUCT_CHOICES = [
    ('---Select---', '---Select---'),
    ('T365', 'T365'),
    ('Mr. Cooper', 'Mr. Cooper'),
    ('HELOC', 'HELOC'),
    ('SpringEQ', 'SpringEQ'),
    ('Originations', 'Originations'),
    ('Mortgage connect', 'Mortgage connect'),
    ('Freedom Pipeline', 'Freedom Pipeline'),
    ('Freedom CVT', 'Freedom CVT'),
    ('Empower', 'Empower'),
    ('OCLS', 'OCLS'),
    # Add or remove to match your data
]

STATUS_CHOICES = [
    ('CTC', 'CTC'),
    ('Completed by Client', 'Completed by Client'),
    ('Cancelled', 'Cancelled'),
    ('Pending', 'Pending'),
    ('Hold', 'Hold'),
    ('Others', 'Others'),
]


class InvoiceForm(forms.Form):
    client = forms.ChoiceField(
        choices=CLIENT_CHOICES,
        label="Invoice To",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    download_to = forms.ChoiceField(
        choices=DOWNLOAD_TO,
        label="Download To",
        widget=forms.Select(attrs={'class': 'form-select'})
    )    
    product = forms.ChoiceField(
        choices=PRODUCT_CHOICES,
        label="Product",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        label="Status",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    from_date = forms.DateField(
        label="From Date",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    to_date = forms.DateField(
        label="To Date",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    def clean(self):
        cleaned = super().clean()
        from_date = cleaned.get('from_date')
        to_date = cleaned.get('to_date')
        # if from_date and to_date:
        if from_date and to_date and to_date < from_date:
            raise forms.ValidationError(_("“To Date” must be on or after “From Date”."))
        # You could add further cross-field checks here.
        return cleaned
    

# class MyOrderForm(forms.ModelForm):
#     class Meta:
#         model = Order
#         # Exclude fields you don’t want edited; here we allow Order_Number but check properly:
#         # exclude = ['Assign_To', 'Amount', 'Additional_Amount']
#         fields = ['Order_Number', 'Received_Date','Lender_Name','Escrow_Name','Processor_Name','State','Completed_Date','Status','File_Worked_Date','Comment']

#     def clean_Order_Number(self):
#         val = self.cleaned_data.get('Order_Number', '').strip()
#         # Build queryset of orders with this number (case-insensitive if desired)
#         qs = Order.objects.filter(Order_Number__iexact=val)
#         # If this is an update (instance has a PK), exclude itself
#         if self.instance and self.instance.pk:
#             qs = qs.exclude(pk=self.instance.pk)
#         if qs.exists():
#             raise forms.ValidationError("An order with this number already exists. Please review your entry.")
#         return val 

class MyOrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'Order_Number', 'Received_Date', 'Lender_Name', 'Escrow_Name',
            'Processor_Name', 'State', 'Completed_Date', 'Status',
            'File_Worked_Date', 'Comment'
        ]

    def clean(self):
        cleaned = super().clean()
        num = cleaned.get('Order_Number', '').strip()
        if num:
            qs = Order.objects.filter(Order_Number__iexact=num)
            if getattr(self.instance, 'pk', None):
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('Order_Number',
                    "An order with this number already exists.")
        return cleaned


    
class UploadDataForm(forms.Form):
    file = forms.FileField(label="Select Excel file (.xlsx)")


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'phone', 'alternate_phone', 'employee_number', 'designation',
            'alternate_email', 'city', 'county', 'state', 'zipcode', 'image'
        ]
        widgets = {
            'phone':            forms.TextInput(attrs={'class': 'form-control'}),
            'alternate_phone':  forms.TextInput(attrs={'class': 'form-control'}),
            'employee_number':  forms.TextInput(attrs={'class': 'form-control'}),
            'designation':      forms.TextInput(attrs={'class': 'form-control'}),
            'alternate_email':  forms.EmailInput(attrs={'class': 'form-control'}),
            'city':             forms.TextInput(attrs={'class': 'form-control'}),
            'county':           forms.TextInput(attrs={'class': 'form-control'}),
            'state':            forms.TextInput(attrs={'class': 'form-control'}),
            'zipcode':          forms.TextInput(attrs={'class': 'form-control'}),
            'image':            forms.ClearableFileInput(attrs={'class': 'form-control'})
        }

class MyUserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False)
    last_name  = forms.CharField(max_length=30, required=False)
    email      = forms.EmailField(required=True)

    class Meta:
        model = MyUserProfile
        fields = [
            'first_name', 'last_name', 'email',
            'phone', 'empid', 'address', 'state', 'avatar'
        ]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['first_name'].initial = user.first_name
        self.fields['last_name'].initial  = user.last_name
        self.fields['email'].initial      = user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        user.email      = self.cleaned_data['email']
        if commit:
            user.save()
            profile.save()
        return profile
      

