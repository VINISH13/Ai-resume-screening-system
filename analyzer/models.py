from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


# -----------------------------
# Custom User Manager
# -----------------------------
class CustomUserManager(BaseUserManager):

    def create_user(self, email, role, password=None):
        if not email:
            raise ValueError("Users must have an email address")

        email = self.normalize_email(email)
        user = self.model(email=email, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, role="ADMIN", password=None):
        user = self.create_user(
            email=email,
            role=role,
            password=password
        )
        user.is_staff = True
        user.is_superuser = True
        user.is_verified = True
        user.save(using=self._db)
        return user


# -----------------------------
# Custom User Model
# -----------------------------
class CustomUser(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = (
        ("CANDIDATE", "Candidate"),
        ("RECRUITER", "Recruiter"),
        ("ADMIN", "Admin"),
    )

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Resume fields (NEW 🔥)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    resume_text = models.TextField(null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    date_joined = models.DateTimeField(default=timezone.now)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["role"]

    def __str__(self):
        return self.email


# -----------------------------
# Job Model
# -----------------------------
class Job(models.Model):

    recruiter = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'RECRUITER'}
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    skills = models.CharField(max_length=300)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.recruiter.email}"


# -----------------------------
# Job Application Model
# -----------------------------
class JobApplication(models.Model):

    STATUS_CHOICES = (
        ("APPLIED", "Applied"),
        ("SHORTLISTED", "Shortlisted"),
        ("REJECTED", "Rejected"),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    candidate = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'CANDIDATE'}
    )

    applied_at = models.DateTimeField(auto_now_add=True)
    match_score = models.IntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="APPLIED"
    )

    def __str__(self):
        return f"{self.candidate.email} applied for {self.job.title}"