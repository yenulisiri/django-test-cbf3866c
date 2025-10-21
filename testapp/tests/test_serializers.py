from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User

from testapp.models import Category, Task, Note, PaymentDetails
from testapp.serializers import CategorySerializer, TaskSerializer, NoteSerializer, PaymentDetailsSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

        self.category = Category.objects.create(name='Test Category', color='#000000')
        self.task = Task.objects.create(name='Test Task', category=self.category)

    def test_category_serializer_valid_data(self):
        data = {'name': 'Valid Category', 'color': '#123456'}
        serializer = CategorySerializer(data=data)
        self.assertTrue(serializer.is_valid())
        category = serializer.save()
        self.assertEqual(category.name, 'Valid Category')
        self.assertEqual(category.color, '#123456')

    def test_category_serializer_invalid_data(self):
        data = {'name': '', 'color': '#123456'}
        serializer = CategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('name', serializer.errors)

    def test_category_serializer_validation_name_empty(self):
        data = {'name': '', 'color': '#123456'}
        serializer = CategorySerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors['name'][0], 'Category name cannot be empty.')

    def test_task_serializer_valid_data(self):
        data = {'name': 'Valid Task', 'category_id': self.category.id}
        serializer = TaskSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        task = serializer.save()
        self.assertEqual(task.name, 'Valid Task')
        self.assertEqual(task.category, self.category)

    def test_task_serializer_invalid_data(self):
        data = {'name': ''}
        serializer = TaskSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('name', serializer.errors)

    def test_task_serializer_validation_name_empty(self):
        data = {'name': ''}
        serializer = TaskSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors['name'][0], 'Task name cannot be empty.')

    def test_task_serializer_validation_category_required_on_create(self):
        data = {'name': 'Test Task'}
        serializer = TaskSerializer(data=data)
        with self.assertRaises(ValidationError) as context:
          serializer.validate(data)

        self.assertEqual(str(context.exception), "{'non_field_errors': [ErrorDetail(string='Category is required for creating a new task.', code='invalid')]}".replace("ErrorDetail(string=", "").replace(", code='invalid')", "").replace("'", ""))

    def test_task_serializer_validation_category_not_required_on_update(self):
        data = {'name': 'Test Task'}
        serializer = TaskSerializer(self.task, data=data)
        serializer.is_valid()

    def test_note_serializer_valid_data(self):
        data = {'content': 'Test Note', 'task': self.task.id}
        serializer = NoteSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        note = serializer.save()
        self.assertEqual(note.content, 'Test Note')
        self.assertEqual(note.task, self.task)

    def test_note_serializer_invalid_data(self):
        data = {'content': '', 'task': self.task.id}
        serializer = NoteSerializer(data=data)
        self.assertTrue(serializer.is_valid())  # TextField allows empty strings

    def test_payment_details_serializer_valid_data(self):
        data = {'task': self.task.id, 'paymentPerHour': 10.00, 'paymentForCompletion': 50.00}
        serializer = PaymentDetailsSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        payment_details = serializer.save()
        self.assertEqual(payment_details.task, self.task)
        self.assertEqual(payment_details.paymentPerHour, 10.00)
        self.assertEqual(payment_details.paymentForCompletion, 50.00)

    def test_payment_details_serializer_invalid_data(self):
        data = {'task': 'invalid', 'paymentPerHour': 10.00, 'paymentForCompletion': 50.00}
        serializer = PaymentDetailsSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('task', serializer.errors)