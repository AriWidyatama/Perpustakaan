from django.contrib import messages
from django.shortcuts import redirect
from functools import wraps

# Mengecek group user sebagai 'operator'
def is_operator(user):
    if user.is_authenticated:
        return user.groups.filter(name='operator').exists()
    return False

# Mengecek group user sebagai 'users'
def is_users(user):
    if user.is_authenticated:
        return user.groups.filter(name='users').exists()
    return False

# Membedakan role setiap users berdasarkan group
def get_role(user):
    if user.is_authenticated:
        if is_operator(user):
            return 'operator'
        elif is_users(user):
            return 'users'
        else:
            return 'guest'
    else:
        return 'guest'

# Decorator untuk mengecek user sudah login atau belum
def login_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Mengecek user sudah login atau belum dan mengarahkan ke halaman login jika belum
        if not request.user.is_authenticated:
            messages.warning(request, "Anda harus login untuk mengakses halaman tersebut.")
            return redirect('users:login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# Decorator untuk mengecek user sudah login atau belum serta akses sebagai operator
def operator_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):

        # Mengecek user sudah login atau belum
        if not request.user.is_authenticated:
            messages.warning(request, "Anda harus login untuk mengakses halaman ini.")
            return redirect('users:login')

        # Menolak akses ke halaman jika role bukan operator
        if not is_operator(request.user):
            messages.warning(request, "Hanya Operator yang bisa mengakses halaman ini.")
            return redirect('users:akses_ditolak')

        return view_func(request, *args, **kwargs)

    return _wrapped_view

# Decorator untuk mengecek user sudah login atau belum serta akses sebagai operator
def users_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):

        # Mengecek user sudah login atau belum
        if not request.user.is_authenticated:
            messages.warning(request, "Anda harus login untuk mengakses halaman ini.")
            return redirect('users:login')

        # Menolak akses ke halaman jika role bukan users
        if not is_users(request.user):
            messages.warning(request, "Hanya Users yang bisa mengakses halaman ini.")
            return redirect('users:akses_ditolak')

        return view_func(request, *args, **kwargs)

    return _wrapped_view