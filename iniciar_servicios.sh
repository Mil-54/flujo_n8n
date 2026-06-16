#!/bin/bash

# =====================================================================
# Script para iniciar todos los servicios del Chatbot IA automáticamente
# =====================================================================

GREEN='\033[0;32m'
NC='\033[0m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'

PASS="030625"

echo -e "${BLUE}==================================================${NC}"
echo -e "${BLUE}   Iniciando Servicios del Chatbot IA...          ${NC}"
echo -e "${BLUE}==================================================${NC}"

# 1. Comprobar y liberar puertos ocupados
echo -e "${YELLOW}[1/4] Comprobando procesos activos...${NC}"

# Matar procesos en puerto 8000 (FastAPI)
PID_8000=$(lsof -t -i:8000 2>/dev/null)
if [ -n "$PID_8000" ]; then
    echo -e "Liberando puerto 8000 (Proceso PID $PID_8000)..."
    kill -9 $PID_8000 2>/dev/null
fi

# Matar procesos en puerto 8080 (Django)
PID_8080=$(lsof -t -i:8080 2>/dev/null)
if [ -n "$PID_8080" ]; then
    echo -e "Liberando puerto 8080 (Proceso PID $PID_8080)..."
    kill -9 $PID_8080 2>/dev/null
fi

# Matar procesos de ngrok
PID_NGROK=$(pgrep -f "ngrok http" 2>/dev/null)
if [ -n "$PID_NGROK" ]; then
    echo -e "Deteniendo túnel ngrok activo (PID $PID_NGROK)..."
    kill -9 $PID_NGROK 2>/dev/null
fi

sleep 2

# 2. Levantar API de FastAPI (CreditGuard)
echo -e "${YELLOW}[2/4] Iniciando API FastAPI (CreditGuard) en puerto 8000...${NC}"
cd /home/milkina/IA/CreditGuard
nohup venv/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > uvicorn.log 2>&1 &
sleep 2

# 3. Levantar API de Django (Emociones)
echo -e "${YELLOW}[3/4] Iniciando API Django (Emociones) en puerto 8080...${NC}"
cd /home/milkina/IA/Emociones
nohup venv/bin/python manage.py runserver 0.0.0.0:8080 > django.log 2>&1 &
sleep 2

# 4. Levantar Túnel Ngrok
echo -e "${YELLOW}[4/4] Iniciando túnel seguro ngrok para n8n...${NC}"
nohup ngrok http --domain=stunner-kennel-imminent.ngrok-free.dev 5678 > /home/milkina/IA/ngrok.log 2>&1 &
sleep 3

# 5. Comprobar que Docker n8n esté corriendo
echo -e "${YELLOW}[Extra] Comprobando contenedor Docker n8n...${NC}"
echo "$PASS" | sudo -S docker start n8n >/dev/null 2>&1

# 6. Reporte Final de Estado
echo -e "${BLUE}==================================================${NC}"
echo -e "${BLUE}   Resumen del Estado de los Servicios:           ${NC}"
echo -e "${BLUE}==================================================${NC}"

# Verificar FastAPI
if lsof -i:8000 >/dev/null 2>&1; then
    echo -e "🟢 FastAPI CreditGuard:  ${GREEN}ACTIVO${NC} (Puerto 8000)"
else
    echo -e "🔴 FastAPI CreditGuard:  ${RED}ERROR / NO ACTIVO${NC}"
fi

# Verificar Django
if lsof -i:8080 >/dev/null 2>&1; then
    echo -e "🟢 Django Emociones:     ${GREEN}ACTIVO${NC} (Puerto 8080)"
else
    echo -e "🔴 Django Emociones:     ${RED}ERROR / NO ACTIVO${NC}"
fi

# Verificar Ngrok
if pgrep -f "ngrok http" >/dev/null 2>&1; then
    echo -e "🟢 Túnel ngrok:          ${GREEN}ACTIVO${NC} (https://stunner-kennel-imminent.ngrok-free.dev)"
else
    echo -e "🔴 Túnel ngrok:          ${RED}ERROR / NO ACTIVO${NC}"
fi

# Verificar n8n Container
if [ "$(echo "$PASS" | sudo -S docker inspect -f '{{.State.Running}}' n8n 2>/dev/null)" = "true" ]; then
    echo -e "🟢 Contenedor Docker n8n: ${GREEN}ACTIVO${NC} (Puerto 5678)"
else
    echo -e "🔴 Contenedor Docker n8n: ${RED}ERROR / NO ACTIVO${NC}"
fi

echo -e "${BLUE}==================================================${NC}"
