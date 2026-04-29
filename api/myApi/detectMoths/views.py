from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import AllowAny
import requests
from django.http import JsonResponse
import os
from django.conf import settings
from .models import trapImage
from .detect import model
from django.core.files.storage import default_storage
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from .serializers import trapImageSerializer
from django.contrib.auth import authenticate, login
from django.core.mail import send_mail
from .services import calculate_outbreak_risk
from dotenv import load_dotenv
import cv2

load_dotenv()

def fetch_current_weather():
 
    url = f"http://api.openweathermap.org/data/2.5/weather?q=Harare,zw&APPID={os.getenv('API_KEY')}&units=metric"
    
    try:
        response = requests.get(url)
        data = response.json()
        return {
            "temp": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "wind_direction": data["wind"]["deg"]
        }
    except Exception as e:
        print(f"Error fetching weather: {e}")
        return {"temp": None, "humidity": None, "wind_speed": None, "wind_direction": None}
    
""" @csrf_exempt
def uploadView(request):
   
    print("Starting")
    if request.method != "POST":
        return JsonResponse({"error":"POST request required"}, status= 400)
    if "image" not in request.FILES: 
        return JsonResponse({"error": "No image was provided"}, status = 400)
    
    image_file = request.FILES["image"]
    file_path = default_storage.save(image_file.name, image_file)
    print(file_path)

    #MODEL DETECTION
    full_path = os.path.join (settings.MEDIA_ROOT, file_path)
   
    results = model(full_path, conf=0.7, iou=0.6)
    weather = fetch_current_weather()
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
    count=count,
    temperature = weather["temp"],
    humidity=weather["humidity"],
    wind_speed=weather["wind_speed"],
    wind_direction=weather["wind_direction"]
    )
    
    

    return JsonResponse({
        "count": count,
        "detections": detections,
        "image_path": file_path
        })
"""
@csrf_exempt
def uploadView(request):
    print("Starting")
    if request.method != "POST":
        return JsonResponse({"error":"POST request required"}, status= 400)
    if "image" not in request.FILES: 
        return JsonResponse({"error": "No image was provided"}, status = 400)
    
    image_file = request.FILES["image"]
    file_path = default_storage.save(image_file.name, image_file)
    print(file_path)

    full_path = os.path.join(settings.MEDIA_ROOT, file_path)
   
    # --- NEW: OPENCV CONTRAST ENHANCEMENT ---
    # 1. Read the image using OpenCV
    img = cv2.imread(full_path)
    
    # 2. Convert to LAB color space (separates brightness from color)
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l_channel, a, b = cv2.split(lab)
    
    # 3. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to the brightness channel
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    cl = clahe.apply(l_channel)
    
    # 4. Merge the channels back together and convert back to standard BGR
    merged = cv2.merge((cl, a, b))
    enhanced_img = cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)
    # ----------------------------------------

    # Pass the ENHANCED image array directly to YOLO (YOLOv8 accepts numpy arrays)
    # Lowered confidence to 0.1 to catch the blurry ones
    results = model(enhanced_img, conf=0.1, iou=0.6)
    
    weather = fetch_current_weather()
    
    #Counting
    boxes = results[0].boxes
    count = len(boxes)

    detections = []
    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0].tolist()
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
        count=count,
        temperature = weather["temp"],
        humidity=weather["humidity"],
        wind_speed=weather["wind_speed"],
        wind_direction=weather["wind_direction"]
    )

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

@api_view(["POST"])
@authentication_classes([]) # This is the key: it stops DRF from looking for CSRF
@permission_classes([AllowAny])
def LoginView(request):
    # Fix: use .get("key") with parentheses (), not brackets []
    username = request.data.get("username")
    password = request.data.get("password")
    
    user = authenticate(username=username, password=password)
    if user is not None:
        login(request, user)
        return Response({"message": "Login successful"})
    else:
        return Response({"error": "invalid credentials"}, status=401)
    
    
@api_view(["GET"])
def get_algorithmic_insight(request):
    insight = calculate_outbreak_risk()
    return Response(insight)