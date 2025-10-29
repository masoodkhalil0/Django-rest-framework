from django.db import models

# Create your models here.
class student(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField(default=18)
    address = models.CharField(max_length=200, null=True, blank=True)
    father_name = models.CharField(max_length=100)
    

class category(models.Model):
    name = models.CharField(max_length=100)  

class book(models.Model):
    title = models.CharField(max_length=200)
    category = models.ForeignKey(category, on_delete=models.CASCADE)


class Excelfileupload(models.Model):
    Excelfileupload = models.FileField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Upload {self.id} - {self.uploaded_at}"