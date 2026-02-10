from django.db import models

class trapImage(models.Model):
    id = models.AutoField(primary_key = True)
    count = models.IntegerField()
    timestamp = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to="images/")
