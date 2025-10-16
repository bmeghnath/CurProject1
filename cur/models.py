from django.db import models
from djmoney.models.fields import MoneyField
from decimal import Decimal
from django.utils.timezone import localtime
from django.utils import timezone
from datetime import timedelta

# User Profile
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver



class Order(models.Model):
  CLIENT_CHOICES = [
        ('Client', 'Client'),
    ]

  DOWNLOAD_CHOICES = [
        ('.PDF', '.PDF'),
        ('.XLSX', '.XLSX'),
    ]

  STATUS_CHOICES = [
        ('CTC', 'CTC'),
        ('Completed by Client', 'Completed by Client'),
        ('Cancelled', 'Cancelled'),
        ('Pending', 'Pending'),
        ('Hold', 'Hold'),
        ('To Be Assigned', 'To Be Assigned'),
        ('Others', 'Others'),
    ]
      
  LENDER_CHOICES = [
        ('Mr. Cooper', 'Mr. Cooper'),
        ('HELOC', 'HELOC'),
        ('SpringEQ', 'SpringEQ'),
        ('Originations', 'Originations'),
        ('Empower', 'Empower'),
        ('OCLS', 'OCLS'),
        ('Better CVT', 'Better CVT'),
        ('Better Pipeline', 'Better Pipeline'),
        ('Chase CVT', 'Chase CVT'),
        ('Chase CPipelineVT', 'Chase Pipeline'),
        ('Freedom CVT', 'Freedom CVT'),
        ('Freedom Pipeline', 'Freedom Pipeline'),
        ('Lakeview CVT', 'Lakeview CVT'),
        ('Lakeview Pipeline', 'Lakeview Pipeline'),
        ('Newrez CVT', 'Newrez CVT'),
        ('Newrez Pipeline', 'Newrez Pipeline'),
        ('SpringEQ CVT', 'SpringEQ CVT'),
        ('SpringEQ Pipeline', 'SpringEQ Pipeline'),
        
    ]
    
  AssignTo_CHOICES = [
        ('lakshmir@gmail.com', 'Lakshmi R'),
        ('sanjaym@gmail.com', 'Sanjay M'),
        ('varunbhatp@gmail.com', 'Varun Bhat P'),
        ('vijayakumarb@gmail.com', 'Vijayakumar B'),
        ('deepak@gmail.com', 'Deepak Raju'),
        ('meghnath@gmail.com', 'Meghnath'),
        ('diya@gmail.com', 'Diya'),
        ('Jivan@gmail.com', 'Jivan'),
        ('dipa@gmail.com', 'Dipa'),
    ]
  

        
  Order_Number = models.CharField(max_length=50,unique=True)
  Received_Date = models.DateField(null=True, blank=True)
  Lender_Name = models.CharField(max_length=50, choices=LENDER_CHOICES)
  Escrow_Name = models.CharField(max_length=50)
  Processor_Name = models.CharField(max_length=50,blank=True)
  State = models.CharField(max_length=2)
  Completed_Date = models.DateField(null=True, blank=True)
  Status = models.CharField(max_length=50, choices=STATUS_CHOICES)
  File_Worked_Date = models.DateField(null=True, blank=True)
  Comment = models.TextField(blank=True, max_length=200)
  Assign_To = models.EmailField(max_length=250,blank=True,null=True,choices=AssignTo_CHOICES)
  Amount = MoneyField(max_digits=10, decimal_places=2, default_currency='USD', null=True, blank=True)
  Additional_Amount = MoneyField(max_digits=10, decimal_places=2, default_currency='USD', null=True, blank=True)
  Client = models.CharField(max_length=50, choices=CLIENT_CHOICES, null=True, blank=True)
  Download_To = models.CharField(max_length=50, choices=DOWNLOAD_CHOICES,null=True, blank=True)
  created_at = models.DateTimeField(auto_now_add=True)
  update_at = models.DateTimeField(auto_now=True)
  next_followup_date   = models.DateTimeField(null=True, blank=True)
  followup_delta = models.DurationField(
    null=True, blank=True,
    help_text="Difference between now and update_at"
)        


def save(self, *args, **kwargs):
    # Mapping for lender+status → amount when Status == "CTC"
    # Note: ensure the strings exactly match the <option value="..."> used in your form.
    mapping = {
        ("Mr. Cooper",          "CTC"): Decimal('12.00'),
        ("HELOC",               "CTC"): Decimal('6.00'),
        ("SpringEQ",            "CTC"): Decimal('5.00'),
        ("Originations",        "CTC"): Decimal('11.00'),
        ("Freedom Mortgage",    "CTC"): Decimal('7.00'),
        ("Empower",             "CTC"): Decimal('18.00'),
        ("OCLS",                "CTC"): Decimal('16.00'),
        ("Freedom Pipeline",    "CTC"): Decimal('7'),
        ("Freedom CVT",         "CTC"): Decimal('18'),
    }
    # Look up the amount for the current combination
    amt = mapping.get((self.Lender_Name, self.Status))
    if amt is not None:
        self.Amount = amt
    # Otherwise leave Amount unchanged (or blank if creating new and no default)
    super().save(*args, **kwargs)



def __str__(self):
        return self.Order_Number
  

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone             = models.CharField(max_length=15, blank=True, null=True)
    alternate_phone   = models.CharField(max_length=15, blank=True, null=True)
    employee_number   = models.CharField(max_length=20, blank=True, null=True)
    designation       = models.CharField(max_length=100, blank=True, null=True)
    alternate_email   = models.EmailField(blank=True, null=True)
    city              = models.CharField(max_length=100, blank=True, null=True)
    county            = models.CharField(max_length=100, blank=True, null=True)
    state             = models.CharField(max_length=100, blank=True, null=True)
    zipcode           = models.CharField(max_length=10, blank=True, null=True)
    image             = models.ImageField(upload_to='profile_images/', default='default.jpg')

    def __str__(self):
        return f"{self.user.username}'s profile"

# Automatically create/update Profile when User is saved
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        instance.profile.save()

class MyUserProfile(models.Model):
    # One‑to‑one link with built‑in User    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # Extra fields—for example, phone and address
    phone = models.CharField(max_length=20,blank=True)
    empid = models.CharField(max_length=10,blank=True)
    address = models.CharField(max_length=100,blank=True)
    state = models.CharField(max_length=9,blank=True)
    avatar = models.ImageField(upload_to='avatar/',blank=True)

    def __str__(self):
        return self.user.username
    
class OrderComment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='comment_history')
    comment = models.TextField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']   # ← newest first by default    

    def __str__(self):
        return f"Comment on {self.order.Order_Number} at {self.created_at:%Y-%m-%d %H:%M}"
    
    @property
    def created_at_local(self):
        return localtime(self.created_at)














