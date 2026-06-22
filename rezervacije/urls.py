from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("registracija/", views.register_view, name="register"),
    path("prijava/", views.login_view, name="login"),
    path("odjava/", views.logout_view, name="logout"),
    path("nova-rezervacija/", views.create_reservation, name="create_reservation"),
    path("moje-rezervacije/", views.my_reservations, name="my_reservations"),
    path("otkazi-rezervaciju/<int:reservation_id>/", views.cancel_reservation, name="cancel_reservation"),
    path("promijeni-rezervaciju/<int:reservation_id>/", views.edit_reservation, name="edit_reservation"),
    path("restoran-admin/", views.admin_dashboard, name="admin_dashboard"),
    path("restoran-admin/uredi-pocetnu/", views.edit_homepage_content, name="edit_homepage_content"),
    path("restoran-admin/rezervacije/", views.admin_reservations, name="admin_reservations"),
    path("restoran-admin/stolovi/", views.admin_tables, name="admin_tables"),
    path("restoran-admin/stolovi/dodaj/", views.add_table, name="add_table"),
    path("restoran-admin/stolovi/<int:table_id>/uredi/", views.edit_table, name="edit_table"),
    path("restoran-admin/stolovi/<int:table_id>/deaktiviraj/", views.deactivate_table, name="deactivate_table"),
    path("restoran-admin/rezervacije/<int:reservation_id>/stolovi/", views.assign_tables, name="assign_tables"),
    path("restoran-admin/rezervacije/<int:reservation_id>/<str:new_status>/", views.change_reservation_status, name="change_reservation_status"),
    path("restoran-admin/dijelovi/", views.admin_sections, name="admin_sections"),
    path("restoran-admin/dijelovi/dodaj/", views.add_section, name="add_section"),
    path("restoran-admin/dijelovi/<int:section_id>/uredi/", views.edit_section, name="edit_section"),       
]