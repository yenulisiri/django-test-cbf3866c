from django.db import models
from django.contrib.auth.models import User
import uuid


class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    color = models.CharField(max_length=7, default="#FFFFFF")

    def __str__(self):
        return self.name


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    color = models.CharField(max_length=7, default="#FFFFFF")
    description = models.TextField(blank=True, null=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    dueDate = models.DateField(blank=True, null=True)
    isCompleted = models.BooleanField(default=False)
    timerDuration = models.DurationField(default='00:00:00')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='tasks')
    parentTask = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, related_name='subtasks')

    def __str__(self):
        return self.name


class Note(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField()
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='notes')

    def __str__(self):
        return self.content


class PaymentDetails(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.OneToOneField(Task, on_delete=models.CASCADE, related_name='payment_details')
    paymentPerHour = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paymentForCompletion = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    isPaid = models.BooleanField(default=False)
    termsOfPayment = models.TextField(blank=True, null=True)
    paymentNote = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Payment Details for {self.task.name}"