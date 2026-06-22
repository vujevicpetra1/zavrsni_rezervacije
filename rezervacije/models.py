from django.db import models
from django.contrib.auth.models import User

class HomePageContent(models.Model):
    restaurant_name = models.CharField(max_length=100)

    hero_title = models.CharField(max_length=200)
    hero_description = models.TextField()

    preview_title = models.CharField(max_length=100, default="Online rezervacije")
    preview_people_text = models.CharField(max_length=50, default="2 - 10")
    preview_datetime_text = models.CharField(max_length=100, default="Po izboru gosta")
    preview_section_text = models.CharField(max_length=100, default="Terasa / unutarnji dio")
    preview_reservation_text = models.CharField(max_length=100, default="Nakon prijave")

    card1_title = models.CharField(max_length=100)
    card1_description = models.TextField()

    card2_title = models.CharField(max_length=100)
    card2_description = models.TextField()

    card3_title = models.CharField(max_length=100)
    card3_description = models.TextField()

    def __str__(self):
        return self.restaurant_name

class RestaurantSection(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class RestaurantTable(models.Model):
    table_number = models.PositiveIntegerField(unique=True)
    capacity = models.PositiveIntegerField()
    section = models.ForeignKey(RestaurantSection, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Stol {self.table_number}"


class ReservationStatus(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = "Status rezervacije"
        verbose_name_plural = "Statusi rezervacija"

    def __str__(self):
        return self.name


class Reservation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    section = models.ForeignKey(RestaurantSection, on_delete=models.CASCADE)

    date = models.DateField()
    time = models.TimeField()

    number_of_people = models.PositiveIntegerField()

    status = models.ForeignKey(
        ReservationStatus,
        on_delete=models.CASCADE
    )

    note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.date} {self.time}"


class ReservationTable(models.Model):
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE
    )

    table = models.ForeignKey(
        RestaurantTable,
        on_delete=models.CASCADE
    )

    class Meta:
        unique_together = ('reservation', 'table')

    def __str__(self):
        return f"{self.reservation} - {self.table}"