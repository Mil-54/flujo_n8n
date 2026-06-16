from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
from fastapi.middleware.cors import CORSMiddleware
import os
import signal
import asyncio
import requests
import io
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Credit Card Default Prediction API")

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define the input data structure (23 features)
class PredictionInput(BaseModel):
    LIMIT_BAL: float
    SEX: int
    EDUCATION: int
    MARRIAGE: int
    AGE: int
    PAY_0: int
    PAY_2: int
    PAY_3: int
    PAY_4: int
    PAY_5: int
    PAY_6: int
    BILL_AMT1: float
    BILL_AMT2: float
    BILL_AMT3: float
    BILL_AMT4: float
    BILL_AMT5: float
    BILL_AMT6: float
    PAY_AMT1: float
    PAY_AMT2: float
    PAY_AMT3: float
    PAY_AMT4: float
    PAY_AMT5: float
    PAY_AMT6: float

# Placeholder for model and scaler
model = None
scaler = None

@app.on_event("startup")
def load_model():
    global model, scaler
    try:
        model = joblib.load('model.joblib')
        scaler = joblib.load('scaler.joblib')
        print("Model and Scaler loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}. Please ensure train_model.py has been run.")

# Servir archivos estáticos (css, js, etc)
app.mount("/static", StaticFiles(directory="."), name="static")

@app.get("/")
def read_root():
    return FileResponse("index.html")

@app.post("/shutdown")
async def shutdown():
    print("Shutdown requested...")
    # Delay to allow response to be sent
    asyncio.create_task(shutdown_after_delay())
    return {"message": "Server is shutting down..."}

async def shutdown_after_delay():
    await asyncio.sleep(1)
    os.kill(os.getpid(), signal.SIGINT)

@app.post("/predict")
def predict(data: PredictionInput):
    if model is None or scaler is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Please run the training script first.")

    # Regla de negocio: no otorgar crédito a personas mayores de 80 años
    if data.AGE >= 80:
        return {
            "default_prediction": 1,
            "probability": 1.0,
            "reason": "Crédito denegado: el solicitante supera la edad máxima permitida de 80 años."
        }

    # Prepare input data
    input_list = [
        data.LIMIT_BAL, data.SEX, data.EDUCATION, data.MARRIAGE, data.AGE,
        data.PAY_0, data.PAY_2, data.PAY_3, data.PAY_4, data.PAY_5, data.PAY_6,
        data.BILL_AMT1, data.BILL_AMT2, data.BILL_AMT3, data.BILL_AMT4, data.BILL_AMT5, data.BILL_AMT6,
        data.PAY_AMT1, data.PAY_AMT2, data.PAY_AMT3, data.PAY_AMT4, data.PAY_AMT5, data.PAY_AMT6
    ]
    
    # Scaling
    scaled_data = scaler.transform([input_list])
    
    # Prediction
    prediction = model.predict(scaled_data)
    probability = model.predict_proba(scaled_data)[:, 1]
    
    return {
        "default_prediction": int(prediction[0]),
        "probability": float(probability[0])
    }

# In-memory storage for chat states
chat_states = {}

TOKEN = "8526094879:AAFc3g7aT3ZDMKr-iPAItTuwcHs7D5Gemd8"
TELEGRAM_API = f"https://api.telegram.org/bot{TOKEN}"
EMOTION_API = "http://172.17.0.1:8080/api/predict/emotion"

@app.get("/state/{chat_id}")
def get_state(chat_id: str):
    return chat_states.get(chat_id, {})

@app.post("/state/{chat_id}")
def save_state(chat_id: str, data: dict):
    chat_states[chat_id] = data
    return {"status": "success"}

@app.delete("/state/{chat_id}")
def delete_state(chat_id: str):
    if chat_id in chat_states:
        del chat_states[chat_id]
    return {"status": "deleted"}

@app.post("/telegram-webhook")
async def telegram_webhook(update: dict):
    # 1. Extraer datos del update de Telegram
    chat_id = None
    user_text = ""
    is_callback = False
    callback_data = ""
    callback_query_id = None
    has_photo = False
    photo_file_id = None

    if "callback_query" in update:
        is_callback = True
        callback_query_id = update["callback_query"]["id"]
        callback_data = update["callback_query"].get("data", "")
        chat_id = str(update["callback_query"]["message"]["chat"]["id"])
        user_text = callback_data
        
        # Responder callback de inmediato para detener el spinner en Telegram
        requests.post(f"{TELEGRAM_API}/answerCallbackQuery", json={"callback_query_id": callback_query_id})
    elif "message" in update:
        chat_id = str(update["message"]["chat"]["id"])
        if "photo" in update["message"] and len(update["message"]["photo"]) > 0:
            has_photo = True
            photo_file_id = update["message"]["photo"][-1]["file_id"]
            user_text = update["message"].get("caption", "emocion").lower()
        else:
            user_text = update["message"].get("text", "").strip()

    if not chat_id:
        return {"status": "ignored"}

    state = chat_states.get(chat_id, {})
    
    # 2. Manejo de comandos de inicio / menú principal
    start_keywords = ["/start", "hola", "menu", "opciones", "empezar", "comenzar"]
    if user_text.lower() in start_keywords:
        if chat_id in chat_states:
            del chat_states[chat_id]
        
        menu_markup = {
            "inline_keyboard": [
                [
                    {"text": "💰 Crédito", "callback_data": "credit"},
                    {"text": "😊 Emoción", "callback_data": "emotion"}
                ]
            ]
        }
        send_telegram_message(chat_id, "👋 ¡Hola! Soy tu asistente de IA.\n\n¿Qué deseas hacer hoy?\n\nEscríbeme lo que necesitas:\n• \"Quiero analizar mi crédito\"\n• \"Analiza mi emoción\" (luego envía una foto)\n\nO pulsa un botón:", menu_markup)
        return {"status": "ok"}

    # 3. Flujo si el mensaje tiene una foto (análisis de emoción facial)
    # Evaluamos primero la foto para evitar que el caption "emocion" dispare de nuevo el prompt de instrucción
    if has_photo:
        if chat_id in chat_states:
            del chat_states[chat_id]
            
        send_telegram_message(chat_id, "⏳ Procesando tu imagen...")
        try:
            # Obtener archivo de Telegram
            file_info = requests.get(f"{TELEGRAM_API}/getFile", params={"file_id": photo_file_id}).json()
            file_path = file_info["result"]["file_path"]
            
            # Descargar archivo binario
            photo_data = requests.get(f"https://api.telegram.org/file/bot{TOKEN}/{file_path}").content
            
            # Enviar a Django Emociones
            files = {"image": ("photo.jpg", photo_data, "image/jpeg")}
            django_res = requests.post(EMOTION_API, files=files).json()
            label = django_res.get("label", "Desconocida")
            processed_url = django_res["processed_url"]
            
            # Descargar procesada
            processed_data = requests.get(processed_url).content
            
            # Enviar de vuelta a Telegram
            photo_file = io.BytesIO(processed_data)
            photo_file.name = "result.jpg"
            requests.post(
                f"{TELEGRAM_API}/sendPhoto",
                data={"chat_id": chat_id, "caption": f"🎭 *Emoción detectada:* {label}\n\n_Análisis por Emociones IA_", "parse_mode": "Markdown"},
                files={"photo": photo_file}
            )
        except Exception as e:
            send_telegram_message(chat_id, f"❌ Ocurrió un error al procesar tu foto: {str(e)}")
        return {"status": "ok"}

    # 4. Flujo de crédito interactivo
    if callback_data == "credit" or state.get("type") == "credit":
        if not state or callback_data == "credit":
            chat_states[chat_id] = {
                "type": "credit",
                "step": 1,
                "limit_bal": None,
                "age": None,
                "sex": None,
                "education": None,
                "marriage": None
            }
            send_telegram_message(chat_id, "💰 *Evaluación de Crédito IA*\n\nComencemos con unas preguntas de perfilamiento.\n\n1️⃣ ¿Cuál es tu límite de crédito aprobado o deseado en USD?\\n\\n_Escribe solo el número (ejemplo: 50000)_")
            return {"status": "ok"}
            
        step = state.get("step")
        
        if step == 1:
            try:
                val = float(user_text)
                if val <= 0:
                    raise ValueError()
            except ValueError:
                send_telegram_message(chat_id, "⚠️ Por favor, ingresa un límite de crédito válido (solo números, mayor a 0):")
                return {"status": "ok"}
            
            state["limit_bal"] = val
            state["step"] = 2
            send_telegram_message(chat_id, "2️⃣ ¿Cuál es tu edad?\n\n_Escribe solo el número (ejemplo: 30)_")
            return {"status": "ok"}
            
        elif step == 2:
            try:
                val = int(user_text)
                if val < 18 or val > 100:
                    raise ValueError()
            except ValueError:
                send_telegram_message(chat_id, "⚠️ Por favor, ingresa una edad válida (entre 18 y 100 años):")
                return {"status": "ok"}
                
            state["age"] = val
            state["step"] = 3
            sex_markup = {
                "inline_keyboard": [
                    [
                        {"text": "🙋‍♂️ Masculino", "callback_data": "sex_1"},
                        {"text": "🙋‍♀️ Femenino", "callback_data": "sex_2"}
                    ]
                ]
            }
            send_telegram_message(chat_id, "3️⃣ Selecciona tu género:", sex_markup)
            return {"status": "ok"}
            
        elif step == 3:
            if not callback_data.startswith("sex_"):
                send_telegram_message(chat_id, "⚠️ Por favor, selecciona una opción de género usando los botones:")
                return {"status": "ok"}
                
            state["sex"] = int(callback_data.split("_")[1])
            state["step"] = 4
            edu_markup = {
                "inline_keyboard": [
                    [
                        {"text": "🎓 Posgrado", "callback_data": "edu_1"},
                        {"text": "🏫 Universidad", "callback_data": "edu_2"}
                    ],
                    [
                        {"text": "📖 Preparatoria", "callback_data": "edu_3"},
                        {"text": "💼 Otro / Técnico", "callback_data": "edu_4"}
                    ]
                ]
            }
            send_telegram_message(chat_id, "4️⃣ Selecciona tu nivel educativo:", edu_markup)
            return {"status": "ok"}
            
        elif step == 4:
            if not callback_data.startswith("edu_"):
                send_telegram_message(chat_id, "⚠️ Por favor, selecciona tu nivel educativo usando los botones:")
                return {"status": "ok"}
                
            state["education"] = int(callback_data.split("_")[1])
            state["step"] = 5
            mar_markup = {
                "inline_keyboard": [
                    [
                        {"text": "💍 Casado/a", "callback_data": "mar_1"},
                        {"text": "🧍 Soltero/a", "callback_data": "mar_2"},
                        {"text": "🤝 Otro", "callback_data": "mar_3"}
                    ]
                ]
            }
            send_telegram_message(chat_id, "5️⃣ Selecciona tu estado civil:", mar_markup)
            return {"status": "ok"}
            
        elif step == 5:
            if not callback_data.startswith("mar_"):
                send_telegram_message(chat_id, "⚠️ Por favor, selecciona tu estado civil usando los botones:")
                return {"status": "ok"}
                
            state["marriage"] = int(callback_data.split("_")[1])
            
            send_telegram_message(chat_id, "⏳ *Analizando tu perfil crediticio con CreditGuard IA...*")
            
            # Construir payload para predicción
            pred_input = PredictionInput(
                LIMIT_BAL=state["limit_bal"],
                SEX=state["sex"],
                EDUCATION=state["education"],
                MARRIAGE=state["marriage"],
                AGE=state["age"],
                PAY_0=0, PAY_2=0, PAY_3=0, PAY_4=0, PAY_5=0, PAY_6=0,
                BILL_AMT1=15000.0, BILL_AMT2=14000.0, BILL_AMT3=13000.0,
                BILL_AMT4=12000.0, BILL_AMT5=11000.0, BILL_AMT6=10000.0,
                PAY_AMT1=1500.0, PAY_AMT2=1400.0, PAY_AMT3=1300.0,
                PAY_AMT4=1200.0, PAY_AMT5=1100.0, PAY_AMT6=1000.0
            )
            
            try:
                res = predict(pred_input)
                prob = res["probability"] * 100
                is_denied = res["default_prediction"] == 1
                
                if is_denied:
                    res_msg = f"⚠️ *CRÉDITO DENEGADO*\n\nProbabilidad de incumplimiento: *{prob:.1f}%*\n\nSe detectó alto riesgo de incumplimiento. Se aconseja regularizar tu estatus de pagos.\n\n_Análisis por CreditGuard IA_"
                else:
                    res_msg = f"✅ *CRÉDITO APROBADO*\n\nProbabilidad de incumplimiento: *{prob:.1f}%*\n\n💚 Comportamiento de pago de bajo riesgo y estable.\n\n_Análisis por CreditGuard IA_"
            except Exception as e:
                res_msg = f"❌ Ocurrió un error al procesar tu perfil: {str(e)}"
                
            send_telegram_message(chat_id, res_msg)
            if chat_id in chat_states:
                del chat_states[chat_id]
            return {"status": "ok"}

    # 5. Instrucción para análisis de emoción (cuando se solicita por primera vez en texto o botón)
    if callback_data == "emotion" or "emocion" in user_text.lower() or "foto" in user_text.lower():
        if chat_id in chat_states:
            del chat_states[chat_id]
        send_telegram_message(chat_id, "📸 *Análisis de Emoción*\n\nEnvíame una foto de tu rostro y detectaré tu emoción al instante. 🔒")
        return {"status": "ok"}

    # 6. Fallback no entendido
    menu_markup = {
        "inline_keyboard": [
            [
                {"text": "💰 Crédito", "callback_data": "credit"},
                {"text": "😊 Emoción", "callback_data": "emotion"}
            ]
        ]
    }
    send_telegram_message(chat_id, "🤔 No entendí tu mensaje.\n\nPuedes escribir o pulsar una de las opciones:", menu_markup)
    return {"status": "ok"}

def send_telegram_message(chat_id, text, reply_markup=None):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    requests.post(f"{TELEGRAM_API}/sendMessage", json=payload)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
