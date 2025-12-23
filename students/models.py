from django.db import models
from django.contrib.auth.models import User


class Group(models.Model):
    name = models.CharField(max_length=100, verbose_name="Группа аты")
    curator = models.CharField(max_length=100, verbose_name="Куратор")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группалар"


class Club(models.Model):
    name = models.CharField(max_length=100, verbose_name="Клуб аты")
    description = models.TextField(blank=True, verbose_name="Сипаттама")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Клуб"
        verbose_name_plural = "Клубтар"


class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Пайдаланушы"
    )
    first_name = models.CharField(max_length=50, verbose_name="Аты")
    last_name = models.CharField(max_length=50, verbose_name="Тегі")
    age = models.IntegerField(verbose_name="Жасы")
    photo = models.ImageField(
        upload_to='students/photos/',
        blank=True,
        null=True,
        verbose_name="Фото"
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Группа"
    )
    clubs = models.ManyToManyField(
        Club,
        blank=True,
        verbose_name="Клубтар"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Құрылған уақыты")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def full_name(self):
        return f"{self.last_name} {self.first_name}"

    class Meta:
        verbose_name = "Студент"
        verbose_name_plural = "Студенттер"
        ordering = ['last_name', 'first_name']