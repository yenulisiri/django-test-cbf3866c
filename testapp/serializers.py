from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Category, Task, Note, PaymentDetails
from django.core.exceptions import ValidationError


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'color']

    def validate_name(self, value):
        if not value:
            raise ValidationError("Category name cannot be empty.")
        return value


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'content', 'task']


class PaymentDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentDetails
        fields = ['id', 'task', 'paymentPerHour', 'paymentForCompletion', 'isPaid', 'termsOfPayment', 'paymentNote']


class TaskSerializer(serializers.ModelSerializer):
    notes = NoteSerializer(many=True, read_only=True)
    payment_details = PaymentDetailsSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), write_only=True, source='category')
    parent_task = serializers.PrimaryKeyRelatedField(queryset=Task.objects.all(), allow_null=True, write_only=True, source='parentTask')

    class Meta:
        model = Task
        fields = ['id', 'name', 'color', 'description', 'priority', 'dueDate', 'isCompleted', 'timerDuration', 'category', 'category_id', 'parentTask', 'parent_task', 'notes', 'payment_details']

    def validate_name(self, value):
        if not value:
            raise ValidationError("Task name cannot be empty.")
        return value

    def validate(self, data):
        if self.instance is None and 'category' not in data and 'category_id' not in self.initial_data:
            raise ValidationError("Category is required for creating a new task.")
        return data