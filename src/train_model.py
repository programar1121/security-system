# train_model.py
import pandas as pd
import numpy as np
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.callbacks import EarlyStopping
import matplotlib.pyplot as plt
import joblib
import os
import sys

# Add src to path to use your existing config
sys.path.append('src')
from config import config

print("🛡️ Starting LSTM Model Training...")

# =============================
# 1️⃣ Load datasets from data/ directory
# =============================
try:
    df_patient = pd.read_csv('data/patientMonitoring.csv', low_memory=False)
    df_environment = pd.read_csv('data/environmentMonitoring.csv', low_memory=False)
    df_attack = pd.read_csv('data/Attack.csv', low_memory=False)
    print("✅ Data files loaded successfully")
except FileNotFoundError as e:
    print(f"❌ Data file not found: {e}")
    print("Please ensure all CSV files are in the 'data/' directory")
    sys.exit(1)

# =============================
# 2️⃣ Filter and Prepare Data (same as your original)
# =============================
df_normal = pd.concat([
    df_patient[df_patient['label'] == 0],
    df_environment[df_environment['label'] == 0]
], ignore_index=True)

df_attack = df_attack[df_attack['label'] == 1]

print(f"Normal data shape: {df_normal.shape}")
print(f"Attack data shape: {df_attack.shape}")

# Columns to drop (non-numeric / identifiers)
drop_cols = ['ip.src', 'ip.dst', 'mqtt.clientid', 'class', 'label', 'source']
df_normal = df_normal.drop(columns=[c for c in drop_cols if c in df_normal.columns], errors='ignore')
df_attack = df_attack.drop(columns=[c for c in drop_cols if c in df_attack.columns], errors='ignore')

# =============================
# 3️⃣ Handle Non-Numeric Columns
# =============================
for df in [df_normal, df_attack]:
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# Select numeric feature columns
features = df_normal.select_dtypes(include=['number']).columns.tolist()
print(f"Using {len(features)} numeric features.")

# =============================
# 4️⃣ Scale Data
# =============================
scaler = StandardScaler()
normal_scaled = scaler.fit_transform(df_normal[features])
attack_scaled = scaler.transform(df_attack[features])

# =============================
# 5️⃣ Sequence Generator
# =============================
def create_sequences(data, seq_length=10):
    sequences = []
    for i in range(len(data) - seq_length + 1):
        seq = data[i:i+seq_length]
        sequences.append(seq)
    return np.array(sequences)

seq_length = 10
X_train = create_sequences(normal_scaled, seq_length)
X_test = create_sequences(attack_scaled, seq_length)

print(f"Training sequences shape: {X_train.shape}")
print(f"Test sequences shape: {X_test.shape}")

# =============================
# 6️⃣ Build Model
# =============================
def build_lstm_autoencoder(seq_len, num_features):
    inputs = Input(shape=(seq_len, num_features))
    encoded = LSTM(64, activation='relu', return_sequences=False)(inputs)
    decoded = RepeatVector(seq_len)(encoded)
    decoded = LSTM(64, activation='relu', return_sequences=True)(decoded)
    outputs = TimeDistributed(Dense(num_features))(decoded)

    model = Model(inputs, outputs)
    model.compile(optimizer='adam', loss='mse')
    return model

model = build_lstm_autoencoder(seq_length, X_train.shape[2])
model.summary()

# =============================
# 7️⃣ Train Model
# =============================
early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
history = model.fit(
    X_train, X_train,
    epochs=10,
    batch_size=64,
    validation_split=0.2,
    shuffle=True,
    callbacks=[early_stop],
    verbose=1
)

# =============================
# 8️⃣ Evaluate Model
# =============================
X_test_pred = model.predict(X_test, verbose=0)
mse = np.mean(np.power(X_test - X_test_pred, 2), axis=(1,2))

# Calculate threshold from training data
X_train_pred = model.predict(X_train, verbose=0)
mse_train = np.mean(np.power(X_train - X_train_pred, 2), axis=(1,2))
threshold = np.percentile(mse_train, 95)

print(f"🎯 Anomaly detection threshold (95 percentile): {threshold:.6f}")

# Test detection
anomalies = mse > threshold
print(f"🔍 Detected {np.sum(anomalies)} anomalies out of {len(anomalies)} test sequences")

# =============================
# 9️⃣ Save Model and Scaler
# =============================
os.makedirs('models', exist_ok=True)
model.save('models/ids_autoencoder.h5')
joblib.dump(scaler, 'models/ids_scaler.pkl')

print("✅ Model and scaler saved successfully in 'models/' directory")

# Test random input
random_input = np.random.rand(1, 10, X_train.shape[2])
prediction = model.predict(random_input, verbose=0)
error = np.mean(np.square(random_input - prediction))
print(f"🧪 Random test - Reconstruction Error: {error:.6f}")

if error > threshold:
    print("⚠️ Anomaly detected in random test")
else:
    print("✅ Normal input in random test")