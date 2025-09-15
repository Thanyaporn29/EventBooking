# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

def login_view(request):
    # รองรับ next (ถ้าถูกบังคับให้ล็อกอินจากหน้าอื่น)
    next_url = request.GET.get('next') or request.POST.get('next') or 'home'

    if request.method == 'POST':
        ident = (request.POST.get('email') or request.POST.get('username') or '').strip()
        password = request.POST.get('password') or ''

        username_to_auth = ident
        # ถ้ากรอกอีเมล ให้ map เป็น username ก่อน authenticate
        if '@' in ident:
            try:
                user_obj = User.objects.get(email__iexact=ident)
                username_to_auth = user_obj.username
            except User.DoesNotExist:
                pass

        user = authenticate(request, username=username_to_auth, password=password)
        if user is not None:
            login(request, user)
            return redirect(next_url)

        # ส่ง error กลับหน้า login
        return render(request, 'Authen/login.html', {
            'next': next_url,
            'errors': ['อีเมล/ชื่อผู้ใช้ หรือรหัสผ่านไม่ถูกต้อง'],
            # ถ้าไม่อยากให้ขึ้นค่าเดิมที่ช่อง login ด้วย ให้คอมเมนต์บรรทัดด้านล่างนี้
            'email': ident,
        })

    # GET แสดงฟอร์ม
    return render(request, 'Authen/login.html', {'next': next_url})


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
            # ไม่ส่งค่าที่กรอกกลับไป — ช่องจะว่างเสมอ (กัน auto-fill จำค่าชุดก่อนหน้า)
            return render(request, 'Authen/register.html', {'errors': errors})

        user = User.objects.create_user(
            username=username,
            email=email,
            password=pw1,
            first_name=first_name,
            last_name=last_name
        )

        messages.success(request, 'สมัครสมาชิกสำเร็จ กรุณาเข้าสู่ระบบ')
        return redirect('accounts:login')

    # GET แสดงฟอร์มสมัคร (ว่างเปล่า)
    return render(request, 'Authen/register.html')


def logout_view(request):
    logout(request)
    return redirect('accounts:login')
