from django.urls import path
from cur import views
from django.views.decorators.cache import never_cache
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from .forms import LoginForm, MyPasswordChangeForm, MyPasswordResetForm, MySetPasswordForm
from django.views.generic import TemplateView
from .views import InvoiceView,UploadDataView,MyOrdersView,MyOrderDetailView,MyOrderUpdateView,DataEntryFormView,StaffListView,CustomerRegistrationView,UserProfileView,DashboardView,MyPasswordResetView,MyProfileView,CombinedFollowupViewCTCView,CTC_View


urlpatterns = [
    path('',TemplateView.as_view(template_name= 'cur/home.html'),name='home'),
    path('bash/',TemplateView.as_view(template_name= 'cur/bash.html'),name='bash'),
    path('about/',TemplateView.as_view(template_name= 'cur/about.html'),name='about'),
    # path('upload_data/',TemplateView.as_view(template_name= 'cur/upload_data.html'),name='upload_data'),
    path('upload_data/', UploadDataView.as_view(), name='upload_data'),    
    path('invoice/', InvoiceView.as_view(), name='invoice'),
    path('registration/', views.CustomerRegistrationView.as_view(), name="customerregistration"),
    # path('dashboard/',TemplateView.as_view(template_name='cur/dashboard.html'),name='dashboard'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),    
    path('accounts/login/', never_cache(auth_views.LoginView.as_view(template_name='cur/login.html', authentication_form=LoginForm)),name='login'),
    # path('logout/', auth_views.LogoutView.as_view(next_page='login'),name='logout'),
    path('logout/', never_cache(auth_views.LogoutView.as_view(next_page='login')),name='logout'),
    path('passwordchange/', auth_views.PasswordChangeView.as_view(template_name='cur/passwordchange.html', form_class=MyPasswordChangeForm, success_url='/passwordchangedone/'), name='passwordchange'),

    path('passwordchangedone/', auth_views.PasswordChangeDoneView.as_view(template_name='cur/passwordchangedone.html'), name='passwordchangedone'),

    # path("password-reset/", auth_views.PasswordResetView.as_view(template_name='cur/password_reset.html', form_class=MyPasswordResetForm), name="password_reset"),
 
    path("password-reset/", MyPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(template_name='cur/password_reset_done.html'), name="password_reset_done"),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='cur/password_reset_confirm.html', form_class=MySetPasswordForm), name="password_reset_confirm"),
    path("password-reset-complete/", auth_views.PasswordResetCompleteView.as_view(template_name='cur/password_reset_complete.html'), name="password_reset_complete"),


    # ----------------------------Start--Setting in staffs list----------------------------------------------
    # path('staffs_list/',TemplateView.as_view(template_name='cur/staffs_list.html'), name='stafflist'),
    path('staffs_list/', StaffListView.as_view(), name='stafflist'),
    path("staffs_list/add/", CustomerRegistrationView.as_view(), name="staff-add"),
    # ----------------------------End--Setting in staffs list----------------------------------------------

    # ----------------------------Start--User Profile in Profile.html----------------------------------------------
    path('my_profile/', MyProfileView.as_view(),name='my_profile'),
    path('profile/<int:pk>/', UserProfileView.as_view(),name='user-profile'),
    # ----------------------------Start--User Profile in Profile.html--------------------------------------------

    # ==========================This Urls for only for SME,Eecutive Level=========================================
    path('data_entry_form/', DataEntryFormView.as_view(),      name='DataEntryForm'),
    path('my_order_form/',   MyOrdersView.as_view(),          name='MyOrderForm'),
    path('order/<int:pk>/',  MyOrderDetailView.as_view(),     name='order_detail'),
    path('order/<int:pk>/edit/', MyOrderUpdateView.as_view(), name='UpdateDataEntryForm'),    

    # ==========================This Url for only for Manager Level from curative==================================
    path('create/', views.OrderCreateView.as_view(), name='create'),
    path('lists/', views.OrderListView.as_view(), name='lists'),
    path('detail/<int:pk>/', views.OrderDetailView.as_view(), name='detail'),
    path('edit/<int:pk>/', views.OrderUpdateView.as_view(), name='edit'),
    path('delete/<int:pk>/', views.OrderDeleteView.as_view(), name='delete'),
    # ==========================Vic==================================================================================
    path('vic-followup/', CombinedFollowupViewCTCView.as_view(), name='vic-followup'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
