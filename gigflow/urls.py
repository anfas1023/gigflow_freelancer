"""
URL configuration for gigflow project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # path('admin/', admin.site.urls),
    path('signup',views.signup,name="signup"),  
    path('register',views.register,name="register"),
    path('login/',views.login,name='login'),
    path('verify_otp_view',views.verify_otp_view,name="verify_otp_view"),
    path('login_action',views.login_action,name="login_action"),
    path('home', views.home, name='home'),
    path('chooseoption',views.options,name="chooseoption"),
    path('freelancer_dashboard',views.freelancer_dashboard,name="freelancer_dashboard"),
    path('client_dashboard',views.client_dashboard,name="client_dashboard"),
    path('postJob',views.post_job,name="postJob"),
    path('postJob_action',views.postJob_action,name="postJob_action"),
    path('admin_login',views.admin_login,name="admin_login"),
    path('admin_dashboard',views.admin_dashboard,name="admin_dashboard"),
    path('adminlogin_action',views.adminlogin_action,name="adminlogin_action"),
    path('add_catagory',views.add_catagory,name="add_catagory"),
    path('add_categoryAction',views.add_categoryAction,name="add_categoryAction"),
    path('list_categories',views.list_categories,name="list_categories"),
    path("job_detail/<int:job_id>/",views.job_detail,name="job_detail"),
    path("proposal_submit/<int:job_id>/",views.submit_proposal,name="proposal_submit"),
    path("proposal_submitAction/<int:job_id>/",views.submit_proposalAction,name="proposal_submitAction"),
    path("client_proposals",views.client_proposals,name="client_proposals"),
    path("statusUpdate/<int:proposal_id>/<str:status>/", views.changeStatus, name="statusUpdate"),
    path('proposals/accepted/', views.accepted_proposals, name='accepted_proposals'),
    path('proposals/rejected/', views.rejected_proposals, name='rejected_proposals'),
    path('my_contracts/', views.contracts_view, name='my_contracts') ,
    path('logout/', views.logout_view, name='logout'),
    path('workstatusUpdate/<int:contract_id>/',views.workstatusUpdate,name="workstatusUpdate"),
    path('add_timeline/<int:contract_id>',views.add_timeline,name="add_milestone"),
    path('send_message/', views.send_message, name='send_message'),
    path('get_timeline/<int:contract_id>/', views.get_timeline, name='get_timeline'),
     path('create_payment_order/<int:contract_id>/', views.create_payment_order, name='create_payment_order'),
     path('payment_success/', views.payment_success, name='payment_success'),
      path('freelancer_profile', views.freelancer_profile, name='freelancer_profile'),
      path('freelancer_profileaction/', views.freelancer_profileaction, name='freelancer_profileaction'),
      path('update_timeline_status/<int:timeline_id>/', views.update_timeline_status, name='update_timeline_status'),
      path('client_job_detail/<int:job_id>/', views.client_job_detail, name='client_job_detail'),
      path('user_list/', views.user_list, name='user_list'),
      path('list_job/', views.list_job, name='list_job'),
      path('list_payment/', views.list_payments, name='list_payment'),


      

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
