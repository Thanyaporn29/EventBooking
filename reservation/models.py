from django.db import models
from django.conf import settings


class Venue(models.Model):
    CATEGORY_CHOICES = [
        ('stadium', 'สนามกีฬา'),
        ('hall', 'ห้องประชุม'),
        ('auditorium', 'หอประชุม'),
        ('other', 'อื่น ๆ'),
    ]
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    capacity = models.PositiveIntegerField(default=0)
    location = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='venues/', blank=True, null=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name
    

class Booking(models.Model):
    STATUS = [
        ('pending', 'รอตรวจสอบ'),
        ('approved', 'อนุมัติ'),
        ('rejected', 'ปฏิเสธ'),
        ('cancelled', 'ยกเลิก'),
        ('completed', 'เสร็จสิ้น'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='bookings')
    date = models.DateField()
    time_start = models.TimeField()
    time_end = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.venue} @ {self.date} {self.time_start}-{self.time_end} by {self.user}'
