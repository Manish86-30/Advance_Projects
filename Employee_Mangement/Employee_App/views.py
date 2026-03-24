from django.shortcuts import redirect, render
from django.http import HttpResponse
from .models import Department, Position, Employee
from .forms import DepartmentForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
import json
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Employee, Department, Position



employees = [
    {
        'code':1,
        'name':"John D Smith",
        'contact':'09123456789',
        'address':'Sample Address only'
    },{
        'code':2,
        'name':"Claire C Blake",
        'contact':'09456123789',
        'address':'Sample Address2 only'
    }

]

from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse


def login_user(request):

    # Show login page
    if request.method == "GET":
        return render(request, "app/login.html")

    # Handle AJAX login
    resp = {"status": "failed", "msg": ""}

    username = request.POST.get("username")
    password = request.POST.get("password")

    # Validate input
    if not username or not password:
        resp["msg"] = "Username and password are required"
        return JsonResponse(resp)

    user = authenticate(request, username=username, password=password)

    if user is not None:
        if user.is_active:
            login(request, user)
            resp["status"] = "success"
        else:
            resp["msg"] = "Account is disabled"
    else:
        resp["msg"] = "Incorrect username or password"

    return JsonResponse(resp)


def signup_user(request):
    if request.method == "POST":
        first_name = request.POST.get("First_Name", "").strip()
        last_name = request.POST.get("Last_Name", "").strip()
        email = request.POST.get("Email", "").strip().lower()
        username = request.POST.get("username", "").strip().lower()
        password = request.POST.get("Password", "").strip()

        # Validate required fields
        if not (first_name and last_name and email and username and password):
            return JsonResponse({"status": "failed", "msg": "All fields are required"})

        if User.objects.filter(username=username).exists():
            return JsonResponse({"status": "failed", "msg": "Username already exists"})

        if User.objects.filter(email=email).exists():
            return JsonResponse({"status": "failed", "msg": "Email already exists"})

        # Create user properly
        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        return JsonResponse({"status": "success"})

    # GET request → render signup page
    return render(request, 'app/signup.html')


#Logout
@login_required
def logout_user(request):
    if request.method == "POST":
        logout(request)
        return redirect('login-page')


# Create your views here.
@login_required
def home(request):
    context = {
        'total_department': Department.objects.count(),
        'total_position': Position.objects.count(),
        'total_employee': Employee.objects.count(),
        'employees': Employee.objects.all()[:10],  # Limit to 10 for homepage
    }
    return render(request, 'app/home.html', context)



@login_required
def about(request):
    context = {
        'page_title':'About',
    }
    return render(request, 'app/about.html',context)


@login_required
def departments(request):
    context = {
        'departments': Department.objects.all()
    }
    return render(request, "app/departments.html", context)


@login_required
def manage_departments(request):
    context = {}

    if request.GET.get('id'):
        context['department'] = Department.objects.get(
            id=request.GET.get('id')
        )

    return render(request, "app/manage_department.html", context)


@login_required
def save_department(request):
    data =  request.POST
    resp = {'status':'failed'}
    try:
        if (data['id']).isnumeric() and int(data['id']) > 0 :
            save_department = Department.objects.filter(id = data['id']).update(name=data['name'], description = data['description'],status = data['status'])
        else:
            save_department = Department(name=data['name'], description = data['description'],status = data['status'])
            save_department.save()
        resp['status'] = 'success'
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


@login_required
def delete_department(request):
    if request.method == 'POST':
        dept_id = request.POST.get('id')
        department = get_object_or_404(Department, pk=dept_id)
        department.delete()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})


# Positions
@login_required
def positions(request):
    position_list = Position.objects.all()
    context = {
        'page_title':'Positions',
        'positions':position_list,
    }
    return render(request, 'app/positions.html',context)


@login_required
def manage_positions(request):
    position = {}
    if request.method == 'GET':
        data =  request.GET
        id = ''
        if 'id' in data:
            id= data['id']
        if id.isnumeric() and int(id) > 0:
            position = Position.objects.filter(id=id).first()
    
    context = {
        'position' : position
    }
    return render(request, 'app/manage_position.html',context)


@login_required
def save_position(request):
    data =  request.POST
    resp = {'status':'failed'}
    try:
        if (data['id']).isnumeric() and int(data['id']) > 0 :
            save_position = Position.objects.filter(id = data['id']).update(name=data['name'], description = data['description'],status = data['status'])
        else:
            save_position = Position(name=data['name'], description = data['description'],status = data['status'])
            save_position.save()
        resp['status'] = 'success'
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


@login_required
def delete_position(request):
    data =  request.POST
    resp = {'status':''}
    try:
        Position.objects.filter(id = data['id']).delete()
        resp['status'] = 'success'
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


def employees(request):
    employee_list = Employee.objects.all()
    context = {
        'page_title':'Employees',
        'employees': employee_list,
    }
    return render(request, 'app/employees.html', context)


@login_required
def manage_employees(request):
    departments = Department.objects.filter(status=1)
    positions = Position.objects.filter(status=1)
    employee = None

    if request.method == 'GET':
        emp_id = request.GET.get('id')
        if emp_id and emp_id.isnumeric() and int(emp_id) > 0:
            employee = Employee.objects.filter(id=emp_id).first()

    context = {
        'employee': employee,
        'departments': departments,
        'positions': positions,
    }
    return render(request, 'app/manage_employee.html', context)


@login_required
def save_employee(request):
    if request.method == "POST":
        data = request.POST
        emp_id = data.get("id")

        # if editing, fetch existing record
        employee = Employee.objects.filter(pk=emp_id).first() if emp_id else Employee()

        try:
            department = get_object_or_404(Department, pk=data.get("department_id"))
            position = get_object_or_404(Position, pk=data.get("position_id"))
        except Exception as e:
            return JsonResponse({"status": "failed", "msg": "Invalid Department or Position selected."})

        # assign fields
        employee.code = data.get("code")
        employee.firstname = data.get("firstname")
        employee.middlename = data.get("middlename")
        employee.lastname = data.get("lastname")
        employee.gender = data.get("gender")
        employee.dob = data.get("dob")
        employee.email = data.get("email")
        employee.contact = data.get("contact")
        employee.address = data.get("address")
        employee.department = department
        employee.position = position
        employee.date_hired = data.get("date_hired")
        employee.salary = data.get("salary")
        employee.status = data.get("status")

        try:
            employee.save()
            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "failed", "msg": str(e)})
    
    return JsonResponse({"status": "failed", "msg": "Invalid request method."})


@login_required
def delete_employee(request):
    data =  request.POST
    resp = {'status':''}
    try:
        Employee.objects.filter(id = data['id']).delete()
        resp['status'] = 'success'
    except:
        resp['status'] = 'failed'
    return HttpResponse(json.dumps(resp), content_type="application/json")


@login_required
def view_employee(request):
    employee = {}
    departments = Department.objects.filter(status = 1).all() 
    positions = Position.objects.filter(status = 1).all() 
    if request.method == 'GET':
        data =  request.GET
        id = ''
        if 'id' in data:
            id= data['id']
        if id.isnumeric() and int(id) > 0:
            employee = Employee.objects.filter(id=id).first()
    context = {
        'employee' : employee,
        'departments' : departments,
        'positions' : positions
    }
    return render(request, 'app/view_employee.html',context)