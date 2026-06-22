from django.contrib import admin
from .models import HomePageContent, RestaurantSection, RestaurantTable, ReservationStatus, Reservation, ReservationTable

admin.site.register(HomePageContent)
admin.site.register(RestaurantSection)
admin.site.register(RestaurantTable)
admin.site.register(ReservationStatus)
admin.site.register(Reservation)
admin.site.register(ReservationTable)
