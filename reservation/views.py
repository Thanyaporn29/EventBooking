from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .models import Venue, Booking
from django.utils import timezone
from datetime import datetime

@login_required
def venues_list(request):
    # หน้าแสดงรายการสถานที่ + ค้นหา/กรองหมวดหมู่ 
    q = (request.GET.get('q') or '').strip()
    category = (request.GET.get('category') or '').strip()

    venues = Venue.objects.all()
    if q:
        venues = venues.filter(
            Q(name__icontains=q) |
            Q(location__icontains=q) |
            Q(description__icontains=q) |
            Q(capacity__icontains=q)
        )
    if category:
        venues = venues.filter(category=category)

    return render(request, 'reservation/venues_list.html', {
        'venues': venues,
        'q': q,
        'category': category,
    })


@login_required
def venue_detail(request, pk):
    # หน้ารายละเอียดสถานที่ + รอบที่ถูกจองล่าสุด (บังคับล็อกอินก่อน)
    venue = get_object_or_404(Venue, pk=pk)
    upcoming = (
        Booking.objects
        .filter(venue=venue)
        .order_by('date', 'time_start')[:20]
    )
    return render(request, 'reservation/venue_detail.html', {
        'venue': venue,
        'upcoming': upcoming,
    })


@login_required
def booking_create(request, pk):
    # ฟอร์มจองสถานที่ + กันเวลาชน + เด้งไปหน้าการจองของฉันเมื่อสำเร็จ
    venue = get_object_or_404(Venue, pk=pk)

    if request.method == 'POST':
        date = request.POST.get('date')
        time_start = request.POST.get('time_start')
        time_end = request.POST.get('time_end')

        # ตรวจข้อมูลที่กรอก
        if not (date and time_start and time_end):
            messages.error(request, 'กรุณากรอกวันที่และเวลาให้ครบ', extra_tags='booking')
            return render(request, 'reservation/booking_form.html', {'venue': venue})

        # ตรวจลำดับเวลา
        if time_end <= time_start:
            messages.error(request, 'เวลาสิ้นสุดต้องมากกว่าเวลาเริ่ม', extra_tags='booking')
            return render(request, 'reservation/booking_form.html', {'venue': venue})

        # กันเวลาชน: (start < existing_end) & (end > existing_start)
        conflict = Booking.objects.filter(
            venue=venue,
            date=date,
            time_start__lt=time_end,
            time_end__gt=time_start,
        ).exists()

        if conflict:
            messages.error(request, 'ช่วงเวลานี้ถูกจองแล้ว', extra_tags='booking')
        else:
            Booking.objects.create(
                user=request.user,
                venue=venue,
                date=date,
                time_start=time_start,
                time_end=time_end,
                status='pending',
            )
            messages.success(request, 'ส่งคำขอจองแล้ว', extra_tags='booking')
            return redirect('reservation:my_bookings')   # ✅ แก้ตรงนี้

    return render(request, 'reservation/booking_form.html', {'venue': venue})


@login_required
def booking_edit(request, pk):
    # ผู้ใช้แก้ไขการจองของตัวเอง
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    venue = booking.venue

    # กันไม่ให้แก้ไขถ้าเลยเวลาเริ่มแล้ว
    start_dt = datetime.combine(booking.date, booking.time_start)
    if timezone.is_naive(start_dt):
        start_dt = timezone.make_aware(start_dt, timezone.get_current_timezone())
    if start_dt <= timezone.now():
        messages.error(request, 'ไม่สามารถแก้ไขการจองที่เริ่มไปแล้ว', extra_tags='booking')
        return redirect('reservation:my_bookings')      # ✅ แก้ตรงนี้

    if request.method == 'POST':
        date = request.POST.get('date')
        time_start = request.POST.get('time_start')
        time_end = request.POST.get('time_end')

        # ตรวจข้อมูลเบื้องต้น
        if not (date and time_start and time_end):
            messages.error(request, 'กรุณากรอกวันที่และเวลาให้ครบ', extra_tags='booking')
            return render(request, 'reservation/booking_edit.html', {'booking': booking, 'venue': venue})

        if time_end <= time_start:
            messages.error(request, 'เวลาสิ้นสุดต้องมากกว่าเวลาเริ่ม', extra_tags='booking')
            return render(request, 'reservation/booking_edit.html', {'booking': booking, 'venue': venue})

        # กันเวลาชน (ยกเว้น booking ตัวเอง)
        conflict = Booking.objects.filter(
            venue=venue,
            date=date,
            time_start__lt=time_end,
            time_end__gt=time_start,
        ).exclude(pk=booking.pk).exists()

        if conflict:
            messages.error(request, 'ช่วงเวลานี้ถูกจองแล้ว', extra_tags='booking')
        else:
            booking.date = date
            booking.time_start = time_start
            booking.time_end = time_end
            booking.status = 'pending'  # รีเซ็ตสถานะกลับไปตรวจสอบใหม่
            booking.save(update_fields=['date', 'time_start', 'time_end', 'status'])
            messages.success(request, 'แก้ไขการจองเรียบร้อยแล้ว', extra_tags='booking')
            return redirect('reservation:my_bookings')  # ✅ แก้ตรงนี้

    return render(request, 'reservation/booking_edit.html', {'booking': booking, 'venue': venue})


@login_required
def my_bookings(request):
    # แสดงรายการจองของผู้ใช้
    bookings = (
        Booking.objects
        .filter(user=request.user)
        .select_related('venue')
        .order_by('-date', 'time_start')
    )
    return render(request, 'reservation/my_bookings.html', {'bookings': bookings})


@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)

    if request.method != 'POST':
        messages.error(request, 'วิธีการเรียกไม่ถูกต้อง', extra_tags='booking')
        return redirect('reservation:my_bookings')      # ✅ แก้ตรงนี้

    # กันไม่ให้ยกเลิกถ้าเลยเวลาเริ่มแล้ว
    start_dt = datetime.combine(booking.date, booking.time_start)
    if timezone.is_naive(start_dt):
        start_dt = timezone.make_aware(start_dt, timezone.get_current_timezone())

    if start_dt <= timezone.now():
        messages.error(request, 'ไม่สามารถยกเลิกการจองที่เริ่มไปแล้ว', extra_tags='booking')
        return redirect('reservation:my_bookings')      # ✅ แก้ตรงนี้

    if booking.status == 'cancelled':
        messages.info(request, 'รายการนี้ถูกยกเลิกไปแล้ว', extra_tags='booking')
        return redirect('reservation:my_bookings')      # ✅ แก้ตรงนี้

    booking.status = 'cancelled'
    booking.save(update_fields=['status'])
    messages.success(request, 'ยกเลิกการจองเรียบร้อยแล้ว', extra_tags='booking')
    return redirect('reservation:my_bookings')          # ✅ แก้ตรงนี้
