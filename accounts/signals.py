from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import OperatorProfile, OperatorUser


@receiver(post_save, sender=OperatorUser)
def create_or_sync_operator_profile(sender, instance, created, **kwargs):
    if created:
        OperatorProfile.objects.create(user=instance)
        group_name = (
            'Flight_Commanders'
            if instance.role == OperatorUser.RoleChoices.COMMANDER
            else 'Field_Technicians'
        )
        group, _ = Group.objects.get_or_create(name=group_name)
        instance.groups.add(group)