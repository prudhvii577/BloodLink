import decimal
import django.contrib.auth.models
import django.contrib.auth.validators
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth','0012_alter_user_first_name_max_length')]
    operations = [
        migrations.CreateModel(name='User',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('password',models.CharField(max_length=128,verbose_name='password')),
            ('last_login',models.DateTimeField(blank=True,null=True,verbose_name='last login')),
            ('is_superuser',models.BooleanField(default=False,help_text='Designates that this user has all permissions without explicitly assigning them.',verbose_name='superuser status')),
            ('username',models.CharField(error_messages={'unique':'A user with that username already exists.'},help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',max_length=150,unique=True,validators=[django.contrib.auth.validators.UnicodeUsernameValidator()],verbose_name='username')),
            ('first_name',models.CharField(blank=True,max_length=150,verbose_name='first name')),
            ('last_name',models.CharField(blank=True,max_length=150,verbose_name='last name')),
            ('email',models.EmailField(blank=True,max_length=254,verbose_name='email address')),
            ('is_staff',models.BooleanField(default=False,help_text='Designates whether the user can log into this admin site.',verbose_name='staff status')),
            ('is_active',models.BooleanField(default=True,help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.',verbose_name='active')),
            ('date_joined',models.DateTimeField(default=django.utils.timezone.now,verbose_name='date joined')),
            ('user_type',models.CharField(choices=[('donor','donor'),('hospital','hospital')],default='donor',max_length=8)),
            ('city',models.CharField(blank=True,max_length=100)),('blood_group',models.CharField(blank=True,choices=[(x,x) for x in ['O-','O+','A-','A+','B-','B+','AB-','AB+']],max_length=3)),
            ('last_donation',models.DateField(blank=True,null=True)),('hospital_name',models.CharField(blank=True,max_length=150)),('phone',models.CharField(blank=True,max_length=30)),
            ('groups',models.ManyToManyField(blank=True,help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',related_name='user_set',related_query_name='user',to='auth.group',verbose_name='groups')),
            ('user_permissions',models.ManyToManyField(blank=True,help_text='Specific permissions for this user.',related_name='user_set',related_query_name='user',to='auth.permission',verbose_name='user permissions'))],options={'verbose_name':'user','verbose_name_plural':'users','abstract':False},managers=[('objects',django.contrib.auth.models.UserManager())]),
        migrations.CreateModel(name='BloodRequest',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('title',models.CharField(max_length=200)),('hospital_name',models.CharField(max_length=150)),('city',models.CharField(max_length=100)),('blood_group',models.CharField(choices=[(x,x) for x in ['O-','O+','A-','A+','B-','B+','AB-','AB+']],max_length=3)),('component',models.CharField(choices=[(x,x) for x in ['Cryoprecipitate','Packed Red Cells','Plasma','Platelets','Whole Blood']],max_length=30)),('urgency',models.CharField(choices=[(x,x) for x in ['routine','urgent','emergency']],max_length=12)),('units_needed',models.DecimalField(decimal_places=2,max_digits=7)),('needed_by',models.DateField()),('imageUrl',models.URLField(blank=True,max_length=500)),('is_critical',models.BooleanField(default=False)),('contact_name',models.CharField(blank=True,max_length=120)),('contact_phone',models.CharField(blank=True,max_length=30)),('ward',models.CharField(blank=True,max_length=100)),('status',models.CharField(choices=[(x,x) for x in ['open','accepted','donated','closed','expired','cancelled']],default='open',max_length=12)),('first_accepted_at',models.DateTimeField(blank=True,null=True)),('created_at',models.DateTimeField(auto_now_add=True)),('hospital',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='blood_requests',to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name='Pledge',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('units',models.DecimalField(decimal_places=2,default=decimal.Decimal('1.00'),max_digits=7)),('status',models.CharField(choices=[(x,x) for x in ['pledged','donated','withdrawn']],default='pledged',max_length=12)),('blood_group',models.CharField(max_length=3)),('request_title',models.CharField(max_length=200)),('hospital_name',models.CharField(max_length=150)),('donated_at',models.DateTimeField(blank=True,null=True)),('created_at',models.DateTimeField(auto_now_add=True)),('donor',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='pledges',to=settings.AUTH_USER_MODEL)),('request',models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='pledges',to='core.bloodrequest'))],options={'constraints':[models.UniqueConstraint(fields=('request','donor'),name='one_pledge_per_request_donor')]})]
