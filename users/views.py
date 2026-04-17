from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.template.response import TemplateResponse

from .forms import CustomUserCreationForm, UserProfileForm
from .models import User


def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def users_list(request):
    users = User.objects.order_by('username')
    friend_ids = set(request.user.friends.values_list('id', flat=True))
    context = {
        'users': users,
        'friend_ids': friend_ids,
    }
    return render(request, 'users/user_list.html', context)


@login_required
def profile_detail(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_friend = request.user.friends.filter(pk=profile_user.pk).exists()

    if profile_user != request.user and not is_friend:
        raise PermissionDenied(
            'Вы можете просматривать только свою собственную страницу и профили своих друзей.'
        )

    context = {
        'profile_user': profile_user,
        'is_own_profile': request.user == profile_user,
        'is_friend': is_friend,
        'can_add_friend': request.user != profile_user and not is_friend,
        'friends': profile_user.friends.order_by('username'),
    }
    return render(request, 'users/profile_detail.html', context)


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлен.')
            return redirect('profile', username=request.user.username)
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'users/profile_form.html', {'form': form})


@login_required
def add_friend(request, username):
    friend = get_object_or_404(User, username=username)

    if friend == request.user:
        messages.warning(request, 'Нельзя добавить в друзья самого себя.')
    else:
        request.user.friends.add(friend)
        messages.success(request, f'Пользователь {friend.username} добавлен в друзья.')

    return redirect('profile', username=friend.username)


def custom_page_not_found(request, exception):
    return TemplateResponse(request, '404.html', status=404)
