# retrain_fixed.py - WORKING VERSION FOR TENSORFLOW 2.20+
import pandas as pd
import numpy as np
from tensorflow.keras.models import Model, load_model, model_from_json
from tensorflow.keras.layers import Input, LSTM, RepeatVector, TimeDistributed, Dense
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.callbacks import EarlyStopping
import matplotlib.pyplot as plt
import joblib
import os
import tensorflow as tf

print(f"Using TensorFlow {tf.__version__}")

# =============================
# 1️⃣ Load datasets
# =============================
print("📊 Loading datasets...")
try:
    df_patient = pd.read_csv('data/patientMonitoring.csv', low_memory=False)
    df_environment = pd.read_csv('data/environmentMonitoring.csv', low_memory=False)
    df_attack = pd.read_csv('data/Attack.csv', low_memory=False)
    print("✅ Data files loaded successfully")
except FileNotFoundError as e:
    print(f"❌ Data file not found: {e}")
    exit(1)

# =============================
# 2️⃣ Filter and Prepare Data
# =============================
df_normal = pd.concat([
    df_patient[df_patient['label'] == 0],
    df_environment[df_environment['label'] == 0]
], ignore_index=True)

df_attack = df_attack[df_attack['label'] == 1]

print(f"Normal data shape: {df_normal.shape}")
print(f"Attack data shape: {df_attack.shape}")

# Use consistent features
drop_cols = ['ip.src', 'ip.dst', 'mqtt.clientid', 'class', 'label', 'source']
df_normal = df_normal.drop(columns=[c for c in drop_cols if c in df_normal.columns], errors='ignore')
df_attack = df_attack.drop(columns=[c for c in drop_cols if c in df_attack.columns], errors='ignore')

# Select numeric feature columns
features = df_normal.select_dtypes(include=['number']).columns.tolist()
print(f"🔧 Using {len(features)} numeric features")

# Handle non-numeric data
for df in [df_normal, df_attack]:
    for col in features:
        if df[col].dtype == 'object':
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

df_normal = df_normal[features]
df_attack = df_attack[features]

# =============================
# 3️⃣ Scale Data
# =============================
scaler = StandardScaler()
normal_scaled = scaler.fit_transform(df_normal)
attack_scaled = scaler.transform(df_attack)

# =============================
# 4️⃣ Create Sequences
# =============================
def create_sequences(data, seq_length=10):
    sequences = []
    for i in range(len(data) - seq_length + 1):
        sequences.append(data[i:i+seq_length])
    return np.array(sequences)

seq_length = 10
X_train = create_sequences(normal_scaled, seq_length)
X_test = create_sequences(attack_scaled, seq_length)

print(f"Training sequences: {X_train.shape}")
print(f"Test sequences: {X_test.shape}")

# =============================
# 5️⃣ Build Model
# =============================
def build_autoencoder(seq_len, num_features):
    inputs = Input(shape=(seq_len, num_features))
    
    # Encoder
    encoded = LSTM(32, activation='relu', return_sequences=False)(inputs)
    
    # Decoder
    decoded = RepeatVector(seq_len)(encoded)
    decoded = LSTM(32, activation='relu', return_sequences=True)(decoded)
    outputs = TimeDistributed(Dense(num_features))(decoded)

    model = Model(inputs, outputs)
    model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    return model

model = build_autoencoder(seq_length, X_train.shape[2])
print("Model summary:")
model.summary()

# =============================
# 6️⃣ Train Model
# =============================
print("🚀 Training model...")
early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

history = model.fit(
    X_train, X_train,
    epochs=10,
    batch_size=32,
    validation_split=0.2,
    shuffle=True,
    callbacks=[early_stop],
    verbose=1
)

# =============================
# 7️⃣ Evaluate Model
# =============================
print("📈 Evaluating model...")

# Calculate threshold from training data
X_train_pred = model.predict(X_train, verbose=0)
mse_train = np.mean(np.power(X_train - X_train_pred, 2), axis=(1,2))
threshold = np.percentile(mse_train, 95)

print(f"🎯 Anomaly detection threshold (95 percentile): {threshold:.6f}")

# Test on attack data
X_test_pred = model.predict(X_test, verbose=0)
mse_test = np.mean(np.power(X_test - X_test_pred, 2), axis=(1,2))
anomalies = mse_test > threshold
detection_rate = np.sum(anomalies) / len(anomalies) * 100

print(f"🔍 Detected {np.sum(anomalies)}/{len(anomalies)} anomalies ({detection_rate:.1f}%)")

# =============================
# 8️⃣ Save Model - FIXED FOR TF 2.20+
# =============================
os.makedirs('models', exist_ok=True)

print("💾 Saving model components...")

# METHOD 1: Save using the new .weights.h5 format (REQUIRED for TF 2.20+)
model.save_weights("models/model_weights.weights.h5")  # Note the .weights.h5 extension
print("✅ Model weights saved as 'model_weights.weights.h5'")

# Save model architecture as JSON
model_json = model.to_json()
with open("models/model_architecture.json", "w") as json_file:
    json_file.write(model_json)
print("✅ Model architecture saved as 'model_architecture.json'")

# METHOD 2: Also save as legacy .h5 format for maximum compatibility
try:
    model.save('models/ids_autoencoder.h5')
    print("✅ Model saved as 'ids_autoencoder.h5' (legacy format)")
except Exception as e:
    print(f"⚠️ Could not save legacy format: {e}")

# Save scaler and threshold
joblib.dump(scaler, 'models/ids_scaler.pkl')
joblib.dump(threshold, 'models/anomaly_threshold.pkl')
print("✅ Scaler and threshold saved")

# =============================
# 9️⃣ Test Everything
# =============================
print("🧪 Testing saved components...")

# Test 1: Test with current model
test_input = np.random.normal(0, 1, (1, seq_length, X_train.shape[2]))
prediction = model.predict(test_input, verbose=0)
error = np.mean(np.square(test_input - prediction))
print(f"📊 Current model test - Error: {error:.6f}, Anomaly: {error > threshold}")

# Test 2: Test loading from saved components
try:
    # Load architecture and weights
    with open('models/model_architecture.json', 'r') as json_file:
        loaded_model_json = json_file.read()
    loaded_model = model_from_json(loaded_model_json)
    loaded_model.load_weights('models/model_weights.weights.h5')
    loaded_model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
    
    # Test loaded model
    loaded_prediction = loaded_model.predict(test_input, verbose=0)
    loaded_error = np.mean(np.square(test_input - loaded_prediction))
    print(f"📊 Loaded model test - Error: {loaded_error:.6f}, Anomaly: {loaded_error > threshold}")
    print("✅ Model loading successful!")
    
except Exception as e:
    print(f"❌ Model loading test failed: {e}")

print("🎉 Retraining completed successfully!")