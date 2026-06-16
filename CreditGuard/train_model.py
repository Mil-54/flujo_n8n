"""
train_model.py — CreditGuard
Entrena el modelo XGBoost con el dataset local UCI_Credit_Card.csv
Sin dependencias de AWS. Guarda model.joblib y scaler.joblib en el mismo directorio.

Uso:
    python train_model.py
    python train_model.py --data ruta/al/archivo.csv
"""

import argparse
import os

# Directorio donde vive este script (CreditGuard/)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

# ── Argumentos ────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Entrena el modelo CreditGuard")
parser.add_argument(
    "--data",
    default=os.path.join(SCRIPT_DIR, "archive", "UCI_Credit_Card.csv"),
    help="Ruta al dataset CSV (default: <dir_script>/archive/UCI_Credit_Card.csv)",
)
args = parser.parse_args()

# ── Cargar dataset local ──────────────────────────────────────────────────────
csv_path = args.data

if not os.path.exists(csv_path):
    raise FileNotFoundError(
        f"\n❌ No se encontró el archivo: '{csv_path}'\n"
        f"   Descarga el dataset desde:\n"
        f"   https://www.kaggle.com/datasets/uciml/default-of-credit-card-clients-dataset\n"
        f"   y colócalo en: {csv_path}"
    )

print(f"📂 Cargando dataset desde: {os.path.abspath(csv_path)}")
df = pd.read_csv(csv_path)
print(f"✅ Dataset cargado — {len(df):,} registros, {df.shape[1]} columnas")

# ── Preprocesamiento ──────────────────────────────────────────────────────────
df.drop(columns=["ID"], errors="ignore", inplace=True)

X = df.drop("default.payment.next.month", axis=1)
y = df["default.payment.next.month"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)

# ── Entrenamiento ─────────────────────────────────────────────────────────────
print("\n🧠 Entrenando modelo XGBoost…")
model = XGBClassifier(
    n_estimators=100,
    learning_rate=0.1,
    max_depth=5,
    random_state=42,
    eval_metric="logloss",
)
model.fit(X_train_scaled, y_train)

# ── Evaluación ────────────────────────────────────────────────────────────────
y_pred = model.predict(X_test_scaled)
print(f"\n📊 Precisión: {accuracy_score(y_test, y_pred):.4f}")
print("\nReporte de Clasificación:\n", classification_report(y_test, y_pred))

# ── Guardar modelo y scaler ───────────────────────────────────────────────────
model_path  = os.path.join(SCRIPT_DIR, "model.joblib")
scaler_path = os.path.join(SCRIPT_DIR, "scaler.joblib")

joblib.dump(model,  model_path)
joblib.dump(scaler, scaler_path)
print(f"\n✅ Archivos guardados:\n   {model_path}\n   {scaler_path}")
