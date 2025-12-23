# students/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db import models
from django.contrib import messages
from django.utils import timezone
from django import forms
from django.shortcuts import render
from django.db.models import Avg, Min, Max
from .models import Student, Group, Club


# ==================== МАССАЛЫҚ ӘРЕКЕТТЕР ====================

@admin.action(description='📊 Таңдалған студенттердің жастарын көрсету')
def show_age_stats(modeladmin, request, queryset):
    """Таңдалған студенттердің орташа жасын көрсету"""
    if queryset.exists():
        result = queryset.aggregate(
            Avg('age'),
            Min('age'),
            Max('age')
        )
        avg_age = result['age__avg']
        min_age = result['age__min']
        max_age = result['age__max']
        count = queryset.count()

        message = f"""
        📊 Статистика таңдалған {count} студент үшін:
        • Орташа жасы: {avg_age:.1f} жыл
        • Ең кіші жасы: {min_age} жыл
        • Ең үлкен жасы: {max_age} жыл
        """
        modeladmin.message_user(request, message, messages.SUCCESS)
    else:
        modeladmin.message_user(request, "⚠️ Студенттер таңдалмаған!", messages.WARNING)


@admin.action(description='✅ Таңдалған студенттерді басқа группаға ауыстыру')
def move_to_other_group(modeladmin, request, queryset):
    """Студенттерді басқа группаға ауыстыру"""

    class GroupForm(forms.Form):
        group = forms.ModelChoiceField(
            queryset=Group.objects.all(),
            label='Жаңа группа',
            empty_label="Группаны таңдаңыз"
        )

    if 'apply' in request.POST:
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.cleaned_data['group']
            count = queryset.update(group=group)
            modeladmin.message_user(
                request,
                f'✅ {count} студент "{group.name}" группасына ауыстырылды',
                messages.SUCCESS
            )
            return
    else:
        form = GroupForm()

    return render(request, 'admin/move_to_group.html', {
        'items': queryset,
        'form': form,
        'opts': modeladmin.model._meta,
        'title': 'Студенттерді группаға ауыстыру'
    })


@admin.action(description='📧 Таңдалған студенттерге хабарлама жіберу')
def send_notification(modeladmin, request, queryset):
    """Студенттерге хабарлама жіберу (симуляция)"""
    count = queryset.count()

    def get_full_name(student):
        return f"{student.last_name} {student.first_name}"

    student_names = ', '.join([get_full_name(s) for s in queryset[:5]])

    if count > 5:
        student_names += f' ... және тағы {count - 5} студент'

    modeladmin.message_user(
        request,
        f'📧 Хабарлама дайындалуда...\n'
        f'Алушылар: {student_names}\n'
        f'Барлығы: {count} студент',
        messages.INFO
    )


# ==================== INLINE МОДЕЛЬДЕР ====================

class StudentInline(admin.TabularInline):
    model = Student
    extra = 1
    fields = ('first_name', 'last_name', 'age', 'group')
    readonly_fields = ('first_name', 'last_name', 'age', 'group')
    can_delete = False
    max_num = 10
    show_change_link = True


# ==================== GROUP ADMIN ====================

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'curator', 'student_count', 'average_age')
    list_filter = ('curator',)
    search_fields = ('name', 'curator')
    inlines = [StudentInline]

    def student_count(self, obj):
        count = obj.student_set.count()
        return f'👥 {count} студент'

    student_count.short_description = 'Студенттер саны'

    def average_age(self, obj):
        avg = obj.student_set.aggregate(Avg('age'))['age__avg']
        return f'📊 {avg:.1f} жаста' if avg else '📊 Есептелмеді'

    average_age.short_description = 'Орташа жасы'


# ==================== CLUB ADMIN ====================

@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ('name', 'description_short', 'member_count')
    search_fields = ('name', 'description')

    def description_short(self, obj):
        if obj.description and len(obj.description) > 50:
            return f'{obj.description[:50]}...'
        return obj.description or '-'

    description_short.short_description = 'Қысқаша сипаттама'

    def member_count(self, obj):
        count = obj.student_set.count()
        return f'👥 {count} мүше'

    member_count.short_description = 'Мүшелер саны'


# ==================== STUDENT ADMIN ====================

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    # Көрсетілетін өрістер
    list_display = (
        'get_photo_admin',
        'full_name',
        'age',
        'get_group',
        'club_count',
        'created_at_formatted'
    )

    # Тізімде іздеу
    search_fields = ('first_name', 'last_name', 'group__name')

    # Фильтрлер
    list_filter = (
        'group',
        'clubs',
        'age',
        'created_at',
    )

    # Тізімде тікелей өзгерту
    list_editable = ('age',)

    # Беттеу
    list_per_page = 20

    # Сұрыптау
    ordering = ('last_name', 'first_name')

    # Массалық әрекеттер
    actions = [
        move_to_other_group,
        show_age_stats,
        send_notification,
    ]

    # Форманы бөліктерге бөлу
    fieldsets = (
        ('🎯 Негізгі ақпарат', {
            'fields': (
                'photo_preview',
                'first_name',
                'last_name',
                'age',
                'user'
            ),
        }),
        ('🎓 Оқу процесі', {
            'fields': ('group', 'clubs'),
            'classes': ('collapse',),
        }),
        ('⏰ Қызмет көрсету', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )

    # Тек қана оқуға болатын өрістер
    readonly_fields = ('photo_preview', 'created_at')

    # Фильтр жолағы
    list_display_links = ('full_name',)

    # Дата қорытындысы
    date_hierarchy = 'created_at'

    # Әдістер
    def get_photo_admin(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" width="40" height="40" style="border-radius:50%;border:2px solid #3498db;" />',
                obj.photo.url
            )
        return format_html(
            '<div style="width:40px;height:40px;border-radius:50%;background:#ecf0f1;display:flex;align-items:center;justify-content:center;border:2px dashed #bdc3c7;">👤</div>'
        )

    get_photo_admin.short_description = '🖼️'

    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" width="100" height="100" style="border-radius:10px;margin:10px 0;" /><br><small>{}</small>',
                obj.photo.url,
                obj.photo.name
            )
        return '🖼️ Фото жоқ'

    photo_preview.short_description = 'Фото алдын ала қарау'

    def full_name(self, obj):
        return f'{obj.last_name} {obj.first_name}'

    full_name.short_description = 'Аты-жөні'
    full_name.admin_order_field = 'last_name'

    def get_group(self, obj):
        if obj.group:
            return format_html(
                '<span style="background:#3498db;color:white;padding:3px 8px;border-radius:4px;">{}</span>',
                obj.group.name
            )
        return format_html(
            '<span style="background:#e74c3c;color:white;padding:3px 8px;border-radius:4px;">Группа жоқ</span>'
        )

    get_group.short_description = 'Группа'

    def club_count(self, obj):
        count = obj.clubs.count()
        if count > 0:
            clubs_list = ', '.join([club.name for club in obj.clubs.all()])
            return format_html(
                '<span title="{}" style="background:#2ecc71;color:white;padding:3px 8px;border-radius:4px;">🎭 {} клуб</span>',
                clubs_list,
                count
            )
        return format_html(
            '<span style="background:#95a5a6;color:white;padding:3px 8px;border-radius:4px;">🎭 Клуб жоқ</span>'
        )

    club_count.short_description = 'Клубтар'

    def created_at_formatted(self, obj):
        delta = timezone.now() - obj.created_at
        if delta.days == 0:
            return '🕐 Бүгін'
        elif delta.days == 1:
            return '🕐 Кеше'
        elif delta.days < 7:
            return f'🕐 {delta.days} күн бұрын'
        return f'🕐 {obj.created_at.strftime("%d.%m.%Y")}'

    created_at_formatted.short_description = 'Қосылды'
    created_at_formatted.admin_order_field = 'created_at'

    # Өзгерту формасында көрсетілетін өрістер
    def get_fieldsets(self, request, obj=None):
        if not obj:
            # Жаңа студент қосқанда
            return (
                ('🎯 Негізгі ақпарат', {
                    'fields': ('first_name', 'last_name', 'age', 'user', 'photo')
                }),
                ('🎓 Оқу процесі', {
                    'fields': ('group', 'clubs')
                }),
            )
        return super().get_fieldsets(request, obj)