from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import logout, authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Reservation, ReservationStatus, RestaurantSection, RestaurantTable, ReservationTable, HomePageContent
from django.core.exceptions import PermissionDenied
from datetime import date as today_date

def home(request):
    homepage = HomePageContent.objects.first()

    if homepage is None:
        homepage = HomePageContent.objects.create(
            restaurant_name="Restoran Blue",
            hero_title="Dobrodošli u Restoran Blue",
            hero_description="Registrirajte se ili se prijavite kako biste mogli rezervirati stol, pratiti status svojih rezervacija i upravljati svojim terminima putem korisničkog profila.",
            card1_title="1. Registrirajte se",
            card1_description="Korisnik prvo kreira račun kako bi mogao izrađivati i pratiti vlastite rezervacije.",
            card2_title="2. Rezervirajte stol",
            card2_description="Nakon prijave odabire se datum, vrijeme, broj osoba i željeni dio restorana.",
            card3_title="3. Pratite status",
            card3_description="U korisničkom profilu moguće je pregledati status rezervacije i po potrebi otkazati rezervaciju."
        )

    return render(request, "home.html", {
        "homepage": homepage
    })

def register_view(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Lozinke se ne podudaraju.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Račun s ovom email adresom već postoji.")
            return redirect("register")

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        user.save()
        messages.success(request, "Registracija je uspješna. Sada se možete prijaviti.")
        return redirect("login")

    return render(request, "register.html")

def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Uspješno ste prijavljeni.")
            return redirect("home")
        else:
            messages.error(request, "Email ili lozinka nisu ispravni.")
            return redirect("login")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def create_reservation(request):
    sections = RestaurantSection.objects.all()

    if request.method == "POST":
        date = request.POST.get("date")

        if date < str(today_date.today()):
            messages.error(request, "Nije moguće napraviti rezervaciju za prošli datum.")
            return redirect("create_reservation")
        time = request.POST.get("time")
        number_of_people = request.POST.get("number_of_people")
        section_id = request.POST.get("section")
        note = request.POST.get("note")

        if int(number_of_people) < 2 or int(number_of_people) > 10:
            messages.error(request, "Broj osoba mora biti između 2 i 10.")
            return redirect("create_reservation")

        status = ReservationStatus.objects.get(name="Na čekanju")
        section = RestaurantSection.objects.get(id=section_id)

        Reservation.objects.create(
            user=request.user,
            section=section,
            date=date,
            time=time,
            number_of_people=number_of_people,
            status=status,
            note=note
        )

        messages.success(request, "Rezervacija je uspješno poslana.")
        return redirect("my_reservations")

    return render(request, "create_reservation.html", {
        "sections": sections
    })


@login_required
def my_reservations(request):
    reservations = Reservation.objects.filter(user=request.user).order_by("-date", "-time")

    return render(request, "my_reservations.html", {
        "reservations": reservations
    })


@login_required
def cancel_reservation(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id, user=request.user)
    canceled_status = ReservationStatus.objects.get(name="Otkazano")
    reservation.status = canceled_status
    reservation.save()

    messages.success(request, "Rezervacija je uspješno otkazana.")
    return redirect("my_reservations")

@login_required
def edit_reservation(request, reservation_id):
    reservation = Reservation.objects.filter(id=reservation_id, user=request.user).first()

    if reservation is None:
        messages.error(request, "Nemate dopuštenje za pristup toj rezervaciji.")
        return redirect("my_reservations")

    sections = RestaurantSection.objects.all()

    if reservation.status.name == "Otkazano":
        messages.error(request, "Otkazanu rezervaciju nije moguće mijenjati.")
        return redirect("my_reservations")

    if request.method == "POST":
        reservation.date = request.POST.get("date")
        reservation.time = request.POST.get("time")
        reservation.number_of_people = request.POST.get("number_of_people")
        reservation.section = RestaurantSection.objects.get(id=request.POST.get("section"))
        reservation.note = request.POST.get("note")
        reservation.save()

        messages.success(request, "Rezervacija je uspješno promijenjena.")
        return redirect("my_reservations")

    return render(request, "edit_reservation.html", {
        "reservation": reservation,
        "sections": sections
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    reservations_count = Reservation.objects.count()
    pending_count = Reservation.objects.filter(status__name="Na čekanju").count()
    confirmed_count = Reservation.objects.filter(status__name="Potvrđeno").count()
    canceled_count = Reservation.objects.filter(status__name="Otkazano").count()

    recent_reservations = Reservation.objects.all().order_by("-date", "-time")[:5]

    return render(request, "admin_dashboard.html", {
        "reservations_count": reservations_count,
        "pending_count": pending_count,
        "confirmed_count": confirmed_count,
        "canceled_count": canceled_count,
        "recent_reservations": recent_reservations,
    })

@login_required
def edit_homepage_content(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    homepage = HomePageContent.objects.first()

    if request.method == "POST":
        homepage.restaurant_name = request.POST.get("restaurant_name")
        homepage.hero_title = request.POST.get("hero_title")
        homepage.hero_description = request.POST.get("hero_description")

        homepage.preview_title = request.POST.get("preview_title")
        homepage.preview_people_text = request.POST.get("preview_people_text")
        homepage.preview_datetime_text = request.POST.get("preview_datetime_text")
        homepage.preview_section_text = request.POST.get("preview_section_text")
        homepage.preview_reservation_text = request.POST.get("preview_reservation_text")

        homepage.card1_title = request.POST.get("card1_title")
        homepage.card1_description = request.POST.get("card1_description")

        homepage.card2_title = request.POST.get("card2_title")
        homepage.card2_description = request.POST.get("card2_description")

        homepage.card3_title = request.POST.get("card3_title")
        homepage.card3_description = request.POST.get("card3_description")

        homepage.save()

        messages.success(request, "Sadržaj početne stranice je uspješno spremljen.")
        return redirect("edit_homepage_content")

    return render(request, "edit_homepage_content.html", {
        "homepage": homepage
    })


@login_required
def admin_reservations(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    reservations = Reservation.objects.all().order_by("-date", "-time")
    statuses = ReservationStatus.objects.all()

    selected_status = request.GET.get("status")
    selected_date = request.GET.get("date")

    if selected_status:
        reservations = reservations.filter(status_id=selected_status)

    if selected_date:
        reservations = reservations.filter(date=selected_date)

    return render(request, "admin_reservations.html", {
        "reservations": reservations,
        "statuses": statuses,
        "selected_status": selected_status,
        "selected_date": selected_date,
    })


@login_required
def change_reservation_status(request, reservation_id, new_status):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    reservation = Reservation.objects.filter(id=reservation_id).first()

    if reservation is None:
        messages.error(request, "Rezervacija ne postoji.")
        return redirect("admin_reservations")

    status = ReservationStatus.objects.filter(name=new_status).first()

    if status is None:
        messages.error(request, "Status ne postoji.")
        return redirect("admin_reservations")

    reservation.status = status
    reservation.save()

    messages.success(request, "Status rezervacije je uspješno promijenjen.")
    return redirect("admin_reservations")

@login_required
def admin_tables(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    tables = RestaurantTable.objects.all().order_by("table_number")

    return render(request, "admin_tables.html", {
        "tables": tables
    })


@login_required
def add_table(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    sections = RestaurantSection.objects.all()

    if request.method == "POST":
        table_number = request.POST.get("table_number")
        capacity = request.POST.get("capacity")
        section_id = request.POST.get("section")
        is_active = request.POST.get("is_active") == "on"

        if RestaurantTable.objects.filter(table_number=table_number).exists():
            messages.error(request, "Stol s tim brojem već postoji.")
            return redirect("add_table")

        section = RestaurantSection.objects.get(id=section_id)

        RestaurantTable.objects.create(
            table_number=table_number,
            capacity=capacity,
            section=section,
            is_active=is_active
        )

        messages.success(request, "Stol je uspješno dodan.")
        return redirect("admin_tables")

    return render(request, "add_table.html", {
        "sections": sections
    })

@login_required
def edit_table(request, table_id):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    table = RestaurantTable.objects.filter(id=table_id).first()
    if table is None:
        messages.error(request, "Stol ne postoji.")
        return redirect("admin_tables")

    sections = RestaurantSection.objects.all()

    if request.method == "POST":
        table.table_number = request.POST.get("table_number")
        table.capacity = request.POST.get("capacity")
        table.section = RestaurantSection.objects.get(id=request.POST.get("section"))
        table.is_active = request.POST.get("is_active") == "on"
        table.save()

        messages.success(request, "Podaci o stolu su uspješno promijenjeni.")
        return redirect("admin_tables")

    return render(request, "edit_table.html", {
        "table": table,
        "sections": sections
    })


@login_required
def deactivate_table(request, table_id):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    table = RestaurantTable.objects.filter(id=table_id).first()
    if table is None:
        messages.error(request, "Stol ne postoji.")
        return redirect("admin_tables")

    table.is_active = False
    table.save()

    messages.success(request, "Stol je deaktiviran.")
    return redirect("admin_tables")

@login_required
def assign_tables(request, reservation_id):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    reservation = Reservation.objects.filter(id=reservation_id).first()

    if reservation is None:
        messages.error(request, "Rezervacija ne postoji.")
        return redirect("admin_reservations")

    busy_table_ids = ReservationTable.objects.filter(
        reservation__date=reservation.date,
        reservation__time=reservation.time
    ).exclude(
        reservation=reservation
    ).exclude(
        reservation__status__name__in=["Otkazano", "Odbijeno"]
    ).values_list("table_id", flat=True)

    tables = RestaurantTable.objects.filter(
        section=reservation.section,
        is_active=True
    ).exclude(
        id__in=busy_table_ids
    ).order_by("table_number")

    selected_table_ids = ReservationTable.objects.filter(
        reservation=reservation
    ).values_list("table_id", flat=True)

    if request.method == "POST":
        table_ids = request.POST.getlist("tables")

        ReservationTable.objects.filter(reservation=reservation).delete()

        for table_id in table_ids:
            table = RestaurantTable.objects.get(id=table_id)
            ReservationTable.objects.create(
                reservation=reservation,
                table=table
            )

        messages.success(request, "Stolovi su uspješno dodijeljeni rezervaciji.")
        return redirect("admin_reservations")

    return render(request, "assign_tables.html", {
        "reservation": reservation,
        "tables": tables,
        "selected_table_ids": selected_table_ids
    })

@login_required
def admin_sections(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    sections = RestaurantSection.objects.all().order_by("name")

    return render(request, "admin_sections.html", {
        "sections": sections
    })


@login_required
def add_section(request):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    if request.method == "POST":
        name = request.POST.get("name")

        if RestaurantSection.objects.filter(name=name).exists():
            messages.error(request, "Dio restorana s tim nazivom već postoji.")
            return redirect("add_section")

        RestaurantSection.objects.create(name=name)

        messages.success(request, "Dio restorana je uspješno dodan.")
        return redirect("admin_sections")

    return render(request, "add_section.html")


@login_required
def edit_section(request, section_id):
    if not request.user.is_staff:
        messages.error(request, "Nemate dopuštenje za pristup administratorskom dijelu aplikacije.")
        return redirect("home")

    section = RestaurantSection.objects.filter(id=section_id).first()

    if section is None:
        messages.error(request, "Dio restorana ne postoji.")
        return redirect("admin_sections")

    if request.method == "POST":
        name = request.POST.get("name")

        if RestaurantSection.objects.filter(name=name).exclude(id=section.id).exists():
            messages.error(request, "Dio restorana s tim nazivom već postoji.")
            return redirect("edit_section", section_id=section.id)

        section.name = name
        section.save()

        messages.success(request, "Dio restorana je uspješno promijenjen.")
        return redirect("admin_sections")

    return render(request, "edit_section.html", {
        "section": section
    })