from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from .form import UploadFileForm
from .utils import parse_menu
from .models import WeekMenu, UserChoice
from datetime import datetime, timedelta
import random

def get_current_week_menu():
    return WeekMenu.objects.order_by('-created_at').first()

def is_admin(user):
    return user.is_staff

def home(request):
    week_menu = get_current_week_menu()
    has_chosen = False
    if request.user.is_authenticated and week_menu:
        has_chosen = UserChoice.objects.filter(user=request.user, week_menu=week_menu).exists()
    return render(request, 'product/home.html', {
        'week_menu_exists': bool(week_menu),
        'has_chosen': has_chosen,
        'is_admin': request.user.is_staff,
    })

@login_required
def random_choice(request):
    if request.method != 'POST':    
        return redirect('choose_day')
    
    week_menu = get_current_week_menu()
    if not week_menu:
        return redirect('upload_file')
    
    target_user = request.user
    if request.user.is_staff:
        user_id = request.POST.get('user_id') or request.GET.get('user_id')
        if user_id:
            target_user = get_object_or_404(User, id=user_id)
    
    days_order = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт']
    menu_data = week_menu.menu_data['menu']
    pastries = week_menu.menu_data['pastries']
    
    for day in days_order:
        items = menu_data[day]
        salad = random.choice(items['salads']) if items['salads'] else ''
        soup = random.choice(items['soups']) if items['soups'] else ''
        main = random.choice(items['mains']) if items['mains'] else ''
        side = random.choice(items['sides']) if items['sides'] else ''
        pastry = random.choice(pastries) if pastries else ''
        
        UserChoice.objects.update_or_create(
            user=target_user,
            week_menu=week_menu,
            day=day,
            defaults={
                'salad': salad,
                'soup': soup,
                'main': main,
                'side': side,
                'pastry': pastry
            }
        )
    
    return redirect('summary')

@user_passes_test(is_admin)
def upload_file(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            menu_by_day, pastries = parse_menu(request.FILES['file'])
            today = datetime.now().date()
            start_date = today - timedelta(days=today.weekday())
            week_menu = WeekMenu.objects.create(
                start_date=start_date,
                menu_data={'menu': menu_by_day, 'pastries': pastries}
            )
            request.session['week_menu_id'] = week_menu.id
            return redirect('choose_day')
    else:
        form = UploadFileForm()
    return render(request, 'product/upload.html', {'form': form})

@login_required
def choose_day(request):
    week_menu = get_current_week_menu()
    if not week_menu:
        return redirect('upload_file')

    days_order = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт']
    target_user = request.user
    if request.user.is_staff:
        user_id = request.GET.get('user_id') or request.POST.get('user_id')
        if user_id:
            target_user = get_object_or_404(User, id=user_id)

    existing_choices = UserChoice.objects.filter(user=target_user, week_menu=week_menu)
    if not request.user.is_staff and existing_choices.count() == 5:
        return redirect('summary')

    current_day = None
    for day in days_order:
        if not existing_choices.filter(day=day).exists():
            current_day = day
            break
    if not current_day:
        if request.user.is_staff:
            current_day = 'Пн'
        else:
            return redirect('summary')

    items = week_menu.menu_data['menu'][current_day]
    pastries = week_menu.menu_data['pastries']
    selected_pastry = existing_choices.filter(day=current_day).first().pastry if existing_choices.filter(day=current_day).exists() else None

    all_users = User.objects.all() if request.user.is_staff else []

    if request.method == 'POST':
        selected = {
            'salad': request.POST.get('salad'),
            'soup': request.POST.get('soup'),
            'main': request.POST.get('main'),
            'side': request.POST.get('side'),
        }
        if all(selected.values()):
            pastry = request.POST.get('pastries')
            UserChoice.objects.update_or_create(
                user=target_user,
                week_menu=week_menu,
                day=current_day,
                defaults={
                    'salad': selected['salad'],
                    'soup': selected['soup'],
                    'main': selected['main'],
                    'side': selected['side'],
                    'pastry': pastry
                }
            )
            remaining = [d for d in days_order if d != current_day and not UserChoice.objects.filter(user=target_user, week_menu=week_menu, day=d).exists()]
            if remaining:
                return redirect('choose_day')
            else:
                return redirect('summary')
        else:
            return render(request, 'product/choose_day.html', {
                'day': current_day,
                'items': items,
                'pastries': pastries,
                'selected_pastries': selected_pastry,
                'target_user': target_user,
                'error': 'Пожалуйста, выберите блюдо в каждой категории.',
                'is_admin': request.user.is_staff,
                'all_users': all_users,
                'progress': f'{days_order.index(current_day)+1} / 5',
            })

    return render(request, 'product/choose_day.html', {
        'day': current_day,
        'items': items,
        'pastries': pastries,
        'selected_pastries': selected_pastry,
        'target_user': target_user,
        'progress': f'{days_order.index(current_day)+1} / 5',
        'is_admin': request.user.is_staff,
        'all_users': all_users,
    })

@login_required
def summary(request):
    week_menu = get_current_week_menu()
    if not week_menu:
        return redirect('upload_file')
    choices = UserChoice.objects.filter(user=request.user, week_menu=week_menu)
    if not choices:
        return redirect('choose_day')
    selected_days = {}
    selected_pastries_by_day = {}
    for choice in choices:
        selected_days[choice.day] = {
            'salad': choice.salad,
            'soup': choice.soup,
            'main': choice.main,
            'side': choice.side,
        }
        selected_pastries_by_day[choice.day] = choice.pastry
    return render(request, 'product/summary.html', {
        'selected_days': selected_days,
        'selected_pastries_by_day': selected_pastries_by_day,
    })

@user_passes_test(is_admin)
def admin_summary(request):
    week_menu = get_current_week_menu()
    if not week_menu:
        return render(request, 'product/no_menu.html')
    users = User.objects.all()
    days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт']
    choices = UserChoice.objects.filter(week_menu=week_menu).select_related('user')
    user_choices = {}
    for ch in choices:
        if ch.user:
            user_choices.setdefault(ch.user.id, {})[ch.day] = ch
    return render(request, 'product/admin_summary.html', {
        'users': users,
        'days': days,
        'user_choices': user_choices,
        'week_menu': week_menu,
        'is_admin': True,
    })