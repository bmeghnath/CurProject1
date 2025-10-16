from django.contrib import admin
from cur.models import Order,Profile

# Register your models here.

class OrderAdmin(admin.ModelAdmin):
  list_display = [ 'id', 'Order_Number','Received_Date','Lender_Name','Escrow_Name', 'Processor_Name', 'State', 'Completed_Date','Status','File_Worked_Date', 'Assign_To', 'Comment','Amount','Additional_Amount','created_at','update_at']

admin.site.register(Order,OrderAdmin)


class ProfileAdmin(admin.ModelAdmin):
  list_display = ['user','employee_number','designation','image','alternate_phone','state','zipcode','phone','city','county','alternate_email']
admin.site.register(Profile,ProfileAdmin)




