from django.db import models
from django.core.exceptions import ValidationError
from django import forms
from django.contrib.auth.hashers import make_password
from django.utils import timezone

# ضايل جدول فايل 
from django.db import models
from django.conf import settings

class Department(models.Model):
    dep_id = models.CharField(max_length=10, primary_key=True)
    dep_name = models.CharField(max_length=100)

    
    admin = models.ForeignKey(
        'AdminUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='departments'
    )

    def __str__(self):
        return self.dep_name



class UserBase(models.Model):
    USER_TYPES = [
        ('admin', 'Admin'),
        ('supervisor', 'Supervisor'),
        ('student', 'Student'),
    ]

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]

    user_id = models.CharField(max_length=9, primary_key=True, editable=False)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128, null=True)
    full_name = models.CharField(max_length=100, null=True)
    email = models.EmailField(null=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True)
    birthdate = models.DateField(null=True)
   
    user_type = models.CharField(max_length=20, choices=USER_TYPES, editable=False, null=True)

    class Meta:
        abstract = True
    def clean(self):
        if AdminUser.objects.filter(username=self.username).exclude(pk=self.pk).exists() or \
        Supervisor.objects.filter(username=self.username).exclude(pk=self.pk).exists() or \
        Student.objects.filter(username=self.username).exclude(pk=self.pk).exists():
            raise ValidationError(f"الاسم المستخدم '{self.username}' مكرر. الرجاء اختيار اسم مستخدم فريد.")



class AdminUser(UserBase):
    def save(self, *args, **kwargs):
        self.clean()
        if not self.user_id:
            last = AdminUser.objects.order_by('-user_id').first()
            next_id = 1
            if last:
                try:
                    next_id = int(last.user_id[3:]) + 1
                except:
                    pass
            self.user_id = f"ADM{str(next_id).zfill(6)}"

        if self.password and not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)


        self.user_type = 'admin'
        super().save(*args, **kwargs)
        
    def __str__(self):
        return self.full_name if self.full_name else self.username


class Supervisor(UserBase):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True)
    image = models.ImageField(upload_to='image/', null=True, blank=True)

    def __str__(self):
        return self.full_name if self.full_name else self.username

    def save(self, *args, **kwargs):
        self.clean()
        if not self.user_id:
            last = Supervisor.objects.order_by('-user_id').first()
            next_id = 1
            if last:
                try:
                    next_id = int(last.user_id[3:]) + 1
                except:
                    pass
            self.user_id = f"SUP{str(next_id).zfill(6)}"

        if self.password and not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)

        self.user_type = 'supervisor'
        super().save(*args, **kwargs)




class Semester(models.Model):
    TERM_CHOICES = [
        (1, '1'),
        (2, '2'),
    ]

    year = models.IntegerField()
    term = models.IntegerField(choices=TERM_CHOICES)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['year', 'term'], name='unique_year_term')
        ]

    def __str__(self):
        return f" {self.year}{self.get_term_display()} "

class Project(models.Model):
    TECH_CHOICES = [
        ('web', 'Web Development'),
        ('mobile', 'Mobile Applications'),
        ('ai', 'Artificial Intelligence'),
        ('cybersecurity', 'Cybersecurity'),
        ('datascience', 'Data Science'),
        ('game', 'Game Development'),
        ('other', 'Other'),
    ]

    APPROVAL_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    GRADE_CHOICES = [
         ('A', 'A'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B', 'B'),
        ('B-', 'B-'),
        ('C+', 'C+'),
        ('C', 'C'),
        ('C-', 'C-'),
        ('D+', 'D+'),
        ('D', 'D'),
        
        ('F', 'F'),
    ]

    project_id = models.CharField(max_length=9, primary_key=True, editable=False)
    project_title = models.CharField(max_length=200, null=True)
    semester = models.ForeignKey('Semester', on_delete=models.SET_NULL, null=True)
    abstract = models.TextField(null=True)
    tech_used_type = models.CharField(max_length=100, choices=TECH_CHOICES, null=True)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, null=True)
    supervisor = models.ForeignKey('Supervisor', on_delete=models.SET_NULL, null=True)
    department = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True)
    approved = models.CharField(
        max_length=10,
        choices=APPROVAL_CHOICES,
        default='pending',
    )

    def save(self, *args, **kwargs):
        if not self.project_id:
            last = Project.objects.order_by('-project_id').first()
            next_id = 1
            if last:
                next_id = int(last.project_id) + 1
            self.project_id = str(next_id).zfill(9)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.project_title


class File(models.Model):
    project = models.ForeignKey('Project', on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='project_files/')

    class Meta:
        unique_together = ('project', 'file') 

    def __str__(self):
        return f"File for project: {self.project.project_title}"

    

class Student(UserBase):
    supervisor = models.ForeignKey(Supervisor, on_delete=models.SET_NULL, null=True, blank=True)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True)

    def save(self, *args, **kwargs):
        self.clean()
        if not self.user_id:
            last = Student.objects.order_by('-user_id').first()
            next_id = 1
            if last:
                try:
                    next_id = int(last.user_id[3:]) + 1
                except:
                    pass
            self.user_id = f"STU{str(next_id).zfill(6)}"

        if self.password and not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)

        self.user_type = 'student'
        super().save(*args, **kwargs)


#  هون بتاكد انه ال يوزر نيم مش مكرر 
class UserBaseForm(forms.ModelForm):
    class Meta:
        model = UserBase
        fields = '__all__'

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if AdminUser.objects.filter(username=username).exists() or \
           Supervisor.objects.filter(username=username).exists() or \
           Student.objects.filter(username=username).exists():
            raise forms.ValidationError(f"الاسم المستخدم '{username}' مكرر. الرجاء اختيار اسم مستخدم فريد.")
        return username


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['username', 'full_name', 'email', 'gender', 'birthdate', 'department', 'supervisor', 'project']

    project = forms.ModelChoiceField(queryset=Project.objects.all(), empty_label="اختر مشروعًا", to_field_name="project_title")

    
class Notification(models.Model):
    user = models.ForeignKey('Supervisor',on_delete=models.CASCADE,related_name='notifications')
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.message}"
    
