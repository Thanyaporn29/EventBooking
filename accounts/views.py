# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils.http import url_has_allowed_host_and_scheme
from django.urls import reverse
from .forms import UserForm, ProfileForm


@login_required
def profile(request):
    profile = getattr(request.user, "profile", None)
    return render(request, "Authen/profile.html", {"profile": profile})


@login_required
def profile_edit(request):
    profile = getattr(request.user, "profile", None)
    if profile is None:
        from .models import Profile
        profile = Profile.objects.create(user=request.user)

    if request.method == "POST":
        uform = UserForm(request.POST, instance=request.user)
        pform = ProfileForm(request.POST, request.FILES, instance=profile)
        if uform.is_valid() and pform.is_valid():
            uform.save()
            pform.save()
            messages.success(request, "บันทึกการแก้ไขโปรไฟล์เรียบร้อยแล้ว", extra_tags="profile")
            return redirect("accounts:profile")
        messages.error(request, "กรุณาตรวจสอบข้อมูลที่กรอก", extra_tags="profile")
    else:
        uform = UserForm(instance=request.user)
        pform = ProfileForm(instance=profile)

    return render(request, "Authen/profile_edit.html", {"uform": uform, "pform": pform})


@login_required
def profile_delete(request):
    if request.method == "POST":
        user_obj = request.user
        username = user_obj.username
        logout(request)          # ออกจากระบบก่อน
        user_obj.delete()        # แล้วค่อยลบผู้ใช้
        from django.urls import reverse
        return redirect(f"{reverse('accounts:login')}?deleted=1&u={username}")
    return redirect("accounts:profile")

def login_view(request):
    # ดึง next จาก GET/POST แล้ว normalize
    raw_next = request.POST.get('next') or request.GET.get('next')
    if raw_next in (None, '', 'None'):
        raw_next = None

    if request.method == 'POST':
        ident = (request.POST.get('email') or request.POST.get('username') or '').strip()
        password = request.POST.get('password') or ''

        # รองรับล็อกอินด้วยอีเมล โดย map เป็น username ก่อน authenticate
        username_to_auth = ident
        if '@' in ident:
            try:
                user_obj = User.objects.get(email__iexact=ident)
                username_to_auth = user_obj.username
            except User.DoesNotExist:
                pass

        user = authenticate(request, username=username_to_auth, password=password)
        if user is not None:
            login(request, user)
            # อนุญาต redirect เฉพาะภายในโดเมนเดียวกัน
            if raw_next and url_has_allowed_host_and_scheme(raw_next, allowed_hosts={request.get_host()}):
                return redirect(raw_next)
            # ✅ fallback ไปหน้า list สถานที่ (ใช้ path ตรง)
            return redirect('/home/')

        # ล็อกอินไม่ผ่าน
        return render(request, 'Authen/login.html', {
            'next': raw_next,
            'errors': ['อีเมล/ชื่อผู้ใช้ หรือรหัสผ่านไม่ถูกต้อง'],
            'email': ident,
        })

    # GET -> แสดงฟอร์ม login
    return render(request, 'Authen/login.html', {'next': raw_next})


def register_view(request):
    if request.method == 'POST':
        first_name = (request.POST.get('first_name') or '').strip()
        last_name  = (request.POST.get('last_name') or '').strip()
        email      = (request.POST.get('email') or '').strip().lower()
        pw1        = request.POST.get('password1') or ''
        pw2        = request.POST.get('password2') or ''

        errors = []
        if not email:
            errors.append('กรอกอีเมล')
        if not pw1 or not pw2:
            errors.append('กรอกรหัสผ่านทั้งสองช่อง')
        if pw1 and pw2 and pw1 != pw2:
            errors.append('รหัสผ่านไม่ตรงกัน')
        if email and User.objects.filter(email__iexact=email).exists():
            errors.append('อีเมลนี้ถูกใช้แล้ว')

        # สร้าง username อัตโนมัติจากอีเมล (ส่วนก่อน @)
        username = ''
        if email:
            base = email.split('@')[0]
            username = base or ''
            if username:
                candidate = username
                i = 1
                while User.objects.filter(username=candidate).exists():
                    i += 1
                    candidate = f"{username}{i}"
                username = candidate
            else:
                errors.append('ไม่สามารถสร้างชื่อผู้ใช้จากอีเมลได้')

        if errors:
            return render(request, 'Authen/register.html', {'errors': errors})

        User.objects.create_user(
            username=username,
            email=email,
            password=pw1,
            first_name=first_name,
            last_name=last_name
        )

        messages.success(request, 'สมัครสมาชิกสำเร็จ กรุณาเข้าสู่ระบบ', extra_tags='auth')
        return redirect('accounts:login')

    return render(request, 'Authen/register.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('accounts:login')
