from django.db import models

class trapImage(models.Model):
    id = models.AutoField(primary_key = True)
    count = models.IntegerField()
    timestamp = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to="images/")
    temperature = models.DecimalField( max_digits=5, null= True ,decimal_places=2, default=0.00)
    humidity = models.FloatField(null=True, blank=True)
    wind_speed = models.FloatField(null = True, blank=True)
    wind_direction = models.IntegerField(null= True, blank=True)
    
    
