from mailbox import Message
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.conf import settings
from .models import Contract, Payment, Profile, Proposal, Timeline, User,Job,Skill,Category,Message, UserSkill
from django.contrib.auth import authenticate, login
from .forms import TimelineForm
import json
from django.http import HttpResponse, JsonResponse
import razorpay
from datetime import date, timedelta


# Create your views here.
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
import random

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils.html import strip_tags
def send_html_email(request,email,username,otp):
    subject = "HTML Email from Django"
    html_content = render_to_string('email_template.html', {
        'username': username,
        'otp': otp
    })
    text_content = strip_tags(html_content)  # Fallback for email clients that don’t support HTML

    email = EmailMessage(
        subject,
        text_content,
        'anfasmuhammed936@gmail.com',
        [email]
    )
    email.content_subtype = "html"  # Main content is now text/html
    email.send()
    
    return HttpResponse("HTML email sent successfully!")


def generate_otp(request,email,username):
   otp = str(random.randint(100000, 999999))  
   request.session['otp'] = otp               
   request.session.set_expiry(60)
   send_html_email(request,email,username,otp)
   return otp

# utils.py
def verify_otp(request, entered_otp: str) -> bool:
    print("verify_otp1")
    session_otp = request.session.get("otp")
    print("session_otp",session_otp,entered_otp)

    if session_otp is None:
        print("verify_otp2")
        return False
    
    if entered_otp == session_otp:
        print("verify_otp3")
        del request.session["otp"]
        return True
    
    return False

def login(request) :
    return render(request,'login.html')


def logout_view(request):
    # Clear all session data
    messages.success(request, "logout sucessfull")

    request.session.flush()
    
    # Optional: redirect to login page
    return redirect('/login/')


def signup(requset) :
    role = requset.GET.get("role")   # returns "freelancer"
    print("Selected role:", role)
    return render(requset,'signup.html',{"role": role})


def admin_login(request):
    return render(request,'admin_login.html')

def register(request):
    role = request.POST.get("role") 
    print("role",role)
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        phone = request.POST.get('phno')

        print(username,email,password,confirm)
        user = User(
            username=username,
            email=email,
            phone_number=phone,
            password=password,  # ⚠️ should be hashed in real apps
            is_verified=False,
            user_type=role

        )

        user.save()

        otp=generate_otp(request,email,username)
        print("otpp",otp)
        return render(request,'otp.html')
    else :
       return redirect('login')


def verify_otp_view(request):
    if request.method == "POST":
        otp_digits = request.POST.getlist("otp")  # list of 6 digits
        entered_otp = "".join(otp_digits)

        if verify_otp(request, entered_otp):
            # messages.success(request, "OTP verified successfully!")
            return redirect("login")   # or dashboard
        else:
            # messages.error(request, "Invalid or expired OTP!")
            print("errorrrrrrrrrrrrr")

    return render(request, "otp.html")


def home(request):
    return render(request, "home.html")



def login_action(request) :
    if request.method=="POST" :
         email = request.POST.get('email')
         password = request.POST.get('password')

        #  emails = User.objects.values_list('email', flat=True).get(email=email)
        #  passw = User.objects.values_list('email', flat=True).get(password=password)
        #  obj1 = User.objects.get(email=email, password=password)
         user = User.objects.get(email=email)


         print("users",user.email,user.password,user.id)

         request.session['user_id'] =user.id


         if email==user.email and password==user.password :
            # messages.success(request, f"Welcome back, {user.username} 🎉")
            messages.success(request, "login sucessfull")

            if user.user_type=="client" :

               return redirect('client_dashboard')
            else :
                return redirect('freelancer_dashboard')
         else :
             messages.error(request, "Invalid password or email")
             return render(request, "login.html")


def options(request):
    return render(request,'choose.html')



# def find_work(request):
#     return render(request,'findwork.html')


# def client_dashboard(request):
#     jobs = Job.objects.all().order_by('-created_at')  # newest first

#     # ✅ Add pagination (5 jobs per page)
#     paginator = Paginator(jobs, 3)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     context = {
#         'page_obj': page_obj,   # Pass paginated data
#         'jobs': page_obj.object_list,  # Still keep 'jobs' for loop compatibility
#     }
#     return render(request, 'client_dashboard.html', context)


def client_dashboard(request):
    user_id = request.session.get("user_id")

    # ✅ Only show jobs created by this client
    jobs = Job.objects.filter(client_id=user_id).order_by('-created_at')

    # ✅ Pagination (3 jobs per page)
    paginator = Paginator(jobs, 3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'jobs': page_obj.object_list,
    }
    return render(request, 'client_dashboard.html', context)


def freelancer_dashboard(request):
    jobs = Job.objects.all().order_by('-created_at')  # newest first
    
    # ✅ Pagination setup
    paginator = Paginator(jobs, 5)  # show 5 jobs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'jobs': page_obj,   # jobs now holds paginated data
        'page_obj': page_obj
    }
    return render(request, 'freelancer_dashboard.html', context)


def freelancer_profile(request):
    # 1️⃣ Get the logged-in user
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)

    # 2️⃣ Get the existing profile
    profile = get_object_or_404(Profile, user=user)

    # 3️⃣ Fetch all skills from UserSkill table using profile_id
    skills = UserSkill.objects.filter(profile=profile)

    print(skills)

    # 4️⃣ Prepare context for template
    context = {
        "user": user,
        "profile": profile,
        "skills": skills,
    }

    return render(request, 'freelancer_profile.html', context)

def freelancer_profileaction(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    profile, created = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        full_name = request.POST.get("full_name")
        title = request.POST.get("title")
        about = request.POST.get("about")
        skills_input = request.POST.get("skills")  # e.g., "Python, Django, React"
        photo = request.FILES.get("photo")

        # Update profile fields
        profile.full_name = full_name
        profile.title = title
        profile.about = about
        if photo:
            profile.photo = photo
        profile.save()

        # Handle skills without duplicates for the same profile
        if skills_input:
            skill_names = [s.strip() for s in skills_input.split(",") if s.strip()]
            for name in skill_names:
                # Check if skill already exists for this profile
                if not UserSkill.objects.filter(profile=profile, name=name).exists():
                    UserSkill.objects.create(profile=profile, name=name)

        # Optional: Update username
        if full_name:
            user.username = full_name
            user.save()

        return redirect("freelancer_profile")

    # Prepare skills for display
    skills = UserSkill.objects.filter(profile=profile)
    context = {
        "user": user,
        "profile": profile,
        "skills": skills,  # queryset of UserSkill for this profile
    }
    return render(request, "freelancer_profile.html", context)



def post_job(request):
    # Fetch all categories from the database
    categories = Category.objects.all()
    
    # Pass categories to the template
    return render(request, 'postjob.html', {'categories': categories})


def postJob_action(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        category = request.POST.get('category')
        skill_values = request.POST.getlist('skills')  # e.g., ['react,databases']
        budget = request.POST.get('budget')
        experince = request.POST.get('experience')
        user_id = request.session.get('user_id')

        # Get the User instance
        client = get_object_or_404(User, id=user_id)

        # Create the Job instance
        job = Job.objects.create(
            client=client,
            title=title,
            description=description,
            budget=budget,
            category=category,
            experince=experince,
        )

        # Create Skill instances with job and client
        for skill_string in skill_values:
            for name in skill_string.split(','):
                name = name.strip()
                if name:
                    # get_or_create ensures no duplicate skill for the same job
                    skill, created = Skill.objects.get_or_create(
                        name=name,
                        job=job,
                        client=client
                    )

        return redirect('client_dashboard')



def adminlogin_action(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_superuser:  # ✅ Only superusers allowed
                # login(request, user)
                messages.success(request, "Welcome Super Admin!")
                return redirect('admin_dashboard')  # your custom admin dashboard
            else:
                messages.error(request, "Access Denied. You are not a Super Admin.")
                return redirect('admin_login')
        else:
            messages.error(request, "Invalid credentials. Try again.")
            return redirect('admin_login')

    return render(request, 'admin_login.html')



def admin_dashboard(request) :
    return render(request,'admin_dashboard.html')


def add_catagory(request) :
    return render(request,'add_catagory.html')




def add_categoryAction(request):
    if request.method == 'POST':
        category_name = request.POST.get("name")
        category_description = request.POST.get("description")

        # Validation check
        if category_name and category_description:
            try:
                Category.objects.create(
                    name=category_name,
                    description=category_description
                )
                messages.success(request, 'Category added successfully!')
                return redirect('add_catagory')
            except Exception as e:
                messages.error(request, f'Error adding category: {e}')
        else:
            messages.error(request, 'Please fill in all fields.')

    return render(request, 'add_category.html')


def list_categories(request):
    categories = Category.objects.all()
    return render(request, 'list_category.html', {'categories': categories})


# def job_detail(request, job_id):
#     """
#     View to show detailed information about a job
#     including client info and proposals.
#     """
#     job = get_object_or_404(Job, id=job_id)

#     context = {
#         'job': job,  # ✅ singular key
#     }

#     print(job)

#     return render(request, 'job_detail.html', context)


def job_detail(request, job_id):
    """
    Show detailed information about a job, including:
    - Job fields: title, description, budget, type, status, experience, category, deadline
    - Client info
    - Skills
    - Number of proposals
    """
    # Get the job or 404
    job = get_object_or_404(Job, id=job_id)

    # Get proposals count for sidebar and meta
    proposals = job.proposals.all() if hasattr(job, 'proposals') else []

    # If you have skills as ManyToManyField
    skills = job.skills.all() if hasattr(job, 'skills') else []

    context = {
        'job': job,
        'proposals': proposals,
        'skills': skills,
    }

    return render(request, 'job_detail.html', context)


def client_job_detail(request, job_id):
    """
    Show job details for client including:
    - All job fields
    - Client info
    - Proposals received with freelancer info
    - Contracts (if any)
    """
    # Ensure only the job owner (client) can access
    user_id=request.session.get("user_id")
    job = get_object_or_404(Job, id=job_id, client=user_id)

    # Fetch all proposals for this job along with freelancer info
    proposals = Proposal.objects.filter(job=job).select_related('freelancer')

    # Fetch all contracts for this job along with freelancer info
    contracts = Contract.objects.filter(job=job).select_related('freelancer', 'client')

    context = {
        'job': job,
        'proposals': proposals,
        'contracts': contracts,
    }

    return render(request, 'client_job_detail.html', context)



def submit_proposal(request,job_id) :
    context={
        'job_id':job_id
    }
    return render(request,'submit_proposal.html',context)


def submit_proposalAction(request, job_id):
    # Get the job
    job = get_object_or_404(Job, id=job_id)

    if request.method == 'POST':
        proposed_amount = request.POST.get('proposed_amount')
        estimated_days = request.POST.get('estimated_days')
        attachment = request.FILES.get('attachment')
        user_id=request.session.get("user_id")



        existing_proposal = Proposal.objects.filter(job=job, freelancer=user_id).first()

        if existing_proposal:
            # ✅ If status is accepted, show "already in contract"
            if existing_proposal.status == "accepted":
                messages.warning(request, "This job is already in contract.")
                return redirect('job_detail', job_id=job_id)
            
            # ✅ If any other status, show "already submitted"
            messages.info(request, "You have already submitted a proposal for this job.")
            return redirect('job_detail', job_id=job_id)
        freelancer_id = request.session.get("user_id")  # logged-in user ID
        freelancer = get_object_or_404(User, id=freelancer_id)  # logged-in user
        client = job.client  # the client who posted the job

        # Create proposal
        Proposal.objects.create(
            job=job,
            freelancer=freelancer,
            client=client,
            proposed_amount=proposed_amount,
            estimated_days=estimated_days,
            attachment=attachment
        )

        messages.success(request, "Your proposal has been submitted successfully!")
        return redirect('job_detail', job_id=job_id)

    return render(request, 'submit_proposal.html', {'job': job})



def client_proposals(request) :
    # client_id = request.session.get("user_id")
    # proposal = get_object_or_404(Proposal, client=client_id)
    # job=get_object_or_404(Job, job_id=proposal.job)
    # print(proposal.job)

   client_id = request.session.get("user_id")
   proposals = Proposal.objects.filter(client=client_id).select_related('job')
   return render(request, 'client_proposal.html', {'proposals': proposals})




def changeStatus(request, proposal_id, status):
    if request.method == "POST":
        proposal = get_object_or_404(Proposal, id=proposal_id)
        print(proposal_id,status)
        if status == "accepted":
            proposal.status = "accepted"
            # Reject all other proposals for same job
            Proposal.objects.filter(job=proposal.job).exclude(id=proposal.id).update(status="rejected")
            estimated_days = proposal.estimated_days  # e.g., 53
            end_date = date.today() + timedelta(days=estimated_days)
            Contract.objects.create(
            job=proposal.job,
            client=proposal.client,
            freelancer=proposal.freelancer,
            contract_amount=proposal.proposed_amount,
            start_date=date.today(),  
            end_date=end_date ,
            status="inprogress"
        )
            messages.success(request, "Proposal has been accepted successfully.")
        elif status == "rejected":
            proposal.status = "rejected"
            messages.info(request, "Proposal has been rejected.")
        else:
            messages.error(request, "Invalid status action.")
            return redirect("client_proposals")

        proposal.save()
        return redirect("client_proposals")

    messages.error(request, "Invalid request method.")
    return redirect("client_proposals")  
## error in the last line




# def client_job_proposals(request, job_id):
#     # Ensure the current user is the job owner (client)
#     client_id = request.session.get("user_id")
#     proposal = get_object_or_404(Proposal, client=client_id)
#     job=get_object_or_404(Job, job_id=proposal.job)


#     # All proposals for this job
#     proposals = job.proposals.select_related('freelancer').order_by('-created_at')

#     context = {
#         'job': job,
#         'proposals': proposals,
#     }
#     return render(request, 'client_proposals.html', context)



def accepted_proposals(request):
    freelancer_id = request.session.get("user_id")
    print(freelancer_id)
    proposals = Proposal.objects.filter(freelancer_id=freelancer_id, status='accepted').select_related('freelancer', 'job')
    
    return render(request, 'accepted_proposals.html', {'proposals': proposals})


def rejected_proposals(request):
    freelancer_id = request.session.get("user_id")
    print(freelancer_id)

    proposals = Proposal.objects.filter(freelancer_id=freelancer_id, status='rejected').select_related('freelancer', 'job')

    return render(request, 'rejected_proposals.html', {'proposals': proposals})




# def contracts_view(request):
#     # Get logged-in user ID from session
#     user_id = request.session.get("user_id")
    
#     if not user_id:
#         # Redirect to login if session is missing
#         return redirect('login')

#     user = get_object_or_404(User, id=user_id)
#     print("userId",user_id,user.id)
#     print("usertype",user.user_type)

#     if user.user_type == "client":
#         # Contracts for client
#         contracts = Contract.objects.filter(client=user).select_related('job', 'freelancer').order_by('-start_date')
#         print(contracts)
#         template = 'client_contracts.html'
#     else:
#         # Contracts for freelancer
#         contracts = Contract.objects.filter(freelancer=user).select_related('job', 'client').order_by('-start_date')
#         print(contracts)

#         template = 'freelancer_contracts.html'

#     context = {
#         'contracts': contracts
#     }
#     return render(request, template, context)



# def contracts_view(request):
#     # Get logged-in user ID from session
#     user_id = request.session.get("user_id")
    
#     if not user_id:
#         # Redirect to login if session is missing
#         return redirect('login')

#     user = get_object_or_404(User, id=user_id)
#     # print("userId", user_id)
#     # print("usertype", user.user_type)

#     if user.user_type == "client":
#         # Contracts for client (filter by client ID)
#         contracts = Contract.objects.filter(client_id=user.id).select_related('job', 'freelancer').order_by('-start_date')
#         print("dvadf",contracts)
#         template = 'client_contracts.html'
#     else:
#         # Contracts for freelancer (filter by freelancer ID)
#         contracts = Contract.objects.filter(freelancer_id=user.id).select_related('job', 'client').order_by('-start_date')
#         template = 'freelancer_contracts.html'

#     context = {
#         'contracts': contracts
#     }
#     return render(request, template, context)


def contracts_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect('login')

    user = get_object_or_404(User, id=user_id)

    if user.user_type == "client":
        contracts = Contract.objects.filter(client_id=user.id)\
            .select_related('job', 'freelancer')\
            .prefetch_related('timelines', 'messages')\
            .order_by('-start_date')
        template = 'client_contracts.html'
    else:
        contracts = Contract.objects.filter(freelancer_id=user.id)\
            .select_related('job', 'client')\
            .prefetch_related('timelines', 'messages')\
            .order_by('-start_date')
        template = 'freelancer_contracts.html'

    context = {'contracts': contracts}
    return render(request, template, context)




def workstatusUpdate(request, contract_id):
    print("workstatusUpdate",contract_id)
    if request.method == "POST":
        import json
        data = json.loads(request.body)
        new_status = data.get("status")
        contract = get_object_or_404(Contract, id=contract_id)

        # Check timelines
        timelines = contract.timelines.all()
        if new_status == "Completed":
            incomplete = timelines.exclude(status="Completed")
            if incomplete.exists():
                return JsonResponse({
                    "success": False,
                    "message": "Cannot complete contract. All timelines must be completed first."
                })

        contract.status = new_status
        contract.save()
        return JsonResponse({"success": True, "new_status": new_status})
    
    return JsonResponse({"success": False, "message": "Invalid request"}, status=400)
    

def add_timeline(request, contract_id):
    # Get the contract and user
    contract = get_object_or_404(Contract, id=contract_id)
    user_id = request.session.get("user_id")
    print("contract_id",contract_id)
    # user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        # Get values directly from request.POST
        data = json.loads(request.body)  # parse JSON body
        title = data.get("title")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        description = data.get("description")

        # print(title,start_date,end_date,description)

        # Validate required fields
        if title and start_date:
            # Create timeline object and save
            timeline = Timeline(
                contract=contract,
                title=title,
                start_date=start_date,
                end_date=end_date if end_date else None,
                description=description
            )
            timeline.save()
            return redirect('my_contracts')  # or redirect to the contract page

    # If GET request or invalid POST, render add timeline page
    return render(request, 'add_timeline.html', {'contract': contract})

def send_message(request):
    print("Message request method:", request.method)

    if request.method == "POST":
        try:
            contract_id = request.POST.get("contract_id")
            content = request.POST.get("content", "")
            attachment = request.FILES.get("attachment")

            if not contract_id:
                return JsonResponse({"success": False, "error": "Missing contract ID"}, status=400)

            contract = Contract.objects.get(id=contract_id)

            # Create and save message
            message = Message.objects.create(
                contract=contract,
                content=content if content else (attachment.name if attachment else ""),
                attachment=attachment
            )

            return JsonResponse({
                "success": True,
                "message": {
                    "id": message.id,
                    "content": message.content,
                    "attachment_url": message.attachment.url if message.attachment else None,
                    "timestamp": message.created_at.strftime("%Y-%m-%d %H:%M:%S")
                }
            })
        except Contract.DoesNotExist:
            return JsonResponse({"success": False, "error": "Contract not found"}, status=404)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "Invalid request"}, status=400)


def get_timeline(request, contract_id):
    contract = get_object_or_404(Contract, id=contract_id)
    timelines = contract.timelines.all().values('id', 'title', 'description', 'start_date', 'end_date','status')
    timelines_list = list(timelines)
    return JsonResponse({"timelines": timelines_list})


def create_payment_order(request, contract_id):
    contract = get_object_or_404(Contract, id=contract_id)

    print(contract_id)

    amount = int(contract.contract_amount * 100)  # amount in paise
    currency = 'INR'

    razorpay_order = client.order.create(dict(
        amount=amount,
        currency=currency,
        payment_capture='1'  # auto capture
    ))


    return JsonResponse({
        'order_id': razorpay_order['id'],
        'amount': amount,
        'currency': currency,
        'key': settings.RAZORPAY_KEY_ID
    })



def payment_success(request):
    print("hello")
    if request.method == "POST":
        payment_id = request.POST.get("payment_id")
        order_id = request.POST.get("order_id")
        signature = request.POST.get("signature")

        print("hmmm",payment_id,order_id,signature)

        try:
            # Verify signature
            params_dict = {
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }
            client.utility.verify_payment_signature(params_dict)
            contract_id=request.POST.get("contract_id")
            print(contract_id)

            # Fetch the contract linked to this order
            contract = Contract.objects.get(id=request.POST.get("contract_id"))

            # Save payment info in DB
            Payment.objects.create(
                contract_id=contract,
                payment_id=payment_id,
                order_id=order_id,
                signature=signature,
                amount=contract.contract_amount,
                currency='INR',
                status='success'
            )

            # Optionally, update contract payment status
            contract.payment_status = 'paid'
            contract.save()

            return JsonResponse({'status': 'success'})

        except razorpay.errors.SignatureVerificationError:
            return JsonResponse({'status': 'failed', 'message': 'Signature verification failed'})
        except Contract.DoesNotExist:
            return JsonResponse({'status': 'failed', 'message': 'Contract not found'})
    return JsonResponse({'status': 'failed', 'message': 'Invalid request'})




def update_timeline_status(request, timeline_id):
    if request.method == "POST":
        try:
            # Load JSON data from request body
            data = json.loads(request.body)
            new_status = data.get("status")

            # Get the timeline object
            timeline = get_object_or_404(Timeline, id=timeline_id)

            # Update the status
            timeline.status = new_status
            timeline.save()

            return JsonResponse({"success": True, "message": "Status updated successfully."})

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    return JsonResponse({"success": False, "error": "Invalid request method."}, status=405)



def user_list(request):
    # Fetch all users
    users = User.objects.all()
    
    context = {
        'users': users,
    }
    
    return render(request, 'user_list.html', context)


def list_job(request):
    # Fetch all users
    jobs = Job.objects.all()
    
    context = {
        'jobs': jobs,
    }
    
    return render(request, 'list_job.html', context)


from django.db.models import Sum
def list_payments(request):
    """
    Show all payment records.
    """
    payments = Payment.objects.all().order_by('-created_at')
    total_amount = payments.aggregate(total=Sum('amount'))['total'] or 0  # latest first
    return render(request, 'list_payment.html', {'payments': payments,'total_amount':total_amount})