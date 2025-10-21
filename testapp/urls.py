from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.CategoryAPIView.as_view(), name='category-list'),
    path('categories/<uuid:pk>/', views.CategoryDetailAPIView.as_view(), name='category-detail'),
    path('tasks/', views.TaskAPIView.as_view(), name='task-list'),
    path('tasks/<uuid:pk>/', views.TaskDetailAPIView.as_view(), name='task-detail'),
    path('notes/', views.NoteAPIView.as_view(), name='note-create'),
    path('notes/<uuid:pk>/', views.NoteDetailAPIView.as_view(), name='note-detail'),
    path('payment-details/<uuid:task_id>/', views.PaymentDetailsAPIView.as_view(), name='payment-details'),
    path('tasks/<uuid:pk>/<str:action>/', views.TaskActionsAPIView.as_view(), name='task-actions'),
    path('export-tasks/', views.ExportTasksAPIView.as_view(), name='export-tasks'),
    path('backup-database/', views.BackupDatabaseAPIView.as_view(), name='backup-database'),
    path('sum-subtasks-costs/<uuid:task_id>/', views.SumSubtasksCostsAPIView.as_view(), name='sum-subtasks-costs'),
    path('open-website/<str:website>/', views.OpenWebsiteAPIView.as_view(), name='open-website'),
]