from django.shortcuts import render,redirect,get_object_or_404
from django.db.models import F, ExpressionWrapper, DateTimeField
from django.conf import settings
from io import BytesIO, StringIO
import csv
from django.db.models import Q
from django.contrib.auth.models import User
from .models import Order,Profile,MyUserProfile,OrderComment
from django.views import View
from .forms import CustomerRegistrationForm,MyOrderForm,MyPasswordResetForm,MyUserProfileForm
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic import TemplateView,FormView
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,Image
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from .forms import InvoiceForm,UploadDataForm,UserForm,ProfileForm
import io
from django.contrib.staticfiles import finders
from datetime import timedelta
import numpy as np
############################################################
# For XLSX:
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment,PatternFill
#############################################################
# For upload view
import pandas as pd
from datetime import datetime, date
from django.urls import reverse_lazy,reverse
from cur.models import Order

# Restricting “list orders” to assigned user
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
#############################################################
# Password Reset library
from django.contrib.auth.views import PasswordResetView
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
##############################################Library End################################
# Chart.js or Dashboard front-end
import json
from django.db.models import Count
from django.utils.safestring import mark_safe
from django.core.exceptions import PermissionDenied
from django.db.models import Sum
from django.db.models.functions import TruncMonth
##############################################Chart.js################################
from django.db.models.functions import ExtractYear, ExtractMonth
import calendar
##############################################Summary in vic_followup################################
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
import os
from reportlab.platypus import Image
try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.pagesizes import LETTER    
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False
##############################################Generate Invoice################################

class CustomerRegistrationView(View):
    def get(self,request):
        form = CustomerRegistrationForm()
        return render(request,'cur/CustomerRegistration.html',{'form' : form})
    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            messages.success(request, 'Registered successfully! Please log in.')
            form.save()
        return render(request,'cur/CustomerRegistration.html',{'form' : form})
################################CustomerRegistrationView###############################################################  


class MyProfileView(LoginRequiredMixin, UpdateView):
    model = MyUserProfile
    form_class = MyUserProfileForm
    template_name = 'cur/my_profile.html'
    success_url = reverse_lazy('my_profile')   # URL name, not template

    def get_object(self):
        obj, _ = MyUserProfile.objects.get_or_create(user=self.request.user)
        return obj
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs    
##################################################MyProfileView#######################################################

class OrderCreateView(PermissionRequiredMixin,CreateView):
  model = Order
  fields = ['id','Order_Number', 'Received_Date','Lender_Name','Escrow_Name','Processor_Name','State','Completed_Date','Status','File_Worked_Date','Comment']
  template_name = 'cur/order_form.html'
  success_url = '/create/'

  permission_required = 'cur.add_order'

class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'cur/order_list.html'
    context_object_name = 'orders'
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search', '').strip()
        status_filter = self.request.GET.get('status', '').strip()  # 👈 yeh line add karo

        if search:
            qs = qs.filter(
                Q(Order_Number__icontains=search) |
                Q(Received_Date__icontains=search) |
                Q(Lender_Name__icontains=search) |
                Q(Escrow_Name__icontains=search) |
                Q(Processor_Name__icontains=search) |
                Q(State__icontains=search) |
                Q(Completed_Date__icontains=search) |
                Q(Status__icontains=search) |
                Q(File_Worked_Date__icontains=search) |
                Q(Assign_To__icontains=search)
            )

        if status_filter:  # 👈 agar status filter diya gaya ho tu
            qs = qs.filter(Status__iexact=status_filter)

        return qs

###############################################OrderListView##############################################################        

class OrderDetailView(DetailView):
  model = Order
  context_object_name = 'order'
  template_name = 'cur/order_detail.html'
  
  permission_required = 'cur.view_order'
##############################################OrderDetailView#############################################################
class OrderUpdateView(PermissionRequiredMixin, UpdateView):
  model = Order
  fields = ['id','Order_Number', 'Received_Date','Lender_Name','Escrow_Name','Processor_Name','State','Completed_Date','Status','File_Worked_Date','Comment','Assign_To','Amount']
  template_name = 'cur/order_form.html'
  success_url = '/create/'
  permission_required = 'cur.change_order'
########################################################OrderUpdateView##################################################

class OrderDeleteView(PermissionRequiredMixin,DeleteView):
  model = Order
  template_name = 'cur/order_confirm_delete.html'
  success_url = '/create/'
  
  permission_required = 'cur.delete_order'
#########################################################OrderDeleteView#################################################

class RoleSetupView(LoginRequiredMixin, TemplateView):
    template_name = 'cur/role_setup.html'
#########################################################RoleSetupView#################################################

class UploadDataView(LoginRequiredMixin, TemplateView):
    template_name = 'cur/upload_data.html'
    context_object_name = 'orders'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Provide the upload form in context
        if 'form' not in context:
            context['form'] = UploadDataForm()
        return context

    def post(self, request, *args, **kwargs):
        form = UploadDataForm(request.POST, request.FILES)
        if not form.is_valid():
            # If form invalid (e.g., no file), re-render with errors
            context = self.get_context_data(form=form)
            return self.render_to_response(context)

        uploaded_file = form.cleaned_data['file']
        # Attempt to read Excel via pandas
        try:
            # pandas can read file-like object
            df = pd.read_excel(uploaded_file)
        except Exception as e:
            messages.error(request, f"Error reading Excel file: {e}")
            # Re-render form with message
            return redirect(reverse_lazy('upload_data'))



        # 1. Date columns: parse mm/dd/yyyy, coerce invalid to NaT
        date_columns = ['Received_Date', 'Completed_Date', 'File_Worked_Date']
        for col in date_columns:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col], format='%m/%d/%Y', errors='coerce')
                except Exception:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            else:
                messages.warning(request, f"Column '{col}' not found in uploaded file; these dates will be null.")

        # 2. Fill non-date columns with 'Unknown'
        text_columns = ['Order_Number', 'Lender_Name', 'Escrow_Name', 'Processor_Name', 'State', 'Status', 'Comment']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].fillna('Unknown')
            else:
                messages.warning(request, f"Column '{col}' not found in uploaded file; using 'Unknown' for all rows.")
                df[col] = 'Unknown'

        # 3. Iterate rows and create Order objects
        created = 0
        skipped = 0

        def _as_date(val):
            # Convert pandas Timestamp or string to Python date or None
            if pd.isna(val):
                return None
            # pandas Timestamp
            if hasattr(val, 'to_pydatetime'):
                try:
                    return val.to_pydatetime().date()
                except Exception:
                    return None
            # Python datetime/date
            if isinstance(val, datetime):
                return val.date()
            if isinstance(val, date):
                return val
            # String fallback
            if isinstance(val, str):
                s = val.strip()
                if not s or s.lower() in {'unknown', 'n/a', 'na'}:
                    return None
                # Try mm/dd/yyyy
                try:
                    dt = datetime.strptime(s, '%m/%d/%Y')
                    return dt.date()
                except Exception:
                    try:
                        dt = datetime.fromisoformat(s)
                        return dt.date()
                    except Exception:
                        return None
            return None

        for idx, row in df.iterrows():
            received_date = _as_date(row.get('Received_Date'))
            completed_date = _as_date(row.get('Completed_Date'))
            file_worked_date = _as_date(row.get('File_Worked_Date'))
            order_number = row.get('Order_Number')
            lender_name = row.get('Lender_Name')
            escrow_name = row.get('Escrow_Name')
            processor_name = row.get('Processor_Name')
            state = row.get('State')
            status = row.get('Status')
            assign_to = row.get('Assign_To')
            comment = row.get('Comment')
            try:
                Order.objects.create(
                    Order_Number=order_number,
                    Received_Date=received_date,
                    Lender_Name=lender_name,
                    Escrow_Name=escrow_name,
                    Processor_Name=processor_name,
                    State=state,
                    Completed_Date=completed_date,
                    Status=status,
                    File_Worked_Date=file_worked_date,
                    Assign_To=assign_to,
                    Comment=comment
                )
                created += 1
            except Exception as e:
                skipped += 1
                messages.warning(request, f"Row {idx} skipped: {e}")

        if created:
            messages.success(request, f"Imported {created} orders successfully.")
        if skipped:
            messages.warning(request, f"Skipped {skipped} rows due to errors.")

        # Redirect to GET after processing to avoid resubmission on refresh
        return redirect(reverse_lazy('upload_data'))
#########################################################UploadDataView#################################################    

class MyOrderCreateView(CreateView):
    model = Order
    form_class = MyOrderForm
    template_name = 'cur/my_order_form.html'
    success_url = reverse_lazy('lists')
#########################################################MyOrderCreateView#################################################   
class MyOrdersView(ListView):
    model = Order
    template_name = 'cur/my_order_form.html'
    context_object_name = 'orders'

    def parse_possible_date(self, s):
        """Try some common date formats, return date() or None."""
        if not s:
            return None
        fmts = ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%b %d %Y", "%b-%d-%Y")
        for f in fmts:
            try:
                return datetime.strptime(s, f).date()
            except Exception:
                continue
        # try plain numeric (yyyy, dd or mm formats) — optional
        return None

    def get_queryset(self):
        # Start with orders assigned to this user
        qs = Order.objects.filter(Assign_To__iexact=self.request.user.email)

        search = self.request.GET.get('search', '').strip()
        status_filter = self.request.GET.get('status', '').strip()

        if search:
            # try parse as date first
            date_val = self.parse_possible_date(search)

            q = (
                Q(Order_Number__icontains=search) |
                Q(Lender_Name__icontains=search) |
                Q(Escrow_Name__icontains=search) |
                Q(Processor_Name__icontains=search) |
                Q(State__icontains=search) |
                Q(Status__icontains=search)
            )

            # if user typed a date we also match Received_Date / Completed_Date
            if date_val:
                q |= Q(Received_Date=date_val) | Q(Completed_Date=date_val)

            qs = qs.filter(q)

        if status_filter:
            qs = qs.filter(Status__iexact=status_filter)

        # optional: order newest first
        return qs.order_by('-created_at')
                                    
#########################################################MyOrdersView#####################################################  
class MyOrderDetailView(DetailView):
    model = Order
    template_name = 'cur/my_order_detail.html'
#########################################################MyOrderDetailView#################################################      

class MyOrderUpdateView(LoginRequiredMixin, UpdateView):
    model = Order
    form_class = MyOrderForm
    template_name = 'cur/data_entry_form.html'
    success_url = reverse_lazy('DataEntryForm') # this is DataEntryForm is 'Data Entry Form'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # master option lists (used by template)
        ctx['title365_lenders'] = ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"]

        ctx['mortgage_connect_lenders'] = [
            "Better CVT", "Better Pipeline", "Chase CVT", "Chase Pipeline",
            "Freedom CVT", "Freedom Pipeline", "Lakeview CVT", "Lakeview Pipeline",
            "Newrez CVT", "Newrez Pipeline", "SpringEQ CVT", "SpringEQ Pipeline",
        ]

        ctx['client'] = ["Empower", "OCLS"]

        # Escrow master list (all possible escrows)
        ctx['escrow_list'] = [
            "Anthony Rowe",
            "Charles Victor", 
            "James Lucas", 
            "Rowan Kain",
            "Christopher Vitter",
            "Daniel Turner", 
            "Shawn Koch", 
            "Dinesh Dhananjaya", 
            "Jacob Kilmer",
            "Shawn Koch", 
            "Meghnath B", 
            "Diya",
        ]

        # Processor master list (all possible)
        ctx['processor_list'] = [
            "Lakshmi R",
            "Sanjay M", 
            "Varun Bhat P", 
            "Vijayakumar B",
            "Deepak Raju",
            "Meghnath B",
            "Diya",
        ]        

        # Mapping: which user may choose which lenders & escrow
        USER_LENDER_MAP = {
            "meghnath": {
                "escrow": "Meghnath B",
                "processor": "Meghnath B",                   
                "lenders": [
                    "Mr. Cooper", "HELOC", "SpringEQ", "Originations",
                    "Better CVT", "Better Pipeline", "Chase CVT", "Chase Pipeline",
                    "Freedom CVT", "Freedom Pipeline", "Lakeview CVT", "Lakeview Pipeline",
                    "Newrez CVT", "Newrez Pipeline", "SpringEQ CVT", "SpringEQ Pipeline",
                    "Empower", "OCLS"
                ],
            },
            "lakshmir":{
                "escrow": "Anthony Rowe",
                "processor": "Lakshmi R",                
                "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
            },
            "sanjaym":{
                "escrow": "Anthony Rowe",
                "processor": "Sanjay M",
                "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
            },
            "varunbhatp":{
                "escrow": "James Lucas",
                "processor": "Varun Bhat P",                
                "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
            },
            "vijayakumarb":{
                "escrow": "Rowan Kain",
                "processor": "Vijaya Kumar B",
                "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
            },
            "deepak":{
                "escrow": "Shawn Koch",
                "processor": "Deepak Raju",
                "lenders": [
                    "Mr. Cooper", "HELOC", "SpringEQ", "Originations",
                    "Better CVT", "Better Pipeline", "Chase CVT", "Chase Pipeline",
                    "Freedom CVT", "Freedom Pipeline", "Lakeview CVT", "Lakeview Pipeline",
                    "Newrez CVT", "Newrez Pipeline", "SpringEQ CVT", "SpringEQ Pipeline",
                    "Empower", "OCLS"
                ],
            },                                                   
            "diya": {
                "escrow": "Diya",
                "processor": "Diya",                
                "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
            },
            # add more users...
        }
        uname = (self.request.user.username or "").split('@')[0].lower()
        conf = USER_LENDER_MAP.get(uname)
        if conf:
            allowed = conf['lenders']
            escrow = conf.get('escrow')
            processor = conf.get('processor')
        else:
            allowed = None
            escrow = None
            processor = None

        ctx['allowed_lenders'] = allowed
        ctx['escrow_name'] = escrow
        ctx['processor_name'] = processor

        # Make available to get_form
        self.escrow_name = escrow
        self.processor = processor
        self.allowed_lenders = allowed

        return ctx
                            
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Make Order_Number readonly
        form.fields['Order_Number'].widget.attrs['readonly'] = True
        # Optional: light gray background for visual cue
        existing_classes = form.fields['Order_Number'].widget.attrs.get('class', '')
        form.fields['Order_Number'].widget.attrs['class'] = existing_classes + ' bg-light'
        return form    
    
    def form_valid(self, form):
        # Before saving, get the old comment
        old_comment = self.get_object().Comment

        status = form.cleaned_data.get('Status')
        if status == 'CTC':
            if not form.instance.Completed_Date:
                form.instance.Completed_Date = timezone.localdate()

        # File_Worked_Date logic: ALWAYS set to today when user clicks Update
        form.instance.File_Worked_Date = timezone.localdate()    

        # Save the Order (this updates Comment field to new value)
        response = super().form_valid(form)

        # If comment changed and not blank, save to history
        new_comment = form.cleaned_data.get('Comment', '').strip()
        if new_comment and new_comment != old_comment:
            OrderComment.objects.create(
                order=self.object,
                comment=new_comment
            )
        return response


 

    
#########################################################MyOrderUpdateView#################################################  

class DataEntryFormView(CreateView):
    model = Order
    form_class = MyOrderForm
    template_name = 'cur/data_entry_form.html'
    success_url = reverse_lazy('DataEntryForm')  # after create, go to list

    # mapping: username -> allowed lenders + escrow
    USER_LENDER_MAP = {
        "anthonyrowe": {
            "escrow": "Anthony Rowe",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "charlesvicto": {
            "escrow": "Charles Victor",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "diya": {
            "escrow": "Diya",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },        
        "christophervitter": {
            "escrow": "Christopher Vitter",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "daniel": {
            "escrow": "daniel turner",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "jacobkilmer": {
            "escrow": "Jacob Kilmer",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "jameslucas": {
            "escrow": "James Lucas",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "jayaprakashs": {
            "escrow": "Jaya Prakash S",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "jayasheelankumar": {
            "escrow": "Jayasheelan Kumar",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "johnluther": {
            "escrow": "John Luther",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "kvijayakumar": {
            "escrow": "K Vijaya Kumar",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "kdinesh": {
            "escrow": "Karriyavula Dinesh",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "kennybracken": {
            "escrow": "Kenny Bracken",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },
        "rowankain": {
            "escrow": "Rowan Kain",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        },                  
        "labhishek": {
            "escrow": "Lingappa Abhishek",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "maheshn": {
            "escrow": "Mahesh N",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "mahimabs": {
            "escrow": "Mahima BS",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },                  
        "mahendrar" : {
            "escrow": "Mahendra R",
            "lenders": ["Empower"]
        },
        "manojr" : {
            "escrow": "Manoj R",
            "lenders": ["HRC"]
        },
        "mervynm" : {
            "escrow": "Mervyn M",
            "lenders": ["OCLS"]
        },
        "tsandeep" : {
            "escrow": "T Sandeep",
            "lenders": ["Empower"]
        },
        "snehals" : {
            "escrow": "Snehal S",
            "lenders": ["Empower"]
        },
        "kvijayakumar" : {
            "escrow": "K Vijaya Kumar",
            "lenders": ["OCLS"]
        },                             
        "nicholemiller": {
            "escrow": "Nichole Miller",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "patnayakanirusha": {
            "escrow": "Patnayaka Nirusha",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "rakshithcyril": {
            "escrow": "Rakshith Cyril",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "ranjithhp": {
            "escrow": "Ranjith H P",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline" ,"OCLS"]
        },
        "shareefmm": {
            "escrow": "Shareef M M",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline" ,"OCLS"]
        },
        "varshag": {
            "escrow": "Varsha G",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline" ,"OCLS"]
        },                                    
        "dineshd": {
            "escrow": "Dinesh D",
            "lenders": ["Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },                           
        "meghnath" : {
            "escrow": "Meghnath",
            "lenders": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations","Empower", "OCLS","Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        },
        "deepak" :{
        "escrow": "Deepak Raju",
        "lenders":["Mr. Cooper", "HELOC", "SpringEQ", "Originations","Empower", "OCLS","Freedom Pipeline", "Freedom CVT", "Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline", "Chase CVT","Chase Pipeline"]
        }       
        # add other users here - follow same format
    }

    def get_allowed_config(self):
        uname = (self.request.user.username or "").lower()
        conf = self.USER_LENDER_MAP.get(uname)
        if conf:
            return conf['lenders'], conf['escrow']
        # default: allow common lenders (or allow all if you prefer)
        default_lenders = ["Mr. Cooper", "HELOC", "SpringEQ", "Originations",
                           "Freedom Pipeline", "Freedom CVT", "Empower", "OCLS"]
        return default_lenders, None
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Allowed config existing logic (if you already have it)
        allowed_lenders, escrow_name = self.get_allowed_config()  # agar yeh method pehle se hai

        # 1) pass allowed values used for disabling/enabling
        ctx['allowed_lenders'] = allowed_lenders
        ctx['escrow_name'] = escrow_name

        # 2) pass full lists (template will loop these; avoid literal lists in template)
        ctx['title365_lenders'] = ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"]
        ctx['client'] = ["Empower","OCLS"]              
        ctx['mortgage_connect_lenders'] = [
            "Freedom Pipeline", "Freedom CVT","Lakeview CVT", "Lakeview Pipeline", "Newrez CVT", "Newrez Pipeline","SpringEQ CVT", "SpringEQ Pipeline", "Chase CVT", "Chase Pipeline"
        ]

        # escrow list
        ctx['escrow_list'] = ["Anthony Rowe","Charles Victor","Christopher Vitter","Daniel Turner","Jacob Kilmer","James Lucas","Jaya Prakash S","Jayasheelan Kumar","John Luther","K Vijaya Kumar","Karriyavula Dinesh","Kenny Bracken","Rowan Kain","Lingappa Abhishek","Mahesh N","Mahima BS","Mahendra R","Manoj R","Mervyn M","T Sandeep","Snehal S","K Vijaya Kumar","Nichole Miller","Patnayaka Nirusha","Rakshith Cyril","Ranjith H P","Shareef M M","Varsha G","Dinesh D","Meghnath","Deepak Raju","Diya"]

        return ctx

    def form_valid(self, form):
        # server-side validation: ensure user cannot pick lender/escrow they are not allowed
        allowed_lenders, escrow_name = self.get_allowed_config()
        lender = form.cleaned_data.get('Lender_Name')
        escrow = form.cleaned_data.get('Escrow_Name')

        # If escrow_name is defined for this user, enforce it
        if escrow_name and escrow != escrow_name:
            form.add_error('Escrow_Name', "You are not allowed to choose this Escrow.")
            return self.form_invalid(form)

        # enforce allowed lender choices
        if lender not in allowed_lenders:
            form.add_error('Lender_Name', "You are not allowed to choose this Lender.")
            return self.form_invalid(form)

        # success → save normally
        return super().form_valid(form)      

#########################################################DataEntryFormView#################################################     
    
class StaffListView(LoginRequiredMixin,ListView):
    model = User
    context_object_name = 'staffs'
    template_name = 'cur/staffs_list.html'  # use correct path here

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search','').strip()
        
        if not search:
            return qs

    # If user typed two words, try matching first+last
        parts = search.split()
        q = (
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search) |
            Q(username=search)
        )        
        if len(parts) >=2:
            # try to match "first last" or "last first"
            first, last = parts[0],parts[-1]            
            q |= (Q(first_name__icontains=first) & Q(last_name__icontains=last))
            q |= (Q(first_name__icontains=last) & Q(last_name__icontains=first))
        return qs.filter(q).order_by('first_name','last_name')
#########################################################StaffListView#################################################   

class UserProfileView(LoginRequiredMixin, View):
    """
    Display and edit a user's profile, including extra fields.
    """
    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        profile, _ = Profile.objects.get_or_create(user=user)
        u_form = UserForm(instance=user)
        p_form = ProfileForm(instance=profile)
        return render(request, 'cur/profile_edit.html', {
            'u_form': u_form,
            'p_form': p_form,
            'profile_user': user,
        })

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        profile, _ = Profile.objects.get_or_create(user=user)
        u_form = UserForm(request.POST, instance=user)
        p_form = ProfileForm(request.POST, request.FILES, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('user-profile', pk=user.pk)
        return render(request, 'cur/profile_edit.html', {
            'u_form': u_form,
            'p_form': p_form,
            'profile_user': user,
        })
#########################################################UserProfileView#################################################      

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'cur/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # 1) Base queryset: all orders (or filter as needed)
        qs = (
            Order.objects
            .filter(Assign_To__iexact=self.request.user.email)
            .values('Lender_Name', 'Status')
            .annotate(count=Count('id'))
        )

        # 2) Unique lenders (you can hardcode or derive)
        lenders = sorted({item['Lender_Name'] for item in qs})
        # 3) Unique statuses
        statuses = sorted({item['Status'] for item in qs})

        # 4) Build empty matrix
        matrix = {
            lender: {status: 0 for status in statuses}
            for lender in lenders
        }

        # 5) Fill matrix from qs
        for item in qs:
            ln = item['Lender_Name']
            st = item['Status']
            matrix[ln][st] = item['count']

        # 6) Build rows list with total per lender
        rows = []
        for ln in lenders:
            vals = [matrix[ln][st] for st in statuses]
            total = sum(vals)
            rows.append({
                'lender': ln,
                'values': vals,
                'total': total,
            })

        # 7) Pass to context
        ctx['statuses'] = statuses
        ctx['rows']     = rows

        #Chart.js    
        qs_status = Order.objects.values('Status').annotate(count=Count('id')).order_by('-count')
        status_labels = [item['Status'] for item in qs_status]
        status_data   = [item['count'] for item in qs_status]

        # pass JSON-safe strings to template
        ctx['status_labels'] = mark_safe(json.dumps(status_labels))
        ctx['status_data']   = mark_safe(json.dumps(status_data))

        return ctx
#########################################################DashboardView#################################################   

class MyPasswordResetView(PasswordResetView):
    template_name = 'cur/password_reset.html'
    form_class    = MyPasswordResetForm
    # no success_url needed, not redirecting

    def form_valid(self, form):
        # 1) send email to console/email backend
        form.save(
            request=self.request,
            use_https=self.request.is_secure(),
            token_generator=default_token_generator,
            email_template_name=self.email_template_name,
            subject_template_name=self.subject_template_name,
        )

        # 2) users list from form, not view
        email = form.cleaned_data['email']
        users = list(form.get_users(email))  # <-- change here
        if users:
            user = users[0]
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            token  = default_token_generator.make_token(user)
            path   = reverse('password_reset_confirm', kwargs={'uidb64': uidb64, 'token': token})
            reset_link = self.request.build_absolute_uri(path)
        else:
            reset_link = None

        # 3) render done-template with reset_link
        return render(self.request, 'cur/password_reset_done.html', {
            'reset_link': reset_link,
        })
    

# 1) To/From address mapping
TO_ADDRESS_MAP = {
    # T365 group
    'Mr. Cooper': [
        "TITLE365",
        "5000 Birch St",
        "#300, Newport Beach, CA 92660"
    ],
    'HELOC': [
        "TITLE365",
        "5000 Birch St",
        "#300, Newport Beach, CA 92660"
    ],
    'SpringEQ': [
        "TITLE365",
        "5000 Birch St",
        "#300, Newport Beach, CA 92660"
    ],
    'Originations': [
        "TITLE365",
        "5000 Birch St",
        "#300, Newport Beach, CA 92660"
    ],

    'T365': [
        "TITLE365",
        "5000 Birch St",
        "#300, Newport Beach, CA 92660"
    ],

    
    # Mortgage connect group
    'Mortgage connect': [
        "Mortgage connect",
        "600 Clubhouse Dr, Moon Township, PA 15108",
        "USA"
    ],
    'Freedom Pipeline': [
        "Mortgage connect",
        "600 Clubhouse Dr, Moon Township, PA 15108",
        "USA"
    ],
    'Freedom CVT': [
        "Mortgage connect",
        "600 Clubhouse Dr, Moon Township, PA 15108",
        "USA"
    ],
    # Empower
    'Empower': [
        "Empower",
        "345 Rouser Road, Building 5",
        "4th Floor, Coraopolis, PA 15108"
    ],
    # OCLS
    'OCLS': [
        "Orange Coast Lender Services",
        "1000 Commerce Drive",
        "Suite 520 Pittsburgh, PA 15275"
    ],
}

FROM_ADDRESS = [
    "The Einfach Group, LLC",
    "100 Rialto Place, Suite 950",
    "Melbourne, FL 32901"
]

#########################################################MyPasswordResetView#################################################
     
class CombinedFollowupViewCTCView(TemplateView):
    template_name = 'cur/vic_followup.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        now = timezone.now()     

        # 1) Define dynamic offset mapping (in days)
        OFFSET_BY_LENDER = {
            "Lakeview CVT": 1,
            "Lakeview Pipeline": 1,
            "Mr. Cooper": 2,
            "HELOC": 2,
            "SpringEQ": 2,
            "Originations": 2,
            "Freedom CVT": 2,
            "Freedom Pipeline": 2,
            "Chase CVT": 2,
            "Chase Pipeline": 2,
            "Newrez CVT": 2,
            "Newrez Pipeline": 2,
            "SpringEQ CVT": 2,
            "SpringEQ Pipeline": 2,
            "Empower": 2,
            "OCLS": 2,
            # add new lenders here later...
        }

        # 2) Base queryset: only Pending orders for those lenders
        lenders = OFFSET_BY_LENDER.keys()
        qs = Order.objects.filter(
            Status="Pending",
            Lender_Name__in=lenders
        ).order_by('update_at')

        # 3) Parse holidays from settings (DD-MM-YYYY)
        holidays = set()
        for s in getattr(settings, 'FOLLOWUP_HOLIDAYS', []):
            try:
                d = datetime.strptime(s, "%d-%m-%Y").date()
                holidays.add(d)
            except ValueError:
                continue

        # 4) Compute follow-up per order, apply all filters
        results = []
        for order in qs:
            offset = OFFSET_BY_LENDER.get(order.Lender_Name, 1)
            followup_dt = order.update_at + timedelta(days=offset)

            # skip if followup in future of “now”
            if followup_dt > now:
                continue

            # skip weekends
            fd = followup_dt.date()
            if fd.weekday() in (5, 6):
                continue

            # skip holidays
            if fd in holidays:
                continue

            # attach to object for template
            order.computed_followup = followup_dt
            order.total_duration = now - order.update_at            
            results.append(order)

        ctx['followup_orders'] = results

        # Instantiate CTC_View and attach request
        ctc_view = CTC_View()
        ctc_view.request = self.request  # Attach the current request
        ctc_ctx = ctc_view.get_context_data(**kwargs)
        ctx.update(ctc_ctx)

        #############################################################################################################
        # this code for Summary Table which is month count of total CTC
        # 1) aggregate counts by year, month and status (here you already filter CTC)

        # read optional lender filter from querystring
            # read optional lender filter from querystring
        selected_lender = self.request.GET.get('lender', None)
        ctx['selected_lender'] = selected_lender

        # base queryset: completed & CTC
        qs = (
            Order.objects
                .filter(Completed_Date__isnull=False, Status__in=['CTC'])
                .annotate(year=ExtractYear('Completed_Date'),
                        month=ExtractMonth('Completed_Date'),
                        lender=F('Lender_Name'))
                .values('lender', 'year', 'month', 'Status')
                .annotate(count=Count('id'))
                .order_by('lender', 'year', 'month')
        )

        # distinct lenders present (sorted)
        lenders = sorted({item['lender'] for item in qs if item.get('lender')})
        ctx['lenders'] = lenders

        # months and month numbers (Jan..Dec)
        months = [calendar.month_name[m] for m in range(1, 13)]
        month_numbers = list(range(1, 13))
        ctx['months'] = months

        # years present
        years = sorted({item['year'] for item in qs if item.get('year') is not None})
        ctx['years'] = years

        # statuses (from filtered qs)
        statuses = sorted({item['Status'] for item in qs if item.get('Status') is not None})
        if not statuses:
            statuses = ['CTC']
        ctx['statuses'] = statuses

        # initialize nested stats: stats[lender][year][status][month] = 0
        stats = {}
        for lender in lenders:
            stats[lender] = {}
            for y in years:
                stats[lender][y] = { st: { m: 0 for m in month_numbers } for st in statuses }

        # fill stats from queryset
        for item in qs:
            lender = item.get('lender')
            y = item.get('year')
            m = item.get('month')
            st = item.get('Status')
            cnt = item.get('count', 0)
            if lender is None or y is None or m is None or st is None:
                continue
            # ensure nested keys exist
            stats.setdefault(lender, {})
            stats[lender].setdefault(y, { s: { mm:0 for mm in month_numbers } for s in statuses })
            stats[lender][y].setdefault(st, { mm:0 for mm in month_numbers })
            stats[lender][y][st][m] = cnt

        # build rows_by_lender: each item {'lender':L, 'rows': [ {status,year,values}, ... ] }
        rows_by_lender = []
        lenders_to_iterate = [selected_lender] if selected_lender else lenders

        for lender in lenders_to_iterate:
            if lender not in stats:
                # skip lenders with no data
                continue
            lender_rows = []
            for st in statuses:
                for y in years:
                    vals = [ stats[lender].get(y, {}).get(st, {}).get(m, 0) for m in month_numbers ]
                    # Only include row if any month has non-zero OR if you want empty rows show too
                    if any(vals):
                        lender_rows.append({'status': st, 'year': y, 'values': vals})
                    else:
                        # if you prefer show zeros too, uncomment next line
                        # lender_rows.append({'status': st, 'year': y, 'values': vals})
                        pass
            if lender_rows:
                rows_by_lender.append({'lender': lender, 'rows': lender_rows})

        # totals per month across shown lenders (respect selected_lender)
        totals = []
        for m in month_numbers:
            s = 0
            for lender in lenders_to_iterate:
                if lender in stats:
                    for y in stats[lender]:
                        for st in stats[lender][y]:
                            s += stats[lender][y][st].get(m, 0)
            totals.append(s)

        ctx['rows_by_lender'] = rows_by_lender
        ctx['totals'] = totals

        # keep backwards compatibility: provide 'rows' flattened if some code still uses it
        rows = []
        for group in rows_by_lender:
            for r in group['rows']:
                rows.append({'lender': group['lender'], **r})
        ctx['rows'] = rows

        return ctx
##################################################CombinedFollowupViewCTCView########################################################

class CTC_View(TemplateView):    # CTC_View is the Child of CombinedFollowupViewCTCView
    template_name = 'cur/vic_followup.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Read selected lender from querystring
        selected = self.request.GET.get('lender', None)

        # Initialize buckets
        buckets = {'0 to 5':0,'6 to 10':0,'11 to 15':0,'15+':0}

        # Base queryset: only completed orders
        qs = Order.objects.filter(Completed_Date__isnull=False)
        if selected:
            qs = qs.filter(Lender_Name=selected)
        ctx['selected_lender'] = selected

        # Compute bucket logic (Excel-like network days)
        for order in qs:
            rd, cd = order.Received_Date, order.Completed_Date
            if not rd or not cd:
                continue
            # +1 day inclusive
            days = np.busday_count(rd, cd + timedelta(days=1))
            if days <= 5:
                buckets['0 to 5'] += 1
            elif days <= 10:
                buckets['6 to 10'] += 1
            elif days <= 15:
                buckets['11 to 15'] += 1
            else:
                buckets['15+'] += 1

        # Prepare bucket_data
        total = sum(buckets.values())
        bucket_data = []
        for label, count in buckets.items():
            pct = round((count/total)*100, 2) if total else 0
            bucket_data.append({
                'label': label,
                'count': count,
                'percentage': f'{pct:.2f}%'
            })
        bucket_data.append({'label':'Total','count':total,'percentage':'100.00%'})

        ctx['bucket_data'] = bucket_data

        # Provide lenders for dropdown
        ctx['lenders'] = list(
            Order.objects
                 .filter(Completed_Date__isnull=False)
                 .values_list('Lender_Name', flat=True)
                 .distinct()
        )
        return ctx   

##################################################CombinedFoCTC_ViewllowupViewCTCView###############################################

class InvoiceView(TemplateView):
    template_name = 'cur/invoice.html'

    PRODUCT_MAP = {
        "Title365": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
        "Mortgage Connect": [
            "Better CVT", "Better Pipeline", "Chase CVT", "Chase Pipeline",
            "Freedom CVT", "Freedom Pipeline", "Newrez CVT", "Newrez Pipeline",
            "Lakeview CVT", "Lakeview Pipeline", "SpringEQ CVT", "SpringEQ Pipeline"
        ],
        "Empower": ["Empower"],
        "OCLS": ["OCLS"],
    }

    # valid status values (as you said)
    ALLOWED_STATUSES = {"Cancelled", "CTC", "Completed by Client", "Pending"}

    def post(self, request, *args, **kwargs):
        # Accept POST and delegate to GET so get_context_data can read request.POST
        return self.get(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        # detect export param early (either in GET or POST)
        export = request.GET.get('export') or request.POST.get('export')
        # if export present, we still want to use same context/filtering; so call get_context_data
        ctx = self.get_context_data(**kwargs)
        qs = ctx.get('invoices', Order.objects.none())

        if export == 'csv':
            return self._export_csv_response(qs)
        if export == 'pdf':
            return self._export_pdf_response(qs)

        # else render template normally
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        src = self.request.POST if self.request.method == 'POST' else self.request.GET

        invoice_to = (src.get('invoice') or '').strip()
        product = (src.get('product') or '').strip()
        # companies from multi-select (keep it as list)
        companies = [c.strip() for c in src.getlist('company') if c.strip()]
        status = (src.get('status') or '').strip()

        date_from = (src.get('invoice_from') or '').strip()
        date_to = (src.get('invoice_to') or '').strip()

        # server-side "required" check flag
        # We require Invoice To + Product + Status + Date From + Date To when user chooses to filter by invoice/product
        form_error = None
        # If user explicitly submitted filters (POST or GET with product/invoice), enforce required fields
        if (invoice_to or product or companies or status or date_from or date_to) and not companies:
            # If the user intends to filter by Invoice To + Product path, require status & dates
            if invoice_to and product:
                if not status:
                    form_error = "Please select Choose Status before submitting."
                elif not date_from or not date_to:
                    form_error = "Please select both Invoice From and Invoice To dates before submitting."

        # decide whether to show results
        # Show results if companies explicitly selected OR (invoice_to + product + status + dates present)
        show_results = bool(companies) or (bool(invoice_to) and bool(product) and bool(status) and bool(date_from) and bool(date_to))

        ctx['show_results'] = show_results
        # expose form_error to template so user sees message server-side as well (defensive)
        ctx['form_error'] = form_error

        # base qs — only compute real qs when show_results True
        if not show_results:
            qs = Order.objects.none()
        else:
            qs = Order.objects.all()

            # apply company filter (explicit selection)
            if companies:
                qs = qs.filter(Lender_Name__in=companies)
            else:
                # if no explicit companies but product+invoice_to present, use mapping
                if invoice_to and product:
                    allowed = self.PRODUCT_MAP.get(product)
                    if allowed:
                        qs = qs.filter(Lender_Name__in=allowed)

            # status filter (if provided)
            if status:
                qs = qs.filter(Status=status)

            # date filters (Received_Date)
            if date_from:
                try:
                    d1 = datetime.strptime(date_from, "%Y-%m-%d").date()
                    qs = qs.filter(Received_Date__gte=d1)
                except Exception:
                    pass
            if date_to:
                try:
                    d2 = datetime.strptime(date_to, "%Y-%m-%d").date()
                    qs = qs.filter(Received_Date__lte=d2)
                except Exception:
                    pass

        qs = qs.order_by('-Received_Date', 'Order_Number')
        ctx['invoices'] = qs
        ctx['invoices_count'] = qs.count()
        return ctx

    def _export_csv_response(self, qs):
        """Return CSV HttpResponse built from queryset (includes Sln as first column)."""
        # defensive: ensure qs is iterable
        if qs is None:
            qs = Order.objects.none()

        buf = StringIO()
        writer = csv.writer(buf)

        # header row (match your template / table)
        writer.writerow([
            "Sln",
            "Order_Number",
            "Received_Date",
            "Lender_Name",
            "Escrow_Name",
            "Processor_Name",
            "State",
            "Completed_Date",
            "Status"
        ])

        for idx, o in enumerate(qs, start=1):
            writer.writerow([
                idx,
                o.Order_Number or '',
                (o.Received_Date.strftime('%b-%d-%Y') if getattr(o, 'Received_Date', None) else ''),
                o.Lender_Name or '',
                getattr(o, 'Escrow_Name', '') or '',
                getattr(o, 'Processor_Name', '') or '',
                o.State or '',
                (o.Completed_Date.strftime('%b-%d-%Y') if getattr(o, 'Completed_Date', None) else ''),
                o.Status or '',
            ])
        resp = HttpResponse(buf.getvalue(), content_type='text/csv; charset=utf-8')
        fname = f"invoices_{timezone.now().strftime('%Y%m%d_%H%M%S')}.csv"
        resp['Content-Disposition'] = f'attachment; filename="{fname}"'
        return resp

    def _export_pdf_response(self, qs):
        """Return PDF HttpResponse built using reportlab. If reportlab missing, instruct user."""
        # buffer and PDF setup
        buffer = BytesIO()

        # constants for margins (we will compute topMargin dynamically)
        LEFT_MARGIN = 18
        RIGHT_MARGIN = 18
        BOTTOM_MARGIN = 18
        PAGE_WIDTH, PAGE_HEIGHT = letter

        styles = getSampleStyleSheet()

        # --- find logo (load bytes) ---
        logo_rel = 'cur/images/teglogo.png'
        logo_path = finders.find(logo_rel)
        if not logo_path:
            try:
                from django.conf import settings
                logo_path = os.path.join(settings.BASE_DIR, 'static', 'cur', 'images', 'teglogo.png')
            except Exception:
                logo_path = None

        logo_reader = None
        logo_w = 2 * inch
        logo_h = 0.5 * inch
        if logo_path and os.path.exists(logo_path):
            try:
                with open(logo_path, 'rb') as f:
                    logo_bytes = f.read()
                logo_reader = ImageReader(BytesIO(logo_bytes))
            except Exception as e:
                print("Logo load error:", e)
                logo_reader = None
        else:
            logo_reader = None

        # --- Address mapping helper (kept here) ---
        def _get_address_blocks(lender_name):
            lender = (lender_name or '').strip()
            default_to = ["TITLE365", "5000 Birch St", "#300, Newport Beach, CA 92660"]
            default_from = ["The Einfach Group, LLC", "100 Rialto Place, Suite 950", "Melbourne, FL 32901"]

            if lender in ("Mr. Cooper", "HELOC", "SpringEQ", "Originations"):
                return (["TITLE365", "5000 Birch St", "#300, Newport Beach, CA 92660"], default_from)
            if lender == "Empower":
                return (["Empower", "345 Rouser Road, Building 5", "4th Floor, Coraopolis, PA 15108"], default_from)
            if lender == "OCLS":
                return (["Orange Coast Lender Services", "1000 Commerce Drive", "Suite 520 Pittsburgh, PA 15275"], default_from)

            mortgage_connect_list = [
                "Better CVT", "Better Pipeline", "Chase CVT", "Chase Pipeline",
                "Freedom CVT", "Freedom Pipeline", "Newrez CVT", "Newrez Pipeline",
                "Lakeview CVT", "Lakeview Pipeline", "SpringEQ CVT", "SpringEQ Pipeline"
            ]
            if lender in mortgage_connect_list:
                return (["Mortgage Connect", "600 Clubhouse Dr, Moon Township, PA 15108", "USA"], default_from)

            return (default_to, default_from)

        # decide which lender to use for header addresses (use first row if present)
        first_obj = qs.first() if hasattr(qs, 'first') else (list(qs)[0] if qs else None)
        lender_for_header = getattr(first_obj, 'Lender_Name', None) if first_obj else None
        to_lines, from_lines = _get_address_blocks(lender_for_header)

        # small style for address paragraphs
        addr_style = ParagraphStyle(
            name='addr_style',
            parent=styles['Normal'],
            fontSize=10,
            leading=11,
            leftIndent=0,
        )

        to_txt = "<b>To:</b><br/>" + "<br/>".join([x for x in to_lines if x])
        from_txt = "<b>From:</b><br/>" + "<br/>".join([x for x in from_lines if x])

        # --- Prepare invoice row text (once) ---
        today = datetime.now().date()
        tc_set = {"Mr. Cooper", "HELOC", "SpringEQ", "Originations"}
        if lender_for_header in tc_set:
            inv_prefix = "TEG-TC-"
        elif lender_for_header == "Empower":
            inv_prefix = "TEG-ENLS-"
        else:
            inv_prefix = "TEG-INV-"
        inv_no = f"{inv_prefix}{today.strftime('%m%d%y')}"
        inv_text = f"<b>TEG Invoice#:</b> {inv_no}"
        date_text = f"<b>Date:</b> {today.strftime('%m-%d-%Y')}"

        p_invoice_left = Paragraph(inv_text, addr_style)
        p_invoice_right = Paragraph(date_text, addr_style)

        # --- Measure header block height so we can set topMargin correctly ---
        available_width = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN
        p_to = Paragraph(to_txt, addr_style)
        w_to, h_to = p_to.wrap(available_width * 0.48, 1000)
        p_from = Paragraph(from_txt, addr_style)
        w_from, h_from = p_from.wrap(available_width * 0.48, 1000)

        # measure invoice heights (approx left 60% / right 40%)
        w_inv_left, h_inv_left = p_invoice_left.wrap(available_width * 0.6, 1000)
        w_inv_right, h_inv_right = p_invoice_right.wrap(available_width * 0.4, 1000)
        h_invoice = max(h_inv_left, h_inv_right)

        # header total height = logo + gap + invoice height + gap + max(addr heights) + separator gap
        GAP_AFTER_LOGO = 8
        GAP_BETWEEN_INVOICE_AND_ADDR = 6
        GAP_BEFORE_SEPARATOR = 6
        measured_header_height = logo_h + GAP_AFTER_LOGO + h_invoice + GAP_BETWEEN_INVOICE_AND_ADDR + max(h_to, h_from) + GAP_BEFORE_SEPARATOR

        # safety padding above header content
        SAFETY_PADDING = 18
        top_margin_value = measured_header_height + SAFETY_PADDING

        # --- Footer configuration ---
        FOOTER_H = 56             # footer height in points (adjust if needed)
        FOOTER_BG = colors.HexColor("#1e9ad6")
        FOOTER_TEXT_COLOR = colors.white
        FOOTER_PADDING_X = 12      # left/right padding inside footer
        SAFETY_BOTTOM_PAD = 12
        # ensure bottom margin reserves space for footer (so body won't overlap)
        bottom_margin_value = max(BOTTOM_MARGIN, FOOTER_H + SAFETY_BOTTOM_PAD)

        # create document with adequate top & bottom margins
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=LEFT_MARGIN, rightMargin=RIGHT_MARGIN,
            topMargin=top_margin_value, bottomMargin=bottom_margin_value
        )

        elems = []

        # --- build table data (header + rows) with Sln ---
        data = [[
            "Sln", "Order#", "Received Date", "Lender Name", "Escrow Name", "Processor Name", "State", "Completed Date", "Status"
        ]]
        for idx, o in enumerate(qs, start=1):
            data.append([
                str(idx),
                o.Order_Number,
                o.Received_Date.strftime('%b-%d-%Y') if getattr(o, 'Received_Date', None) else '',
                o.Lender_Name,
                o.Escrow_Name,
                o.Processor_Name,
                o.State,
                o.Completed_Date.strftime('%b-%d-%Y') if getattr(o, 'Completed_Date', None) else '',
                o.Status,
            ])

        table = Table(data, repeatRows=1)
        tbl_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f0f0')),
            ('BOX', (0, 0), (-1, -1), 0.25, colors.grey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ])
        table.setStyle(tbl_style)
        elems.append(table)

        # --- header drawing function (repeats on every page) ---
        def header(canvas, doc_obj):
            canvas.saveState()
            try:
                canvas.setAuthor("The Einfach Group, LLC")
                canvas.setTitle("Invoice Export")
                canvas.setSubject("Invoice Export")
                canvas.setCreator("Invoice Export System")
            except Exception:
                pass

            # draw starting y from top of page with small top padding
            top_padding = 18
            y_start = PAGE_HEIGHT - top_padding

            # draw logo centered (if available)
            if logo_reader:
                x_logo = LEFT_MARGIN + (doc_obj.width - logo_w) / 2.0
                y_logo = y_start - logo_h  # top-align logo under top padding
                try:
                    canvas.drawImage(logo_reader, x_logo, y_logo, width=logo_w, height=logo_h, preserveAspectRatio=True, mask='auto')
                except Exception as e:
                    print("Header logo draw error:", e)
            else:
                y_logo = y_start

            # --- draw invoice row (left: TEG Invoice#, right: Date) just below logo ---
            # measure/wrap again for safety
            w_inv_left_local, h_inv_left_local = p_invoice_left.wrap(doc_obj.width * 0.6, doc_obj.topMargin)
            w_inv_right_local, h_inv_right_local = p_invoice_right.wrap(doc_obj.width * 0.4, doc_obj.topMargin)
            h_invoice_local = max(h_inv_left_local, h_inv_right_local)

            # y position: start a small gap below logo
            y_invoice_top = y_logo - GAP_AFTER_LOGO
            # draw left invoice text
            p_invoice_left.drawOn(canvas, LEFT_MARGIN, y_invoice_top - h_inv_left_local)
            # draw right date text (right aligned within page content width)
            x_right_pos = LEFT_MARGIN + doc_obj.width - w_inv_right_local
            p_invoice_right.drawOn(canvas, x_right_pos, y_invoice_top - h_inv_right_local)

            # --- Now compute addresses block top: put addresses below the invoice row with a small gap ---
            y_addr_top = y_invoice_top - h_invoice_local - GAP_BETWEEN_INVOICE_AND_ADDR

            # draw To (left)
            w_to_local, h_to_local = p_to.wrap(available_width * 0.48, measured_header_height)
            p_to.drawOn(canvas, LEFT_MARGIN, y_addr_top - h_to_local)

            # draw From (right)
            w_from_local, h_from_local = p_from.wrap(available_width * 0.48, measured_header_height)
            x_from = LEFT_MARGIN + available_width * 0.60 + 10
            p_from.drawOn(canvas, x_from, y_addr_top - h_from_local)

            # separator line under header
            sep_y = y_addr_top - max(h_to_local, h_from_local) - GAP_BEFORE_SEPARATOR
            canvas.setStrokeColor(colors.grey)
            canvas.setLineWidth(0.5)
            canvas.line(LEFT_MARGIN, sep_y, LEFT_MARGIN + available_width, sep_y)

            canvas.restoreState()

        # --- prepare footer Paragraphs (white text) ---
        footer_style = ParagraphStyle(
            name='footer_style',
            parent=styles['Normal'],
            fontSize=9,
            leading=11,
            textColor=FOOTER_TEXT_COLOR,
            leftIndent=0,
        )
        p_to_footer = Paragraph("<b>To:</b><br/>" + "<br/>".join([x for x in to_lines if x]), footer_style)
        p_from_footer = Paragraph("<b>From:</b><br/>" + "<br/>".join([x for x in from_lines if x]), footer_style)

        # Footer drawing function: full width colored band + left/right text inside margins
        def footer(canvas, doc_obj):
            canvas.saveState()
            # draw full-width background rectangle at page bottom
            rect_x = 0
            rect_y = 0
            rect_w = PAGE_WIDTH
            rect_h = FOOTER_H
            canvas.setFillColor(FOOTER_BG)
            canvas.setStrokeColor(FOOTER_BG)
            canvas.rect(rect_x, rect_y, rect_w, rect_h, fill=1, stroke=0)

            inner_width_local = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN
            mid_gap = 48
            available_for_cols = inner_width_local - mid_gap
            col_width = max((available_for_cols / 2.0) - FOOTER_PADDING_X, 10)

            w_to_f, h_to_f = p_to_footer.wrap(col_width, rect_h)
            w_from_f, h_from_f = p_from_footer.wrap(col_width, rect_h)

            vpad = max((rect_h - max(h_to_f, h_from_f)) / 2.0, 2)

            x_left = LEFT_MARGIN + 6
            y_left = rect_y + vpad
            p_to_footer.drawOn(canvas, x_left, y_left)

            x_right = LEFT_MARGIN + (available_for_cols / 2.0) + mid_gap / 1.0 + 6
            y_right = rect_y + vpad
            p_from_footer.drawOn(canvas, x_right, y_right)

            canvas.restoreState()

        # page decorator calls both header and footer
        def _page_decorator(canvas, doc_obj):
            try:
                header(canvas, doc_obj)
            except Exception:
                pass
            footer(canvas, doc_obj)

        # build PDF using decorator so header+footer repeat on every page
        doc.build(elems, onFirstPage=_page_decorator, onLaterPages=_page_decorator)

        buffer.seek(0)
        resp = HttpResponse(buffer.read(), content_type='application/pdf')
        fname = f"invoices_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        resp['Content-Disposition'] = f'attachment; filename="{fname}"'
        return resp










        




    
    








        








    


    


