import datetime
import uuid

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User

from testapp.models import Category, Task, Note, PaymentDetails


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

        self.category = Category.objects.create(name='Test Category', color='#000000')

    def test_category_creation(self):
        category = Category.objects.create(name='Another Category', color='#FFFFFF')
        self.assertIsInstance(category, Category)
        self.assertEqual(str(category), 'Another Category')
        self.assertTrue(uuid.UUID(str(category.id)))

    def test_task_creation(self):
        task = Task.objects.create(name='Test Task', category=self.category)
        self.assertIsInstance(task, Task)
        self.assertEqual(str(task), 'Test Task')
        self.assertTrue(uuid.UUID(str(task.id)))

    def test_note_creation(self):
        task = Task.objects.create(name='Test Task', category=self.category)
        note = Note.objects.create(content='Test Note Content', task=task)
        self.assertIsInstance(note, Note)
        self.assertEqual(str(note), 'Test Note Content')
        self.assertTrue(uuid.UUID(str(note.id)))

    def test_payment_details_creation(self):
        task = Task.objects.create(name='Test Task', category=self.category)
        payment_details = PaymentDetails.objects.create(task=task)
        self.assertIsInstance(payment_details, PaymentDetails)
        self.assertEqual(str(payment_details), f"Payment Details for {task.name}")

    def test_task_priority_choices(self):
        task = Task.objects.create(name="Priority Test", category=self.category, priority='LOW')
        self.assertEqual(task.priority, 'LOW')

        task.priority = 'HIGH'
        task.save()
        self.assertEqual(task.priority, 'HIGH')

        with self.assertRaises(ValidationError):
            task.priority = 'INVALID'  # This should raise an exception

    def test_category_string_representation(self):
        category = Category(name="My Category")
        self.assertEqual(str(category), "My Category")

    def test_task_default_values(self):
        task = Task.objects.create(name="Default Values Task", category=self.category)
        self.assertEqual(task.color, "#FFFFFF")
        self.assertEqual(task.priority, "MEDIUM")
        self.assertIsNone(task.dueDate)
        self.assertFalse(task.isCompleted)
        self.assertEqual(task.timerDuration, datetime.timedelta(seconds=0))
        self.assertIsNone(task.description)
        self.assertIsNone(task.parentTask)
        self.assertEqual(task.category, self.category)

    def test_payment_details_default_values(self):
        task = Task.objects.create(name="Payment Details Task", category=self.category)
        payment_details = PaymentDetails.objects.create(task=task)
        self.assertEqual(payment_details.paymentPerHour, 0.00)
        self.assertEqual(payment_details.paymentForCompletion, 0.00)
        self.assertFalse(payment_details.isPaid)
        self.assertIsNone(payment_details.termsOfPayment)
        self.assertIsNone(payment_details.paymentNote)

    def test_category_name_max_length(self):
        long_name = 'A' * 200
        category = Category.objects.create(name=long_name, color="#FFFFFF")
        self.assertEqual(category.name, long_name)

    def test_task_name_max_length(self):
        long_name = 'A' * 200
        task = Task.objects.create(name=long_name, category=self.category)
        self.assertEqual(task.name, long_name)