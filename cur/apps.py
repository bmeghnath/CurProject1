from django.apps import AppConfig
from django.db.models.signals import post_migrate

# class CurConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'cur'

class CurConfig(AppConfig):
    name = 'cur'

    def ready(self):
        post_migrate.connect(create_roles_and_perms, sender=self)

# signal function
def create_roles_and_perms(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission
    from django.contrib.contenttypes.models import ContentType
    from cur.models import Order

    # ContentType for Order model
    ct = ContentType.objects.get_for_model(Order)

    # jo permissions aapko chahiye
    perms = {
        'add_order': Permission.objects.get_or_create(
            codename='add_order',
            name='Can add order',
            content_type=ct
        )[0],
        'change_order': Permission.objects.get_or_create(
            codename='change_order',
            name='Can change order',
            content_type=ct
        )[0],
        'view_order': Permission.objects.get_or_create(
            codename='view_order',
            name='Can view order',
            content_type=ct
        )[0],
        'delete_order': Permission.objects.get_or_create(
            codename='delete_order',
            name='Can delete order',
            content_type=ct
        )[0],
    }

    # roles (groups) banayenge
    roles = {
        'Manager': ['add_order', 'change_order', 'view_order'],         # future: add 'delete_order'
        'TeamLead': ['add_order', 'change_order', 'view_order'],
        'Executive': ['add_order', 'change_order', 'view_order'],
    }

    for role_name, perm_keys in roles.items():
        grp, created = Group.objects.get_or_create(name=role_name)
        # existing perms clear karke naya assign karenge
        grp.permissions.clear()
        for pk in perm_keys:
            grp.permissions.add(perms[pk])
        grp.save()    

