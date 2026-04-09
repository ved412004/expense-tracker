from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import Expense
from django.db.models import Sum

# Create your views here.
def signup_view(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    form = AuthenticationForm(data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user())
        return redirect('dashboard')
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-created_at')

    # Pie chart data
    category_data = (
        Expense.objects.filter(user=request.user)
        .values('category')
        .annotate(total=Sum('amount'))
    )

    return render(request, 'dashboard.html', {
        'expenses': expenses,
        'category_data': list(category_data)
    })

@login_required
def add_expense(request):
    if request.method == 'POST':
        Expense.objects.create(
            user=request.user,
            category=request.POST['category'],
            amount=request.POST['amount'],
            comments=request.POST.get('comments', '')
        )
        return redirect('dashboard')
    return render(request, 'add_expense.html')

@login_required
def edit_expense(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)

    if request.method == 'POST':
        expense.category = request.POST['category']
        expense.amount = request.POST['amount']
        expense.comments = request.POST.get('comments', '')
        expense.save()
        return redirect('dashboard')

    return render(request, 'edit_expense.html', {'expense': expense})

@login_required
def delete_expense(request, id):
    expense = get_object_or_404(Expense, id=id, user=request.user)
    expense.delete()
    return redirect('dashboard')