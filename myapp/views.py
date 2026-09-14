import json
import cv2
from django.http import HttpResponse
import indian_names
from django.shortcuts import render, redirect
from .models import User
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login ,logout

from django.shortcuts import render, redirect
from django.core.files.storage import FileSystemStorage
from .models import numberplate
from pathlib import Path
from django.contrib.auth.hashers import make_password


import re
import sys
import subprocess
import os
import random
from PIL import Image
from django.conf import settings
from django.core.mail import send_mail
import pytesseract
import imutils
import numpy as np
from django.contrib.auth import authenticate, login as auth_login
import random



def register(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        password = request.POST['password']
        
        # Name validation: only alphabets and spaces
        if not re.match(r'^[A-Za-z\s]+$', name):
            messages.error(request, 'Name can only contain alphabets and spaces.')
            return render(request, 'register.html')

        # Password validation: 8+ chars, upper, lower, special char
        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\W).{8,}$', password):
            messages.error(request, 'Password must be at least 8 characters long, include uppercase, lowercase, and a special character.')
            return render(request, 'register.html')

        # Check if user exists
        if User.objects.filter(username=email).exists():
            messages.error(request, 'Email already exists')
            # return redirect('/register')
            # return re(request, 'register.html')
        else:
            user = User.objects.create_user(username=email, password=password, first_name=name)
            user.save()
            messages.success(request, 'User registered successfully')
            return redirect('/')

    return render(request, 'register.html')






def password(request):
    return render(request, 'Password.html')

def forgotpassword(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        number = random.randint(1000,9999)
        
        
        if User.objects.filter(username=email).exists():
            send_mail( "Password Reset",f"Your OTP for password reset :{number}",settings.EMAIL_HOST_USER,[email],
    fail_silently=False,
)
            
            User.objects.filter(username=email).update(otp=number)
        else:
            messages.error(request, "Email doesn't exists")
        
        return redirect('/resetpage')
    
    # return render(request, 'Password.html')


def resetpage(request):
    return render(request,"reset.html")
    
    
def resetPassword(request):
      if request.method == 'POST':
        otp = request.POST.get('otp')
        password = request.POST.get('password')
        if User.objects.filter(otp=otp).exists():
            User.objects.filter(otp=otp).update(password=make_password(password))
            return redirect('/')
        else:
            messages.error(request, 'Incorrect OTP , please try again ')
        return redirect('resetpage')
          


def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Authenticate the user
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            # Log the user in
            auth_login(request, user)
            return redirect('index')
        else:
            # If login fails, display an error message
            messages.error(request, 'Invalid email or password')
            # return redirect('login')  # Reload the login page with the error message

    return render(request, 'login.html')





def signout(request):
    logout(request)
    return redirect('login')




@user_passes_test(lambda u: u.is_authenticated, login_url='login')
def detect(request):
    # if request.method == 'POST':
    #     # Get the uploaded file and other form data
    #     uploaded_file = request.FILES.get('file')
    #     userid = request.user.id
    #     name = request.user.username  # You can use any relevant value for 'name'
        
    #     if uploaded_file:
    #         # Save data to the database
    #         numberplate_instance = numberplate(
    #             file=uploaded_file,
    #             userid=userid,
    #             name=name
    #         )
    #         numberplate_instance.save()
    #         print(uploaded_file)
    #         # Redirect to a success page or return a success message
    #         return render(request, 'index.html', {'message': 'File uploaded successfully!'})

    return render(request, 'index.html')


 

def email(request):
    return render(request, 'email.html')





import easyocr

_ocr_reader = None

def get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        try:
            _ocr_reader = easyocr.Reader(['en'], gpu=False)
        except Exception as e:
            print("EasyOCR initialization warning:", e)
    return _ocr_reader


def extract_plate_text(image_path):
    """
    Extract alphanumeric vehicle plate string using Deep Learning OCR (EasyOCR)
    with border margin trimming and Tesseract fallback.
    """
    if not os.path.exists(image_path):
        return "N/A"

    # 1. Try Deep Learning OCR (EasyOCR)
    try:
        reader = get_ocr_reader()
        if reader:
            results = reader.readtext(image_path, detail=0, paragraph=False)
            if results:
                raw = ' '.join(results).strip().upper()
                clean = re.sub(r'[^A-Z0-9\s]', '', raw)
                clean = ' '.join(clean.split())
                if len(clean) >= 4:
                    return clean
    except Exception as e:
        print("EasyOCR Inference Warning:", e)

    # 2. Optimized Tesseract Fallback with inner crop (removes border line & 'IND' badge)
    try:
        img = cv2.imread(image_path)
        if img is not None:
            h, w = img.shape[:2]
            # Trim outer 4% border margin to eliminate 'I' / border artifacts
            crop_inner = img[int(h * 0.04):int(h * 0.96), int(w * 0.04):int(w * 0.96)]
            gray = cv2.cvtColor(crop_inner, cv2.COLOR_BGR2GRAY)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)

            custom_cfg = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            raw_tess = pytesseract.image_to_string(enhanced, config=custom_cfg).strip().upper()
            clean_tess = re.sub(r'[^A-Z0-9\s]', '', raw_tess)
            clean_tess = ' '.join(clean_tess.split())
            if len(clean_tess) >= 3:
                return clean_tess
    except Exception as e:
        print("Tesseract Fallback Warning:", e)

    return "DETECTED"



import time
from ultralytics import YOLO

_yolo_model = None

def get_yolo_model():
    global _yolo_model
    if _yolo_model is None:
        model_path = os.path.join(settings.BASE_DIR, 'myapp', 'ultralytics', 'yolo', 'v8', 'detect', 'best.pt')
        _yolo_model = YOLO(model_path)
    return _yolo_model


def detect_view(request):
    if request.method == 'POST' and 'file' in request.FILES:
        uploaded_file = request.FILES['file']

        # Save and normalize uploaded image format (JPEG, PNG, WEBP, etc.)
        detect_dir = os.path.join(settings.BASE_DIR, 'myapp', 'ultralytics', 'yolo', 'v8', 'detect')
        os.makedirs(detect_dir, exist_ok=True)
        temp_img_path = os.path.join(detect_dir, 'temp_file.jpg')
        try:
            pil_img = Image.open(uploaded_file).convert('RGB')
            pil_img.save(temp_img_path, 'JPEG', quality=95)
        except Exception:
            with open(temp_img_path, 'wb') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

        number_plate_dir = os.path.join(settings.BASE_DIR, 'myapp', 'static', 'images', 'captured_number_plates')
        os.makedirs(number_plate_dir, exist_ok=True)
        # Clear old cropped images
        for f in os.listdir(number_plate_dir):
            p = os.path.join(number_plate_dir, f)
            if os.path.isfile(p):
                try:
                    os.remove(p)
                except Exception:
                    pass

        image_file = 'no image'
        plate_text = 'No plate found'

        try:
            model = get_yolo_model()
            results = model.predict(source=temp_img_path, conf=0.25, verbose=False)

            if results and len(results[0].boxes) > 0:
                box = results[0].boxes[0]
                xyxy = box.xyxy[0].cpu().numpy().astype(int)
                x1, y1, x2, y2 = xyxy

                orig_cv = cv2.imread(temp_img_path)
                if orig_cv is not None:
                    h, w = orig_cv.shape[:2]
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w, x2), min(h, y2)
                    cropped_roi = orig_cv[y1:y2, x1:x2]

                    if cropped_roi.size > 0:
                        timestamp_name = f"{int(time.time())}.jpg"
                        cropped_save_path = os.path.join(number_plate_dir, timestamp_name)
                        cv2.imwrite(cropped_save_path, cropped_roi)
                        image_file = timestamp_name

                        # Module 4: Run OCR text recognition on cropped license plate
                        plate_text = extract_plate_text(cropped_save_path)
        except Exception as e:
            print("YOLO Inference Error:", e)

        # Module 5: Admin & Data Management - Save detection record to SQLite database
        user_instance = request.user if request.user.is_authenticated else None
        record = numberplate.objects.create(
            user=user_instance,
            name=request.user.get_full_name() or request.user.username if user_instance else "Guest",
            userid=str(request.user.id) if user_instance else "Anonymous",
            file=uploaded_file.name,
            cropped_image=image_file,
            plate_text=plate_text
        )

        data = {
            'image': image_file,
            'plate_text': plate_text,
            'record': record,
            'filename': uploaded_file.name,
        }

        return render(request, 'email.html', data)

    return render(request, 'email.html')


@user_passes_test(lambda u: u.is_authenticated, login_url='login')
def history_view(request):
    """
    Module 5: Admin & Data Management - View detection history records.
    Staff/admin users see all records, regular users see their own records.
    """
    if request.user.is_staff:
        records = numberplate.objects.all().order_by('-created_at')
    else:
        records = numberplate.objects.filter(user=request.user).order_by('-created_at')
    
    total_scans = records.count()
    return render(request, 'history.html', {'records': records, 'total_scans': total_scans})


@user_passes_test(lambda u: u.is_authenticated, login_url='login')
def delete_record(request, id):
    """Delete a scan record from data management."""
    if request.user.is_staff:
        record = numberplate.objects.filter(id=id).first()
    else:
        record = numberplate.objects.filter(id=id, user=request.user).first()

    if record:
        record.delete()
        messages.success(request, "Record deleted successfully.")
    return redirect('history')






