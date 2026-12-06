from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied


from django.contrib.auth.models import Group
from .forms import CustomUserCreationForm


from django.shortcuts import get_object_or_404
from .models import InternshipRequest
from .forms import InternshipRequestForm


from .models import CustomUser


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

@login_required
def dashboard(request):
    return render(request, 'accounts/dashboard.html', {'user': request.user})

@login_required
def lecturer_dashboard(request):
    # Check if the logged-in user is in the 'Lecturer' group OR is a superuser
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied  # Shows a 403 Forbidden page
    return render(request, 'accounts/lecturer_dashboard.html')

@login_required
def profile(request):
    group = request.user.groups.first()
    role = group.name if group else ("Admin" if request.user.is_superuser else "Unassigned")
    return render(request, 'accounts/profile.html', {'user': request.user, 'role': role})

#register form
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created! You can now log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

#intership rq form
@login_required
def create_request(request):
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.student = request.user
            internship.save()
            messages.success(request, "Internship request submitted.")
            return redirect('dashboard')
    else:
        form = InternshipRequestForm()
    return render(request, 'accounts/create_request.html', {'form': form})

@login_required
def update_request_status(request, pk, status):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    internship = get_object_or_404(InternshipRequest, pk=pk)
    if status in ['Approved', 'Rejected']:
        internship.status = status
        internship.save()
    return redirect('dashboard')


#dashboard
@login_required
def dashboard(request):
    is_student = request.user.groups.filter(name='Student').exists()
    is_lecturer = request.user.groups.filter(name='Lecturer').exists()
    is_admin = request.user.groups.filter(name='Admin').exists() or request.user.is_superuser

    context = {
        'is_student': is_student,
        'is_lecturer': is_lecturer,
        'is_admin': is_admin,
        'my_requests': InternshipRequest.objects.filter(student=request.user) if is_student else None,
        'review_queue': InternshipRequest.objects.all() if is_lecturer else None,
        'all_users': CustomUser.objects.all() if is_admin else None,
    }
    return render(request, 'accounts/dashboard.html', context)