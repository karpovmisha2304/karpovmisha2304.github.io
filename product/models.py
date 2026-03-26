from django.db import models
from django.contrib.auth.models import User
from datetime import date

class WeekMenu(models.Model):
    start_date = models.DateField(default=date.today)
    created_at = models.DateTimeField(auto_now_add=True)
    menu_data = models.JSONField()  # содержит {'menu': menu_by_day, 'pastries': pastries}

    def __str__(self):
        return f"Меню с {self.start_date}"

class UserChoice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=40, db_index=True, null=True, blank=True)
    week_menu = models.ForeignKey(WeekMenu, on_delete=models.CASCADE)
    day = models.CharField(max_length=2, choices=[('Пн','Пн'), ('Вт','Вт'), ('Ср','Ср'), ('Чт','Чт'), ('Пт','Пт')])
    salad = models.CharField(max_length=200)
    soup = models.CharField(max_length=200)
    main = models.CharField(max_length=200)
    side = models.CharField(max_length=200)
    pastry = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        unique_together = ('user', 'week_menu', 'day')
        # для обратной совместимости с сессиями можно добавить уникальность по session_key