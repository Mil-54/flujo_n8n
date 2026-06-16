import cv2
import numpy as np
import os

# Rutas a los clasificadores de OpenCV (incluidos con opencv-python)
_CV2_DATA = os.path.join(os.path.dirname(cv2.__file__), 'data')
FACE_CASCADE_PATH  = os.path.join(_CV2_DATA, 'haarcascade_frontalface_default.xml')
SMILE_CASCADE_PATH = os.path.join(_CV2_DATA, 'haarcascade_smile.xml')
EYE_CASCADE_PATH   = os.path.join(_CV2_DATA, 'haarcascade_eye.xml')


def detect_emotion(image_path):
    """
    Detecta la emoción en una imagen usando clasificadores Haar de OpenCV.
    Retorna:
        - processed_image_path (str): Imagen con detecciones dibujadas.
        - emotion_label (str): Emoción detectada.
    """
    face_cascade  = cv2.CascadeClassifier(FACE_CASCADE_PATH)
    smile_cascade = cv2.CascadeClassifier(SMILE_CASCADE_PATH)
    eye_cascade   = cv2.CascadeClassifier(EYE_CASCADE_PATH)

    image = cv2.imread(image_path)
    if image is None:
        return None, "Error al cargar la imagen"

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # ── Detectar rostros ──────────────────────────────────────
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60)
    )

    if len(faces) == 0:
        # Intento con parámetros más permisivos
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.05,
            minNeighbors=3,
            minSize=(40, 40)
        )

    if len(faces) == 0:
        output_path = _save_processed(image, image_path)
        return output_path, "No se detectó rostro 🤔"

    emotion_label = "Neutral 😐"

    for (fx, fy, fw, fh) in faces:
        # Dibujar rectángulo del rostro
        cv2.rectangle(image, (fx, fy), (fx + fw, fy + fh), (37, 99, 235), 2)

        face_gray  = gray[fy:fy + fh, fx:fx + fw]
        face_color = image[fy:fy + fh, fx:fx + fw]

        # ── Zona de ojos (tercio superior del rostro) ─────────
        eye_roi_gray = face_gray[0:int(fh * 0.5), :]
        eyes = eye_cascade.detectMultiScale(eye_roi_gray, scaleFactor=1.1, minNeighbors=4)

        for (ex, ey, ew, eh) in eyes[:2]:
            cv2.rectangle(face_color, (ex, ey), (ex + ew, ey + eh), (16, 163, 74), 1)

        # ── Zona de sonrisa (mitad inferior del rostro) ───────
        smile_roi_y = int(fh * 0.55)
        smile_roi   = face_gray[smile_roi_y:, :]

        smiles = smile_cascade.detectMultiScale(
            smile_roi,
            scaleFactor=1.7,
            minNeighbors=22,
            minSize=(int(fw * 0.25), int(fh * 0.10))
        )

        has_smile = len(smiles) > 0

        # ── Análisis de apertura ocular (sorpresa) ────────────
        surprised = False
        if len(eyes) >= 2:
            eye_areas = [ew * eh for (_, _, ew, eh) in eyes[:2]]
            avg_eye_area = sum(eye_areas) / len(eye_areas)
            face_area    = fw * fh
            # Hacemos más estricta la detección de sorpresa (de 0.030 a 0.045)
            if avg_eye_area / face_area > 0.045:
                surprised = True

        # ── Clasificación ─────────────────────────────────────
        if has_smile:
            # Si hay sonrisa, es casi seguro Feliz, a menos que la sorpresa sea extrema
            if surprised and (avg_eye_area / face_area > 0.055):
                 emotion_label = "Sorprendido 😮"
            else:
                 emotion_label = "Feliz 😊"
            
            for (sx, sy, sw, sh) in smiles:
                cv2.rectangle(
                    face_color,
                    (sx, smile_roi_y + sy),
                    (sx + sw, smile_roi_y + sy + sh),
                    (220, 38, 38), 1
                )
        elif len(eyes) > 0 and surprised:
            emotion_label = "Sorprendido 😮"
        else:
            emotion_label = "Neutral 😐"

        # ── Etiqueta sobre el rostro ──────────────────────────
        label_text = emotion_label.split(' ')[0]   # sin emoji para OpenCV
        cv2.putText(
            image, label_text,
            (fx, fy - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7,
            (37, 99, 235), 2, cv2.LINE_AA
        )

        break  # Procesar solo el primer rostro detectado

    output_path = _save_processed(image, image_path)
    return output_path, emotion_label


def _save_processed(image, original_path):
    """Guarda la imagen procesada y retorna su ruta."""
    base, ext = os.path.splitext(original_path)
    output_path = f"{base}_processed{ext}"
    cv2.imwrite(output_path, image)
    return output_path
