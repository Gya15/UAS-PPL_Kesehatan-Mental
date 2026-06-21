# ==============================================================
#   STRESS DETECTION AI MODEL
#   Dataset: stress_detection_dataset.csv
#   Target : Label_Stres (Rendah / Sedang / Tinggi)
# ==============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report,
    confusion_matrix, ConfusionMatrixDisplay
)

# ──────────────────────────────────────────────
# STEP 1: LOAD DATA
# ──────────────────────────────────────────────
print("=" * 55)
print("  STEP 1: LOAD DATA")
print("=" * 55)

df = pd.read_csv('stress_detection_dataset.csv')

print(f"Jumlah data  : {df.shape[0]} baris, {df.shape[1]} kolom")
print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Data duplikat : {df.duplicated().sum()}")
print("\nDistribusi Label Stres:")
print(df['Label_Stres'].value_counts())
print("\nPreview data:")
print(df.head())


# ──────────────────────────────────────────────
# STEP 2: EXPLORATORY DATA ANALYSIS (EDA)
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 2: EXPLORATORY DATA ANALYSIS")
print("=" * 55)

fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle('Exploratory Data Analysis - Stress Detection', fontsize=14, fontweight='bold')

# Distribusi kelas
df['Label_Stres'].value_counts().plot(
    kind='bar', ax=axes[0, 0], color=['#2ecc71', '#f39c12', '#e74c3c'], edgecolor='black'
)
axes[0, 0].set_title('Distribusi Label Stres')
axes[0, 0].set_xlabel('Label')
axes[0, 0].set_ylabel('Jumlah')
axes[0, 0].tick_params(axis='x', rotation=0)

# Jam Tidur vs Label
df.boxplot(column='Jam_Tidur', by='Label_Stres', ax=axes[0, 1])
axes[0, 1].set_title('Jam Tidur per Label Stres')
axes[0, 1].set_xlabel('Label Stres')

# Screen Time vs Label
df.boxplot(column='Screen_Time_Jam', by='Label_Stres', ax=axes[0, 2])
axes[0, 2].set_title('Screen Time per Label Stres')
axes[0, 2].set_xlabel('Label Stres')

# Distribusi Jam Tidur
axes[1, 0].hist(df['Jam_Tidur'], bins=20, color='#3498db', edgecolor='black')
axes[1, 0].set_title('Distribusi Jam Tidur')
axes[1, 0].set_xlabel('Jam Tidur')

# Distribusi Screen Time
axes[1, 1].hist(df['Screen_Time_Jam'], bins=20, color='#9b59b6', edgecolor='black')
axes[1, 1].set_title('Distribusi Screen Time')
axes[1, 1].set_xlabel('Screen Time (jam)')

# Korelasi heatmap
numeric_cols = ['Jam_Tidur', 'Screen_Time_Jam', 'Aktivitas_Harian_Numerik',
                'Jumlah_Komunikasi', 'Kualitas_Tidur_Numerik']
corr = df[numeric_cols].corr()
sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', ax=axes[1, 2],
            square=True, linewidths=0.5)
axes[1, 2].set_title('Korelasi Antar Fitur')

plt.tight_layout()
plt.savefig('eda_plot.png', dpi=150, bbox_inches='tight')
plt.show()
print("✓ Plot EDA disimpan ke: eda_plot.png")


# ──────────────────────────────────────────────
# STEP 3: PREPROCESSING
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 3: PREPROCESSING")
print("=" * 55)

# Pilih fitur (drop kolom teks & ID)
FEATURES = [
    'Jam_Tidur',
    'Screen_Time_Jam',
    'Aktivitas_Harian_Numerik',
    'Jumlah_Komunikasi',
    'Kualitas_Tidur_Numerik'
]

X = df[FEATURES]
y = df['Label_Stres']

# Encode label target
le = LabelEncoder()
y_encoded = le.fit_transform(y)
print(f"Mapping label: {dict(zip(le.classes_, le.transform(le.classes_)))}")

# Normalisasi fitur
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train-test split (80:20, stratified)
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_encoded,
    test_size=0.2,
    random_state=42,
    stratify=y_encoded
)

print(f"Data train : {X_train.shape[0]} sampel")
print(f"Data test  : {X_test.shape[0]} sampel")


# ──────────────────────────────────────────────
# STEP 4: TRAINING & PERBANDINGAN MODEL
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 4: TRAINING & PERBANDINGAN MODEL")
print("=" * 55)

models = {
    'Random Forest'       : RandomForestClassifier(random_state=42),
    'Gradient Boosting'   : GradientBoostingClassifier(random_state=42),
    'SVM'                 : SVC(random_state=42, probability=True),
    'KNN'                 : KNeighborsClassifier(),
    'Logistic Regression' : LogisticRegression(max_iter=1000, random_state=42)
}

results = {}
print(f"\n{'Model':<25} {'Test Accuracy':>13} {'CV Accuracy (5-fold)':>20}")
print("-" * 60)

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred  = model.predict(X_test)
    acc     = accuracy_score(y_test, y_pred)
    cv_acc  = cross_val_score(model, X_scaled, y_encoded, cv=5, scoring='accuracy').mean()
    results[name] = {'model': model, 'test_acc': acc, 'cv_acc': cv_acc}
    print(f"{name:<25} {acc:>13.4f} {cv_acc:>20.4f}")

# Tentukan model terbaik berdasarkan CV accuracy
best_name = max(results, key=lambda k: results[k]['cv_acc'])
best_model = results[best_name]['model']
print(f"\n★ Model terbaik: {best_name} (CV = {results[best_name]['cv_acc']:.4f})")


# ──────────────────────────────────────────────
# STEP 5: EVALUASI MODEL TERBAIK
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print(f"  STEP 5: EVALUASI MODEL TERBAIK ({best_name})")
print("=" * 55)

y_pred_best = best_model.predict(X_test)

print("\nClassification Report:")
print(classification_report(y_test, y_pred_best, target_names=le.classes_))

# Plot confusion matrix
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle(f'Evaluasi Model: {best_name}', fontsize=13, fontweight='bold')

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred_best)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=le.classes_)
disp.plot(ax=axes[0], colorbar=False, cmap='Blues')
axes[0].set_title('Confusion Matrix')

# Perbandingan Akurasi Semua Model
model_names = list(results.keys())
test_accs   = [results[m]['test_acc'] for m in model_names]
cv_accs     = [results[m]['cv_acc'] for m in model_names]

x = np.arange(len(model_names))
w = 0.35
axes[1].bar(x - w/2, test_accs, w, label='Test Accuracy', color='#3498db', edgecolor='black')
axes[1].bar(x + w/2, cv_accs,   w, label='CV Accuracy',   color='#2ecc71', edgecolor='black')
axes[1].set_xticks(x)
axes[1].set_xticklabels([m.replace(' ', '\n') for m in model_names], fontsize=8)
axes[1].set_ylim(0.7, 1.05)
axes[1].set_title('Perbandingan Akurasi Model')
axes[1].set_ylabel('Accuracy')
axes[1].legend()
for i, (ta, ca) in enumerate(zip(test_accs, cv_accs)):
    axes[1].text(i - w/2, ta + 0.005, f'{ta:.2f}', ha='center', fontsize=7)
    axes[1].text(i + w/2, ca + 0.005, f'{ca:.2f}', ha='center', fontsize=7)

plt.tight_layout()
plt.savefig('model_evaluation.png', dpi=150, bbox_inches='tight')
plt.show()
print("✓ Plot evaluasi disimpan ke: model_evaluation.png")


# ──────────────────────────────────────────────
# STEP 6: FEATURE IMPORTANCE (jika Random Forest / GB)
# ──────────────────────────────────────────────
if hasattr(best_model, 'feature_importances_'):
    print("\n" + "=" * 55)
    print("  STEP 6: FEATURE IMPORTANCE")
    print("=" * 55)

    importances = best_model.feature_importances_
    feat_df = pd.DataFrame({
        'Fitur'      : FEATURES,
        'Importance' : importances
    }).sort_values('Importance', ascending=False)

    print(feat_df.to_string(index=False))

    plt.figure(figsize=(8, 5))
    colors = ['#e74c3c' if i == 0 else '#3498db' for i in range(len(feat_df))]
    plt.barh(feat_df['Fitur'][::-1], feat_df['Importance'][::-1], color=colors[::-1], edgecolor='black')
    plt.title(f'Feature Importance - {best_name}', fontweight='bold')
    plt.xlabel('Importance Score')
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("✓ Plot feature importance disimpan ke: feature_importance.png")


# ──────────────────────────────────────────────
# STEP 7: HYPERPARAMETER TUNING (Random Forest)
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 7: HYPERPARAMETER TUNING (Random Forest)")
print("=" * 55)

param_grid = {
    'n_estimators' : [100, 200, 300],
    'max_depth'    : [None, 10, 20],
    'min_samples_split': [2, 5]
}

print("Sedang melakukan GridSearchCV (mungkin butuh beberapa detik)...")
grid_search = GridSearchCV(
    RandomForestClassifier(random_state=42),
    param_grid,
    cv=5,
    scoring='f1_weighted',
    n_jobs=-1
)
grid_search.fit(X_train, y_train)

print(f"Best Params : {grid_search.best_params_}")
print(f"Best F1 (CV): {grid_search.best_score_:.4f}")

tuned_model  = grid_search.best_estimator_
y_pred_tuned = tuned_model.predict(X_test)
print(f"Accuracy setelah tuning: {accuracy_score(y_test, y_pred_tuned):.4f}")


# ──────────────────────────────────────────────
# STEP 8: SIMPAN MODEL
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 8: SIMPAN MODEL")
print("=" * 55)

joblib.dump(tuned_model, 'stress_model.pkl')
joblib.dump(scaler,      'scaler.pkl')
joblib.dump(le,          'label_encoder.pkl')

print("✓ Model  disimpan: stress_model.pkl")
print("✓ Scaler disimpan: scaler.pkl")
print("✓ Encoder disimpan: label_encoder.pkl")


# ──────────────────────────────────────────────
# STEP 9: CONTOH PREDIKSI DATA BARU
# ──────────────────────────────────────────────
print("\n" + "=" * 55)
print("  STEP 9: PREDIKSI DATA BARU")
print("=" * 55)

# Format input: [Jam_Tidur, Screen_Time_Jam, Aktivitas_Harian_Numerik,
#                Jumlah_Komunikasi, Kualitas_Tidur_Numerik]
# Aktivitas: 1=Tidak ada, 2=Ringan, 3=Sedang, 4=Aktif, 5=Intensif
# Kualitas Tidur: 1=Sangat Buruk, 2=Buruk, 3=Cukup, 4=Baik, 5=Sangat Baik

contoh_data = [
    {'nama': 'Orang A (tidur cukup, aktif)',    'data': [8.0, 3.0, 4, 20, 4]},
    {'nama': 'Orang B (kurang tidur, layar banyak)', 'data': [3.5, 14.0, 2, 45, 1]},
    {'nama': 'Orang C (sedang)',                'data': [6.5, 7.0, 3, 25, 3]},
]

# Load model yang sudah disimpan
loaded_model   = joblib.load('stress_model.pkl')
loaded_scaler  = joblib.load('scaler.pkl')
loaded_encoder = joblib.load('label_encoder.pkl')

print(f"\n{'Nama':<40} {'Prediksi Stres'}")
print("-" * 60)
for item in contoh_data:
    X_baru       = pd.DataFrame([item['data']], columns=FEATURES)
    X_baru_scaled = loaded_scaler.transform(X_baru)
    prediksi     = loaded_model.predict(X_baru_scaled)
    label        = loaded_encoder.inverse_transform(prediksi)[0]
    prob         = loaded_model.predict_proba(X_baru_scaled)[0]
    prob_str     = " | ".join([f"{loaded_encoder.classes_[i]}: {p:.0%}" for i, p in enumerate(prob)])
    print(f"{item['nama']:<40} {label}")
    print(f"  Probabilitas → {prob_str}")

print("\n" + "=" * 55)
print("  SELESAI! Semua file model berhasil disimpan.")
print("=" * 55)