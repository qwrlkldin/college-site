from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.views import LogoutView
from .models import Student, Group, Club
from .forms import StudentForm


# Бас бет
def home(request):
    if request.user.is_authenticated:
        return redirect('student_list')
    return render(request, 'students/home.html')


# Студенттер тізімі
@login_required
def student_list(request):
    students = Student.objects.all()
    return render(request, 'students/index.html', {'students': students})


# Жаңа студент қосу
@login_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm()

    groups = Group.objects.all()
    clubs = Club.objects.all()
    return render(request, 'students/add_student.html', {
        'form': form,
        'groups': groups,
        'clubs': clubs
    })


# Студентті көру
@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'students/detail.html', {'student': student})


# Студентті өзгерту
@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)

    groups = Group.objects.all()
    clubs = Club.objects.all()
    return render(request, 'students/edit_student.html', {
        'student': student,
        'form': form,
        'groups': groups,
        'clubs': clubs
    })


# Студентті жою
@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    return redirect('student_list')


# Профиль
@login_required
def profile(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        # Егер студент жоқ болса, жасау
        student = Student.objects.create(
            user=request.user,
            first_name=request.user.first_name,
            last_name=request.user.last_name
        )

    if request.method == 'POST' and 'photo' in request.FILES:
        student.photo = request.FILES['photo']
        student.save()
        return redirect('profile')

    return render(request, 'students/profile.html', {'student': student})


# Тіркелу
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        age = request.POST.get('age', 18)
        group_id = request.POST.get('group')

        # Пайдаланушы жасау
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Студент жасау
        group = None
        if group_id:
            try:
                group = Group.objects.get(id=group_id)
            except Group.DoesNotExist:
                pass

        student = Student.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            age=age,
            group=group
        )

        # Автоматты түрде кіру
        login(request, user)
        return redirect('profile')

    groups = Group.objects.all()
    return render(request, 'students/register.html', {'groups': groups})


# Қарапайым функция
def hello(request):
    return HttpResponse("Қош келдіңіз, колледж сайтына!")