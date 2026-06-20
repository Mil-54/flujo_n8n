# 🤖 Chatbot IA — CreditGuard & Emociones

Este proyecto es un ecosistema completo de Inteligencia Artificial que integra dos microservicios (predicción de riesgo crediticio y detección de emociones faciales) con un Chatbot de Telegram. El chatbot puede ejecutarse en dos modalidades:
1. **Orquestación mediante n8n**: Un flujo visual automatizado en Docker que utiliza webhooks y túneles ngrok.
2. **Modo Polling Local (`bot.py`)**: Un script independiente de Python que realiza peticiones directas de consulta a las APIs locales sin depender de n8n ni ngrok.

---

## 📂 Estructura del Proyecto

*   **`CreditGuard/`**: API desarrollada en **FastAPI** que predice la probabilidad de incumplimiento de pagos de tarjetas de crédito usando un modelo entrenado de Machine Learning (`xgboost`/`scikit-learn`). Incluye también una interfaz web interactiva.
*   **`Emociones/`**: API desarrollada en **Django** que detecta emociones en rostros utilizando **Mediapipe** (`Face Landmarker`) y OpenCV. Incluye una interfaz web para probar la detección y subir imágenes.
*   **`bot.py`**: Cliente de Telegram independiente que consume ambas APIs locales usando la técnica de *polling*.
*   **`iniciar_servicios.sh`**: Script bash de automatización para arrancar simultáneamente FastAPI, Django, el túnel de ngrok y el contenedor docker de n8n, liberando puertos ocupados previamente.
*   **`telegram_bot_workflow.json`**: Flujo de trabajo orquestado para importar directamente en **n8n**.
*   **`generate_n8n.py`**: Utilidad en Python para autogenerar o actualizar el JSON del workflow de n8n.
*   **`requirements_bot.txt`**: Librerías necesarias para ejecutar el cliente local `bot.py`.

---

## 🛠️ Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:
*   **Python 3.10** o superior.
*   **Docker** y **Docker Compose** (necesarios para ejecutar n8n en contenedor).
*   **ngrok** configurado en el sistema (para exponer el webhook local de n8n a Telegram).
*   Un **Token de Bot de Telegram** (creado mediante [@BotFather](https://t.me/BotFather)).

---

## 🚀 Instalación y Configuración Paso a Paso

### 1. Clonar el Repositorio
```bash
git clone https://github.com/Mil-54/flujo_n8n.git
cd flujo_n8n
```

### 2. Configurar CreditGuard (FastAPI)
1. Navega a la carpeta de CreditGuard:
   ```bash
   cd CreditGuard
   ```
2. Crea un entorno virtual e instala las dependencias:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   deactivate
   ```
3. *(Opcional)* Si necesitas reentrenar el modelo de Machine Learning, ejecuta el script de entrenamiento para generar los archivos `.joblib`:
   ```bash
   python3 train_model.py
   ```
4. Regresa al directorio raíz:
   ```bash
   cd ..
   ```

### 3. Configurar Emociones (Django)
1. Navega a la carpeta de Emociones:
   ```bash
   cd Emociones
   ```
2. Crea el entorno virtual e instala las dependencias:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Realiza las migraciones de la base de datos de Django:
   ```bash
   python manage.py migrate
   ```
4. Desactiva el entorno virtual y regresa al raíz:
   ```bash
   deactivate
   cd ..
   ```

### 4. Configurar el Token de Telegram
Exporta tu Token de Telegram en tu sesión de terminal para que sea visible por el bot:
```bash
export TELEGRAM_BOT_TOKEN="TU_TOKEN_DE_TELEGRAM_AQUI"
```

---

## 🏃 Cómo Ejecutar el Proyecto

Puedes iniciar los servicios de dos maneras: de forma automatizada mediante el script provisto, o de forma manual paso a paso.

### Opción A: Ejecución Automatizada (Recomendado)
El proyecto incluye un script de Bash (`iniciar_servicios.sh`) que realiza las siguientes operaciones:
1. Comprueba y libera los puertos `8000` (FastAPI), `8080` (Django) y detiene procesos antiguos de ngrok.
2. Inicia **CreditGuard** en segundo plano (puerto 8000).
3. Inicia **Emociones** en segundo plano (puerto 8080).
4. Levanta el túnel de **ngrok** apuntando al puerto `5678` (puerto por defecto de n8n).
5. Inicia el contenedor Docker de **n8n**.
6. Imprime un reporte de estado en tiempo real.

Para ejecutarlo, simplemente otorga permisos de ejecución y ejecútalo:
```bash
chmod +x iniciar_servicios.sh
./iniciar_servicios.sh
```

---

### Opción B: Ejecución Manual Paso a Paso

Si prefieres levantar cada servicio de forma individual, abre diferentes terminales y sigue estos pasos:

#### 1. Iniciar CreditGuard (FastAPI)
```bash
cd CreditGuard
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```
*Acceso Web:* http://localhost:8000 (interfaz para pruebas manuales).

#### 2. Iniciar Emociones (Django)
```bash
cd Emociones
source venv/bin/activate
python manage.py runserver 0.0.0.0:8080
```
*Acceso Web:* http://localhost:8080 (interfaz para pruebas manuales y carga de imágenes).

#### 3. Iniciar n8n en Docker
Ejecuta el contenedor de n8n asegurando que tenga acceso a la red local (para comunicarse con los servicios en los puertos 8000 y 8080):
```bash
docker run -d --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```

#### 4. Iniciar ngrok
Para que n8n reciba eventos desde el exterior (los webhooks de Telegram), expone el puerto `5678` mediante ngrok:
```bash
ngrok http 5678
```
Copia la URL segura `https://...ngrok-free.dev` generada por ngrok.

---

## 🤖 Configuración e Inicio de los Bots de Telegram

Tienes dos opciones para interactuar con el bot:

### Modo 1: Flujo a través de n8n (Recomendado para producción)
1. Abre tu panel de control de **n8n** en [http://localhost:5678](http://localhost:5678).
2. Crea un nuevo flujo de trabajo e **importa** el archivo `telegram_bot_workflow.json`.
3. Configura las credenciales en los nodos de Telegram:
   - Haz doble clic en el nodo **Telegram Trigger**.
   - Añade una nueva credencial e introduce tu **Bot Token**.
   - Haz lo mismo en los demás nodos de tipo Telegram.
4. Asegúrate de configurar la URL del webhook en los nodos usando la URL HTTPS de ngrok previamente copiada.
5. Haz clic en **"Listen for test event"** o activa el flujo (**"Active"** en la esquina superior derecha) para dejarlo operativo.

### Modo 2: Polling Local Directo (`bot.py`)
Si deseas probar el bot rápidamente sin configurar Docker, n8n, ni ngrok:
1. Instala las dependencias del bot en tu entorno raíz:
   ```bash
   pip install -r requirements_bot.txt
   ```
2. Ejecuta el bot:
   ```bash
   export TELEGRAM_BOT_TOKEN="TU_TOKEN_DE_TELEGRAM_AQUI"
   python3 bot.py
   ```
3. ¡Listo! Abre Telegram, busca tu bot y envíale `/start`. Puedes interactuar con el menú interactivo para evaluar créditos ficticios o enviarle una foto de un rostro para analizar su emoción.
