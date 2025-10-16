from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Order
from .models import MyUserProfile

from datetime import timedelta
from django.utils import timezone



@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        MyUserProfile.objects.create(user=instance)
    else:
        # use lowercase reverse relation name:
        instance.myuserprofile.save()

@receiver(post_save, sender=Order)
def update_followup_fields(sender, instance, created, **kwargs):
    """
    After Order saves (auto_now has updated update_at),
    calculate followup_delta and next_followup_date.
    """
    # Only for HELOC & Cancelled
    if instance.Lender_Name == "HELOC" and instance.Status == "Cancelled":
        # Delta = now - update_at
        instance.followup_delta = timezone.now() - instance.update_at
        # Next followup = update_at + 1 day
        instance.next_followup_date = instance.update_at + timedelta(days=1)
    else:
        instance.followup_delta = None
        instance.next_followup_date = None

    # Save the instance again WITHOUT re-triggering post_save:
    Order.objects.filter(pk=instance.pk).update(
        followup_delta=instance.followup_delta,
        next_followup_date=instance.next_followup_date
    )    


       