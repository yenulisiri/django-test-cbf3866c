from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Category, Task, Note, PaymentDetails
from .serializers import CategorySerializer, TaskSerializer, NoteSerializer, PaymentDetailsSerializer
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
import csv
from django.http import HttpResponse
import sqlite3
import shutil
import webbrowser


class CategoryAPIView(APIView):
    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryDetailAPIView(APIView):
    def get(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        serializer = CategorySerializer(category)
        return Response(serializer.data)

    def put(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        serializer = CategorySerializer(category, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        category = get_object_or_404(Category, pk=pk)
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TaskAPIView(APIView):
    def get(self, request):
        tasks = Task.objects.all()
        serializer = TaskSerializer(tasks, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = TaskSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskDetailAPIView(APIView):
    def get(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    def put(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        serializer = TaskSerializer(task, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class NoteAPIView(APIView):
    def post(self, request):
        serializer = NoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class NoteDetailAPIView(APIView):
    def get(self, request, pk):
        note = get_object_or_404(Note, pk=pk)
        serializer = NoteSerializer(note)
        return Response(serializer.data)

    def delete(self, request, pk):
        note = get_object_or_404(Note, pk=pk)
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PaymentDetailsAPIView(APIView):
    def get(self, request, task_id):
        payment_details = get_object_or_404(PaymentDetails, task_id=task_id)
        serializer = PaymentDetailsSerializer(payment_details)
        return Response(serializer.data)

    def put(self, request, task_id):
        payment_details = get_object_or_404(PaymentDetails, task_id=task_id)
        serializer = PaymentDetailsSerializer(payment_details, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskActionsAPIView(APIView):
    def post(self, request, pk, action):
        task = get_object_or_404(Task, pk=pk)

        if action == 'complete':
            task.isCompleted = True
        elif action == 'uncomplete':
            task.isCompleted = False
        elif action == 'start_timer':
            pass
        elif action == 'pause_timer':
            pass
        elif action == 'reset_timer':
            task.timerDuration = '00:00:00'
        else:
            return Response({"error": "Invalid action"}, status=status.HTTP_400_BAD_REQUEST)

        task.save()
        serializer = TaskSerializer(task)
        return Response(serializer.data)


class ExportTasksAPIView(APIView):
    def post(self, request):
        file_name = request.data.get('file_name')
        if not file_name:
            return Response({"error": "File name is required"}, status=status.HTTP_400_BAD_REQUEST)

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{file_name}.csv"'

        writer = csv.writer(response)
        writer.writerow(['Task ID', 'Name', 'Description', 'Priority', 'Due Date', 'Completed', 'Category'])

        tasks = Task.objects.all()
        for task in tasks:
            writer.writerow([task.id, task.name, task.description, task.priority, task.dueDate, task.isCompleted, task.category.name])

        return response


class BackupDatabaseAPIView(APIView):
    def post(self, request):
        backup_file_name = request.data.get('backup_file_name')
        if not backup_file_name:
            return Response({"error": "Backup file name is required"}, status=status.HTTP_400_BAD_REQUEST)

        db_file = 'db.sqlite3'  # Assuming default SQLite file name
        try:
            shutil.copy2(db_file, backup_file_name + '.sqlite3')
            return Response({"success": "Database backed up successfully"})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SumSubtasksCostsAPIView(APIView):
    def get(self, request, task_id):
        task = get_object_or_404(Task, pk=task_id)
        payment_details = task.payment_details
        subtasks = task.subtasks.all()
        total_cost = 0
        for subtask in subtasks:
            if hasattr(subtask, 'payment_details'):
                total_cost += subtask.payment_details.paymentForCompletion + subtask.payment_details.paymentPerHour
        payment_details.paymentForCompletion = total_cost
        payment_details.save()
        return Response({'total_cost': total_cost})


class OpenWebsiteAPIView(APIView):
    def post(self, request, website):
        if website == 'todomoo':
            webbrowser.open_new_tab('https://www.example.com/todomoo') # Replace with the real URL
        elif website == 'sourceforge':
            webbrowser.open_new_tab('https://sourceforge.net/projects/todomoo') # Replace with the real URL
        else:
            return Response({"error": "Invalid website specified"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"success": "Website opened in a new tab"})