from django.shortcuts import render
from django.conf import settings
from django.contrib import messages

from django.shortcuts import render
from ultralytics import YOLO
import os

# Load YOLO model ONCE
MODEL_PATH = "best.pt"
model = YOLO(MODEL_PATH)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
UPLOAD_DIR = "static/uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def prediction(request):
    context = {}

    if request.method == "POST" and request.FILES.get("image"):
        image = request.FILES["image"]

        if not allowed_file(image.name):
            context["error"] = "Only JPG, JPEG, PNG images are allowed"
            return render(request, "index.html", context)

        image_path = os.path.join(UPLOAD_DIR, image.name)

        # Save image
        with open(image_path, "wb+") as destination:
            for chunk in image.chunks():
                destination.write(chunk)

        # YOLO prediction (FILE PATH ONLY)
        results = model.predict(
            source=os.path.abspath(image_path),
            device="cpu",
            verbose=False
        )

        r = results[0]
        cls_id = int(r.probs.top1)

        context.update({
            "prediction": r.names[cls_id],
            "confidence": f"{float(r.probs.top1conf)*100:.2f}",
            "image": image.name
        })

    return render(request, "users/prediction.html", context)


# ------------------------- VIEW DATASET -------------------------
# def ViewDataset(request):
#     try:
#         dataset_path = os.path.join(settings.MEDIA_ROOT, 'gas_sensor_10000.csv')
#         df = pd.read_csv(dataset_path, nrows=100)
#         return render(request, 'users/viewData.html', {'data': df.to_html(classes="table table-striped", index=False)})
#     except Exception as e:
#         logger.error(f"Failed to load dataset: {e}")
#         messages.error(request, f"Failed to load dataset: {e}")
#         return redirect("adminhome")

# ------------------------- USER REGISTRATION -------------------------
import logging

logger = logging.getLogger(__name__)

from . models import UserRegistrationModel
def UserRegisterActions(request):
    if request.method == 'POST':
        try:
            user = UserRegistrationModel(
                name=request.POST['name'],
                loginid=request.POST['loginid'],
                password=request.POST['password'],
                mobile=request.POST['mobile'],
                email=request.POST['email'],
                status='waiting'
            )
            user.save()
            messages.success(request, "Registration successful! Please wait for activation.")
        except Exception as e:
            logger.error(f"User registration failed: {e}")
            messages.error(request, f"Registration failed: {e}")
    return render(request, 'UserRegistrations.html')

# ------------------------- USER LOGIN -------------------------
def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            if user.status != "activated":
                messages.warning(request, "Your account is not activated yet.")
                return render(request, 'UserLogin.html')

            request.session['id'] = user.id
            request.session['loggeduser'] = user.name
            request.session['loginid'] = loginid
            request.session['email'] = user.email
            messages.success(request, f"Welcome back, {user.name}!")
            return render(request, 'users/UserHomePage.html')

        except UserRegistrationModel.DoesNotExist:
            messages.error(request, 'Invalid login credentials.')

    return render(request, 'UserLogin.html')


def UserHome(request):
    return render(request, 'users/UserHomePage.html', {})


def index(request):
    return render(request,"index.html")
# In your_app/views.py

from django.shortcuts import render, redirect

def upload_data_view(request):
    # Logic for displaying the upload form and handling file upload
    return render(request, 'users/upload_data.html', {})