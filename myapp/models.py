from django.utils import timezone
from django.db import models

# Create your models here.

class UserSkill(models.Model):
    profile = models.ForeignKey(
        'Profile',                    # Link to Profile model
        on_delete=models.CASCADE,     # Delete skills if the profile is deleted
        related_name='user_skills'    # Access via profile.user_skills.all()
    )
    name = models.CharField(max_length=100)  # Removed unique=True
    category = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "tbl_userskill"
        # no unique_together needed; duplicates allowed

class User(models.Model):
    username = models.CharField(max_length=150)
    password = models.CharField(max_length=128)   # Normally handled by Django's built-in auth
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    
    USER_TYPES = (
        ('client', 'Client'),
        ('freelancer', 'Freelancer'),
    )
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='freelancer')
    
    is_verified = models.BooleanField(default=False)
    def name(self):
        return self.username 
    class Meta :
       db_table="tbl_registration"


class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=200, blank=True, null=True)
    title = models.CharField(max_length=200, blank=True, null=True)
    about = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    skills = models.ManyToManyField(UserSkill, related_name="profiles", blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    class Meta:
        db_table = "tbl_profile"



class Job(models.Model):
    JOB_TYPES = (
        ('fixed', 'Fixed'),
        ('hourly', 'Hourly'),
    )
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posted_jobs")
    title = models.CharField(max_length=200)
    description = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    experince = models.CharField(max_length=200, null=True, blank=True)
    category = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "tbl_job"

class Skill(models.Model):
    name = models.CharField(max_length=100)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="skills", null=True, blank=True)
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name="skills", null=True, blank=True)

    class Meta:
        db_table = "tbl_skill"
        unique_together = ('name', 'job')




class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = "tbl_category"



class Proposal(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='proposals')
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_proposals')
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_proposals')
    proposed_amount = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_days = models.PositiveIntegerField()
    attachment = models.FileField(upload_to='proposal_attachments/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tbl_proposal"



class Contract(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='contracts')
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='client_contracts')
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='freelancer_contracts')

    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=50,
        choices=[
            ('active', 'Active'),
            ('inprogress', 'Inprogress'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='active'
    )

    contract_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(
        max_length=50,
        choices=[
            ('pending', 'Pending'),
            ('paid', 'Paid'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    payment_status = models.CharField(
    max_length=50,
    choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),

    ],
    default='pending'
)

    class Meta:
        db_table = "tbl_contract"

    def __str__(self):
        return f"{self.job.title} - {self.freelancer.name}"
    




class Timeline(models.Model):
    contract = models.ForeignKey(Contract, related_name="timelines", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=50, default="Not Started")
    description = models.TextField(blank=True)

    class Meta:
        db_table = "tbl_timeline"


class Message(models.Model):
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    attachment = models.FileField(upload_to='contracts_attachments/', blank=True, null=True)

    class Meta:
        db_table = "tbl_message"


class Payment(models.Model):
    contract_id = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='payment', null=True, blank=True)
    payment_id = models.CharField(max_length=100)
    order_id = models.CharField(max_length=100, null=True, blank=True)
    signature = models.CharField(max_length=255)
    amount = models.FloatField()
    currency = models.CharField(max_length=10)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tbl_payment"

   
    





    


