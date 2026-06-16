"""
Bot de Telegram — MedicalAI & CreditGuard
Modo: Polling local (sin webhook, sin nube, sin n8n)
Requiere:
  - CreditGuard API corriendo en localhost:8000  (uvicorn main:app --port 8000)
  - Emociones API corriendo en  localhost:8080  (python manage.py runserver 0.0.0.0:8080)
"""

import logging
import os
import random
import tempfile

import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ── Configuración ────────────────────────────────────────────────────────────
BOT_TOKEN        = os.getenv("TELEGRAM_BOT_TOKEN", "TU_TOKEN_AQUI")
CREDITGUARD_URL  = os.getenv("CREDITGUARD_URL",  "http://localhost:8000/predict")
EMOTION_URL      = os.getenv("EMOTION_URL",      "http://localhost:8080/api/predict/emotion")

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ── /start ───────────────────────────────────────────────────────────────────
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [[
        InlineKeyboardButton("💰 CreditGuard",      callback_data="creditguard"),
        InlineKeyboardButton("😊 Análisis de Emoción", callback_data="emotion"),
    ]]
    await update.message.reply_text(
        "👋 Bienvenido al asistente de IA.\n\n"
        "Selecciona la acción que deseas realizar:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ── Botones inline ───────────────────────────────────────────────────────────
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    # ── CreditGuard ──────────────────────────────────────────────────────────
    if query.data == "creditguard":
        await query.edit_message_text("⏳ Generando y analizando perfil crediticio…")

        def rnd(a, b):
            return random.randint(a, b)

        data = {
            "LIMIT_BAL": float(rnd(10_000, 500_000)),
            "SEX":        rnd(1, 2),
            "EDUCATION":  rnd(1, 4),
            "MARRIAGE":   rnd(1, 3),
            "AGE":        rnd(21, 65),
            "PAY_0":  rnd(-1, 2), "PAY_2": rnd(-1, 2), "PAY_3": rnd(-1, 2),
            "PAY_4":  rnd(-1, 2), "PAY_5": rnd(-1, 2), "PAY_6": rnd(-1, 2),
            "BILL_AMT1": float(rnd(0, 80_000)), "BILL_AMT2": float(rnd(0, 80_000)),
            "BILL_AMT3": float(rnd(0, 80_000)), "BILL_AMT4": float(rnd(0, 80_000)),
            "BILL_AMT5": float(rnd(0, 80_000)), "BILL_AMT6": float(rnd(0, 80_000)),
            "PAY_AMT1":  float(rnd(0, 15_000)), "PAY_AMT2": float(rnd(0, 15_000)),
            "PAY_AMT3":  float(rnd(0, 15_000)), "PAY_AMT4": float(rnd(0, 15_000)),
            "PAY_AMT5":  float(rnd(0, 15_000)), "PAY_AMT6": float(rnd(0, 15_000)),
        }

        try:
            res    = requests.post(CREDITGUARD_URL, json=data, timeout=10)
            result = res.json()

            prob   = result.get("probability", 0) * 100
            pred   = result.get("default_prediction", 0)
            reason = result.get("reason", "")

            if pred == 1:
                msg = (
                    f"⚠️ *CRÉDITO DENEGADO*\n\n"
                    f"Probabilidad de incumplimiento: *{prob:.1f}%*\n\n"
                    f"{reason or 'Alto riesgo detectado.'}"
                )
            else:
                msg = (
                    f"✅ *CRÉDITO APROBADO*\n\n"
                    f"Probabilidad de incumplimiento: *{prob:.1f}%*\n\n"
                    f"Comportamiento de pago estable. Bajo riesgo."
                )

            await query.edit_message_text(msg, parse_mode="Markdown")

        except requests.exceptions.ConnectionError:
            await query.edit_message_text(
                "❌ *CreditGuard API no disponible.*\n"
                "Verifica que el servidor corra en `localhost:8000`.",
                parse_mode="Markdown",
            )
        except Exception as exc:
            logger.error("CreditGuard error: %s", exc)
            await query.edit_message_text("❌ Error inesperado. Revisa los logs.")

    # ── Emoción ──────────────────────────────────────────────────────────────
    elif query.data == "emotion":
        context.user_data["waiting_photo"] = True
        await query.edit_message_text(
            "📸 Envía una foto de tu rostro y detectaré tu emoción."
        )


# ── Recepción de foto ────────────────────────────────────────────────────────
async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.user_data.get("waiting_photo"):
        return

    context.user_data["waiting_photo"] = False
    status_msg = await update.message.reply_text("⏳ Procesando imagen…")

    try:
        # Descargar la foto en máxima resolución
        photo    = update.message.photo[-1]
        tg_file  = await photo.get_file()

        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            await tg_file.download_to_drive(tmp.name)
            tmp_path = tmp.name

        # Llamar al endpoint local de Emociones
        with open(tmp_path, "rb") as img_file:
            resp = requests.post(
                EMOTION_URL,
                files={"image": ("photo.jpg", img_file, "image/jpeg")},
                timeout=30,
            )

        os.unlink(tmp_path)
        result        = resp.json()
        label         = result.get("label", "Desconocido")
        processed_url = result.get("processed_url", "")

        caption = f"🎭 *Emoción detectada:* {label}"

        await status_msg.delete()

        if processed_url:
            img_resp = requests.get(processed_url, timeout=10)
            if img_resp.ok:
                await update.message.reply_photo(
                    photo=img_resp.content,
                    caption=caption,
                    parse_mode="Markdown",
                )
                return

        # Si no hay imagen procesada, solo texto
        await update.message.reply_text(caption, parse_mode="Markdown")

    except requests.exceptions.ConnectionError:
        await status_msg.edit_text(
            "❌ *Emociones API no disponible.*\n"
            "Verifica que el servidor corra en `localhost:8080`.",
            parse_mode="Markdown",
        )
    except Exception as exc:
        logger.error("Emotion handler error: %s", exc)
        await status_msg.edit_text("❌ Error al procesar la imagen. Intenta de nuevo.")


# ── Main ─────────────────────────────────────────────────────────────────────
def main() -> None:
    if BOT_TOKEN == "TU_TOKEN_AQUI":
        raise ValueError(
            "❌ Establece tu token: export TELEGRAM_BOT_TOKEN='123:ABC...'"
        )

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))

    logger.info("🤖 Bot iniciado — polling local activo")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
