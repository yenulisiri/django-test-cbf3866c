import json
import datetime
from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User

from testapp.models import Category, Task, Note, PaymentDetails


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

        self.category = Category.objects.create(name='Test Category', color='#000000')

    def test_create_task_with_valid_attributes(self):
        url = reverse('task-list')
        data = {'name': 'New Task', 'color': '#FFFFFF', 'description': 'Task Description',
                'priority': 'HIGH', 'dueDate': '2024-12-31', 'isCompleted': False, 'timerDuration': '00:30:00', 'category_id': self.category.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        task = Task.objects.get()
        self.assertEqual(task.name, 'New Task')
        self.assertEqual(task.color, '#FFFFFF')
        self.assertEqual(task.description, 'Task Description')
        self.assertEqual(task.priority, 'HIGH')
        self.assertEqual(task.dueDate, datetime.date(2024, 12, 31))
        self.assertEqual(task.isCompleted, False)
        self.assertEqual(str(task.timerDuration), '0:30:00')

    def test_create_task_with_optional_description(self):
        url = reverse('task-list')
        data = {'name': 'New Task', 'color': '#FFFFFF', 'priority': 'HIGH', 'category_id': self.category.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        task = Task.objects.get()
        self.assertEqual(task.name, 'New Task')
        self.assertEqual(task.description, None)

    def test_reject_task_creation_with_missing_required_attribute(self):
        url = reverse('task-list')
        data = {'color': '#FFFFFF', 'description': 'Task Description',
                'priority': 'HIGH', 'dueDate': '2024-12-31', 'isCompleted': False, 'timerDuration': '00:30:00'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)
        self.assertIn('name', response.data)

    def test_reject_task_creation_with_invalid_due_date_format(self):
        url = reverse('task-list')
        data = {'name': 'New Task', 'color': '#FFFFFF', 'description': 'Task Description',
                'priority': 'HIGH', 'dueDate': '12-31-2024', 'isCompleted': False, 'timerDuration': '00:30:00', 'category_id': self.category.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)
        self.assertIn('dueDate', response.data)

    def test_create_subtask_with_valid_data(self):
        parent_task = Task.objects.create(name='Parent Task', category=self.category)
        url = reverse('task-list')
        data = {'name': 'New Subtask', 'category_id': self.category.id, 'parent_task': parent_task.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 2)
        subtask = Task.objects.get(name='New Subtask')
        self.assertEqual(subtask.parentTask, parent_task)

    def test_create_subtask_with_maximum_allowed_length_fields(self):
        max_length_string = 'A' * 200
        parent_task = Task.objects.create(name='Parent Task', category=self.category)
        url = reverse('task-list')
        data = {'name': max_length_string, 'description': max_length_string, 'category_id': self.category.id, 'parent_task': parent_task.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 2)
        subtask = Task.objects.get(name=max_length_string)
        self.assertEqual(subtask.name, max_length_string)
        self.assertEqual(subtask.description, max_length_string)
        self.assertEqual(subtask.parentTask, parent_task)

    def test_reject_subtask_creation_with_non_existent_parent_task(self):
        invalid_uuid = uuid.uuid4()
        url = reverse('task-list')
        data = {'name': 'Invalid Subtask', 'description': 'Invalid Description', 'category_id': self.category.id, 'parent_task': invalid_uuid}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)
        self.assertIn('parent_task', response.data)

    def test_reject_subtask_creation_due_to_missing_mandatory_field(self):
        parent_task = Task.objects.create(name='Parent Task', category=self.category)
        url = reverse('task-list')
        data = {'description': 'Missing Title', 'category_id': self.category.id, 'parent_task': parent_task.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 1)
        self.assertIn('name', response.data)

    def test_update_task_attributes_successfully(self):
        task = Task.objects.create(name='Original Task Name', category=self.category)
        url = reverse('task-detail', kwargs={'pk': task.id})
        data = {'name': 'Updated Task Name', 'color': '#FFFFFF', 'description': 'Updated description',
                'priority': 'HIGH', 'dueDate': '2024-12-31', 'isCompleted': True, 'timerDuration': '01:00:00', 'category_id': self.category.id}

        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        updated_task = Task.objects.get(pk=task.id)
        self.assertEqual(updated_task.name, 'Updated Task Name')
        self.assertEqual(updated_task.color, '#FFFFFF')
        self.assertEqual(updated_task.description, 'Updated description')
        self.assertEqual(updated_task.priority, 'HIGH')
        self.assertEqual(updated_task.dueDate, datetime.date(2024, 12, 31))
        self.assertEqual(updated_task.isCompleted, True)
        self.assertEqual(str(updated_task.timerDuration), '1:00:00')

    def test_update_only_specific_task_attributes(self):
        task = Task.objects.create(name='Original Task Name', color='#123456', description='Original description',
                                    priority='MEDIUM', dueDate=datetime.date(2023, 1, 1), isCompleted=False, timerDuration='00:00:00', category=self.category)
        url = reverse('task-detail', kwargs={'pk': task.id})
        data = {'name': 'Partially Updated Task Name', 'dueDate': '2024-11-30', 'category_id': self.category.id}

        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        updated_task = Task.objects.get(pk=task.id)
        self.assertEqual(updated_task.name, 'Partially Updated Task Name')
        self.assertEqual(updated_task.dueDate, datetime.date(2024, 11, 30))
        self.assertEqual(updated_task.color, '#123456')  # Unchanged
        self.assertEqual(updated_task.description, 'Original description')  # Unchanged
        self.assertEqual(updated_task.priority, 'MEDIUM')  # Unchanged
        self.assertEqual(updated_task.isCompleted, False)  # Unchanged
        self.assertEqual(str(updated_task.timerDuration), '0:00:00')  # Unchanged

    def test_reject_task_update_with_invalid_due_date(self):
        task = Task.objects.create(name='Original Task Name', category=self.category)
        url = reverse('task-detail', kwargs={'pk': task.id})
        data = {'dueDate': '2020-01-01', 'category_id': self.category.id}

        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn('dueDate', response.data)
        original_task = Task.objects.get(pk=task.id)
        self.assertEqual(original_task.name, 'Original Task Name')

    def test_move_task_to_new_category_successfully(self):
        task = Task.objects.create(name='Task to Move', category=self.category)
        new_category = Category.objects.create(name='New Category', color='#FFFFFF')
        url = reverse('task-detail', kwargs={'pk': task.id})
        data = {'name': 'Task to Move', 'category_id': new_category.id}
        response = self.client.put(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_task = Task.objects.get(pk=task.id)
        self.assertEqual(updated_task.category, new_category)

    def test_move_subtask_to_new_parent_task_successfully(self):
        parent_task1 = Task.objects.create(name='Parent Task 1', category=self.category)
        parent_task2 = Task.objects.create(name='Parent Task 2', category=self.category)
        subtask = Task.objects.create(name='Subtask to Move', category=self.category, parentTask=parent_task1)
        url = reverse('task-detail', kwargs={'pk': subtask.id})
        data = {'name': 'Subtask to Move', 'category_id': self.category.id, 'parent_task': parent_task2.id}
        response = self.client.put(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_subtask = Task.objects.get(pk=subtask.id)
        self.assertEqual(updated_subtask.parentTask, parent_task2)

    def test_reject_move_task_request_due_to_invalid_category_id(self):
        task = Task.objects.create(name='Task to Move', category=self.category)
        invalid_category_id = uuid.uuid4()
        url = reverse('task-detail', kwargs={'pk': task.id})
        data = {'name': 'Task to Move', 'category_id': invalid_category_id}
        response = self.client.put(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('category_id', response.data)
        original_task = Task.objects.get(pk=task.id)
        self.assertEqual(original_task.category, self.category)

    def test_delete_task_with_subtasks_successfully(self):
        task_a = Task.objects.create(name='Task A', category=self.category)
        task_b = Task.objects.create(name='Task B', category=self.category, parentTask=task_a)
        task_c = Task.objects.create(name='Task C', category=self.category, parentTask=task_a)
        task_d = Task.objects.create(name='Task D', category=self.category, parentTask=task_b)

        url = reverse('task-detail', kwargs={'pk': task_a.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)

    def test_delete_task_with_no_subtasks_successfully(self):
        task_e = Task.objects.create(name='Task E', category=self.category)
        url = reverse('task-detail', kwargs={'pk': task_e.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)

    def test_reject_deletion_of_non_existent_task(self):
        non_existent_task_id = uuid.uuid4()
        url = reverse('task-detail', kwargs={'pk': non_existent_task_id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_mark_task_as_completed_successfully(self):
        task = Task.objects.create(name='Task to Complete', category=self.category)
        url = reverse('task-actions', kwargs={'pk': task.id, 'action': 'complete'})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_task = Task.objects.get(pk=task.id)
        self.assertTrue(updated_task.isCompleted)

    def test_mark_task_as_uncompleted_successfully(self):
        task = Task.objects.create(name='Task to Uncomplete', category=self.category, isCompleted=True)
        url = reverse('task-actions', kwargs={'pk': task.id, 'action': 'uncomplete'})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_task = Task.objects.get(pk=task.id)
        self.assertFalse(updated_task.isCompleted)

    def test_reject_completion_of_non_existent_task(self):
        non_existent_task_id = uuid.uuid4()
        url = reverse('task-actions', kwargs={'pk': non_existent_task_id, 'action': 'complete'})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_reset_timer_successfully(self):
        task = Task.objects.create(name='Task to Reset', category=self.category, timerDuration='01:30:45')
        url = reverse('task-actions', kwargs={'pk': task.id, 'action': 'reset_timer'})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_task = Task.objects.get(pk=task.id)
        self.assertEqual(str(updated_task.timerDuration), '0:00:00')

    def test_reject_reset_timer_for_non_existent_task(self):
        non_existent_task_id = uuid.uuid4()
        url = reverse('task-actions', kwargs={'pk': non_existent_task_id, 'action': 'reset_timer'})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_sum_subtasks_costs(self):
        task = Task.objects.create(name='Parent Task', category=self.category)
        payment_details = PaymentDetails.objects.create(task=task)

        subtask1 = Task.objects.create(name='Subtask 1', category=self.category, parentTask=task)
        payment_details1 = PaymentDetails.objects.create(task=subtask1, paymentForCompletion=10)

        subtask2 = Task.objects.create(name='Subtask 2', category=self.category, parentTask=task)
        payment_details2 = PaymentDetails.objects.create(task=subtask2, paymentPerHour=5)

        url = reverse('sum-subtasks-costs', kwargs={'task_id': task.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_cost'], 15)

    @patch('webbrowser.open_new_tab')
    def test_open_todomoo_website_successfully(self, mock_open_new_tab):
        url = reverse('open-website', kwargs={'website': 'todomoo'})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_open_new_tab.assert_called_with('https://www.example.com/todomoo')

    @patch('webbrowser.open_new_tab')
    def test_open_sourceforge_website_successfully(self, mock_open_new_tab):
        url = reverse('open-website', kwargs={'website': 'sourceforge'})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_open_new_tab.assert_called_with('https://sourceforge.net/projects/todomoo')

    def test_create_category_with_valid_attributes(self):
        url = reverse('category-list')
        data = {'name': 'New Category', 'color': '#123456'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 2)
        category = Category.objects.get(name='New Category')
        self.assertEqual(category.color, '#123456')

    def test_edit_existing_category(self):
        url = reverse('category-detail', kwargs={'pk': self.category.id})
        data = {'name': 'Updated Category Name', 'color': '#654321'}
        response = self.client.put(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        updated_category = Category.objects.get(pk=self.category.id)
        self.assertEqual(updated_category.name, 'Updated Category Name')
        self.assertEqual(updated_category.color, '#654321')

    def test_delete_category_with_tasks_and_subtasks(self):
        task = Task.objects.create(name='Task in Category', category=self.category)
        url = reverse('category-detail', kwargs={'pk': self.category.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Category.objects.count(), 0)
        self.assertEqual(Task.objects.count(), 0)

    def test_create_note_for_a_task(self):
        url = reverse('note-create')
        data = {'content': 'This is a test note', 'task': self.task.id}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.count(), 1)
        note = Note.objects.get()
        self.assertEqual(note.content, 'This is a test note')
        self.assertEqual(note.task, self.task)

    def test_delete_existing_note(self):
        note = Note.objects.create(content='Note to Delete', task=self.task)
        url = reverse('note-detail', kwargs={'pk': note.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Note.objects.count(), 0)