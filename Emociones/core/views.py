from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os
from .ml.emotion_detector import detect_emotion as ml_detect_emotion


def index(request):
    return render(request, 'index.html')


def predict_emotion(request):
    if request.method == 'POST' and request.FILES.get('image'):
        myfile = request.FILES['image']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        uploaded_file_url = fs.url(filename)

        # Ruta absoluta para procesamiento
        file_path = os.path.join(settings.MEDIA_ROOT, filename)

        try:
            # Procesar imagen con modelo de Emoción
            processed_path, label = ml_detect_emotion(file_path)

            # Obtener URL de imagen procesada
            if processed_path:
                processed_filename = os.path.basename(processed_path)
                processed_url = fs.url(processed_filename)
            else:
                processed_url = uploaded_file_url
                label = label or "No se detectó emoción"

        except Exception as e:
            processed_url = uploaded_file_url
            label = f"Error al procesar: {str(e)}"

        return render(request, 'result.html', {
            'original_url': uploaded_file_url,
            'processed_url': processed_url,
            'label': label,
            'type': 'Emoción'
        })
    return render(request, 'index.html')


@csrf_exempt
def api_predict_emotion(request):
    if request.method == 'POST' and request.FILES.get('image'):
        myfile = request.FILES['image']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        uploaded_file_url = request.build_absolute_uri(fs.url(filename))

        file_path = os.path.join(settings.MEDIA_ROOT, filename)
        processed_path, label = ml_detect_emotion(file_path)

        if processed_path:
            processed_filename = os.path.basename(processed_path)
            processed_url = request.build_absolute_uri(fs.url(processed_filename))
        else:
            processed_url = uploaded_file_url
            label = "Error en procesamiento"

        return JsonResponse({
            'original_url': uploaded_file_url,
            'processed_url': processed_url,
            'label': label,
            'type': 'Emoción'
        })
    return JsonResponse({"error": "No image provided"}, status=400)
