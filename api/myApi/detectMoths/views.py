from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import os
from django.conf import settings
from .models import trapImage
from .detect import model
from django.core.files.storage import default_storage
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .serializers import trapImageSerializer

@csrf_exempt
def uploadView(request):
   
    print("here")
    if request.method != "POST":
        return JsonResponse({"error":"POST request required"}, status= 400)
    if "image" not in request.FILES: 
        return JsonResponse({"error": "No image was provided"}, status = 400)
    
    image_file = request.FILES["image"]
    file_path = default_storage.save(image_file.name, image_file)
    print(file_path)

    #MODEL DETECTION
    full_path = os.path.join (settings.MEDIA_ROOT, file_path)
   
    results = model(full_path)

    #Counting
    boxes = results[0].boxes
    count = len(boxes)

    detections = []
    for box in boxes:
        x1, y1, x2,y2 = box.xyxy[0].tolist()
        conf = float(box.conf[0])
        detections.append({
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "confidence": conf,
            })
    trapImage.objects.create(
    image= image_file,
    count=count)

    return JsonResponse({
        "count": count,
        "detections": detections,
        "image_path": file_path
        })

@api_view(["GET"])
def trap_data(request):
    moths= trapImage.objects.all()
    serializer = trapImageSerializer(moths, many=True)
    return Response(serializer.data)