from django.contrib.auth.models import BaseUserManager
from django.utils import timezone

class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where email is the unique identifier
    for authentication instead of usernames, and Firebase UID is used.
    """
    def _create_user(self, uid, email, full_name, password, **extra_fields):
        """
        Create and save a user with the given email, full_name, and uid.
        Password is not used for authentication but is required by Django's AbstractBaseUser.
        It can be set to None or an unusable password.
        """
        if not email:
            raise ValueError('The Email field must be set')
        if not uid:
            raise ValueError('The Firebase UID must be provided')
        
        email = self.normalize_email(email)
        user = self.model(
            uid=uid, 
            email=email, 
            full_name=full_name,
            last_login=timezone.now(), 
            **extra_fields
        )
        # Set an unusable password for users authenticated via Firebase
        user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, uid, email, full_name, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(uid, email, full_name, None, **extra_fields)

    def create_superuser(self, uid, email, full_name, password=None, **extra_fields):
        """
        Superuser creation is typically for admin panel access and might not
        be linked to a Firebase user.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN') # Optional: an admin role

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        # For superusers created via command line, password is required
        if not password:
            raise ValueError('Superuser must have a password.')

        email = self.normalize_email(email)
        user = self.model(uid=uid, email=email, full_name=full_name, **extra_fields)
        user.set_password(password) # Set a real password for CLI-created superuser
        user.save(using=self._db)
        return user