from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib import messages
from django.contrib.auth.models import Group
from .forms import RegisterForm, EditUserForm
from utils.checks import  get_role, login_required

# View untuk registrasi user baru
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            # tambahkan user otomatis ke group 'users'
            group, created = Group.objects.get_or_create(name='users')
            user.groups.add(group)

            # langsung login setelah register
            login(request, user)

            messages.success(request, 'Registrasi berhasil, Anda sudah login.')
            return redirect('buku:daftar')
        
        # Menampilkan message error sesuai validasi yang gagal
        else:
            for _, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")

    else:
        form = RegisterForm()
    
    return render(request, 'auth/register.html', {'form': form})

# View user login
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(request, 'Login berhasil.')
            return redirect('buku:daftar')
        
        # Menampilkan message error sesuai validasi yang gagal
        else:
            for _, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = AuthenticationForm()
    
    return render(request, 'auth/login.html', {'form': form})

# view user logout
def logout_view(request):
    logout(request)
    messages.success(request, 'Anda telah logout.')
    return redirect('buku:daftar')

# Melihat user profile
@login_required
def profile_view(request):
    user = request.user
    role = get_role(request.user)

    context = {
        'user': user,
        'role': role,
    }
    
    return render(request, 'profile/profile.html', context)

# Mengedit profile
@login_required
def profile_edit(request):
    user = request.user
    role = get_role(request.user)

    # Inialisasi form data user atau reset password
    user_form = EditUserForm(request.POST, instance=user)
    password_form = PasswordChangeForm(user, request.POST)

    # Logika pemilihan form yang di submit untuk edit profile dan reset password
    if 'save_profile' in request.POST and user_form.is_valid():
        user_form.save()
        messages.success(request, 'Profil berhasil diperbarui')
        return redirect('users:edit')

    elif 'change_password' in request.POST and password_form.is_valid():
        user = password_form.save()
        update_session_auth_hash(request, user)
        messages.success(request, 'Password berhasil diganti')
        return redirect('users:edit')
    
    else:
        user_form = EditUserForm(instance=user)
        password_form = PasswordChangeForm(user)

    context = {
        'user_form': user_form,
        'password_form': password_form,
        'role' : role,
    }

    return render(request, 'profile/edit_profile.html',context)

# View untuk user yang tidak memiliki akses terhadap suatu halaman
def akses_ditolak(request):
    return render(request, 'akses_ditolak.html', status=403)