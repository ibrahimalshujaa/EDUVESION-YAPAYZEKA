"""
EduVision — Makine Öğrenmesi Model Karşılaştırma Modülü
========================================================
Bu modülde öğrencilerin akademik başarı durumlarını tahmin etmek amacıyla
sekiz farklı makine öğrenmesi algoritması uygulanmıştır. Modeller eğitim
ve test verileri üzerinde değerlendirilmiş, Accuracy, Precision, Recall
ve F1 Score metriklerine göre karşılaştırılmıştır. En yüksek F1 Score
değerine sahip algoritma en başarılı model olarak belirlenmiştir.
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    AdaBoostClassifier,
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# Makine öğrenmesi için kullanılmayacak sütun kalıpları
EXCLUDED_PATTERNS = [
    'name', 'id', 'student_id', 'school_id', 'phone', 'email',
    'index', 'code', 'number', 'address', 'unnamed',
]


def _should_exclude_column(col_name):
    """Sütun adının hariç tutulması gereken kalıplardan biriyle eşleşip eşleşmediğini kontrol eder."""
    col_lower = col_name.lower().strip()
    for pattern in EXCLUDED_PATTERNS:
        if pattern == col_lower or col_lower.startswith(pattern + '_') or col_lower.endswith('_' + pattern):
            return True
    # Tam eşleşme kontrolleri
    if col_lower in ('target', 'percentage', 'grade', 'score_category'):
        return True
    return False


def run_ml_pipeline(df, target_cols=None):
    """
    8 farklı ML algoritmasını eğitir ve karşılaştırır.

    Parameters
    ----------
    df : pd.DataFrame
        Öğrenci veri seti.
    target_cols : list, optional
        Başarı hesaplama sütunları (örn: ['math score', 'reading score', 'writing score']).

    Returns
    -------
    results_df : pd.DataFrame or None
        Algorithm, Accuracy, Precision, Recall, F1 Score sütunlarını içeren sonuç tablosu.
        Veri uygun değilse None döner.
    best_model_info : dict or None
        {'name': str, 'accuracy': float, 'precision': float, 'recall': float, 'f1': float}
        Veri uygun değilse None döner.
    """
    try:
        warnings.filterwarnings('ignore')

        work_df = df.copy()

        # ── 1. Hedef değişken (Percentage → target) oluşturma ──
        if target_cols is None:
            target_cols = ['math score', 'reading score', 'writing score']

        if 'Percentage' not in work_df.columns:
            available = [c for c in target_cols if c in work_df.columns]
            if not available:
                return None, None
            work_df['Percentage'] = work_df[available].mean(axis=1)

        work_df['target'] = (work_df['Percentage'] >= 50).astype(int)

        # ── 2. Sınıf dengesi kontrolü ──
        class_counts = work_df['target'].value_counts()
        if len(class_counts) < 2:
            return None, None
        if class_counts.min() < 5:
            return None, None

        # ── 3. Özellik seçimi ──
        feature_cols = [
            c for c in work_df.columns
            if not _should_exclude_column(c) and c != 'target'
        ]

        if not feature_cols:
            return None, None

        features_df = work_df[feature_cols].copy()

        # ── 4. Eksik değer doldurma ──
        num_cols = features_df.select_dtypes(include=['number']).columns.tolist()
        cat_cols = features_df.select_dtypes(include=['object', 'string', 'category']).columns.tolist()

        for col in num_cols:
            if features_df[col].isnull().any():
                features_df[col] = features_df[col].fillna(features_df[col].median())

        for col in cat_cols:
            if features_df[col].isnull().any():
                features_df[col] = features_df[col].fillna(features_df[col].mode()[0])

        # ── 5. One-Hot Encoding ──
        features_df = pd.get_dummies(features_df, drop_first=True)

        # Sayısal olmayan sütun kalmadığından emin ol
        features_df = features_df.select_dtypes(include=['number'])

        if features_df.shape[1] < 1:
            return None, None

        # ── 6. Train / Test Split ──
        X = features_df.values
        y = work_df['target'].values

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # ── 7. Ölçeklendirme ──
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)

        # ── 8. 8 Algoritma Eğitimi ve Değerlendirmesi ──
        models = [
            ('Logistic Regression', LogisticRegression(max_iter=1000, random_state=42)),
            ('Decision Tree', DecisionTreeClassifier(random_state=42)),
            ('Random Forest', RandomForestClassifier(n_estimators=100, random_state=42)),
            ('KNN', KNeighborsClassifier(n_neighbors=5)),
            ('SVM', SVC(kernel='rbf', random_state=42)),
            ('Naive Bayes', GaussianNB()),
            ('Gradient Boosting', GradientBoostingClassifier(n_estimators=100, random_state=42)),
            ('AdaBoost', AdaBoostClassifier(n_estimators=100, random_state=42)),
        ]

        results = []
        for name, model in models:
            try:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)

                acc = accuracy_score(y_test, y_pred)
                prec = precision_score(y_test, y_pred, zero_division=0)
                rec = recall_score(y_test, y_pred, zero_division=0)
                f1 = f1_score(y_test, y_pred, zero_division=0)

                results.append({
                    'Algorithm': name,
                    'Accuracy': round(acc, 4),
                    'Precision': round(prec, 4),
                    'Recall': round(rec, 4),
                    'F1 Score': round(f1, 4),
                })
            except Exception:
                # Tek bir algoritma başarısız olursa diğerlerini etkilememeli
                continue

        if not results:
            return None, None

        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('F1 Score', ascending=False).reset_index(drop=True)

        best = results_df.iloc[0]
        best_model_info = {
            'name': best['Algorithm'],
            'accuracy': best['Accuracy'],
            'precision': best['Precision'],
            'recall': best['Recall'],
            'f1': best['F1 Score'],
        }

        return results_df, best_model_info

    except Exception:
        return None, None


def generate_ml_comparison_chart(results_df, output_dir='dashboard_outputs'):
    """
    Model karşılaştırma bar chart grafiği oluşturur ve kaydeder.

    Parameters
    ----------
    results_df : pd.DataFrame
        run_ml_pipeline() çıktısı.
    output_dir : str
        Grafik kayıt dizini.
    """
    if results_df is None or results_df.empty:
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(12, 7))

    # En iyi modeli vurgulamak için renk paleti
    best_algo = results_df.iloc[0]['Algorithm']
    colors = ['#10b981' if algo == best_algo else '#6366f1' for algo in results_df['Algorithm']]

    bars = ax.bar(results_df['Algorithm'], results_df['F1 Score'], color=colors, edgecolor='white', linewidth=1.5)

    # Değerleri barların üzerine yaz
    for bar, val in zip(bars, results_df['F1 Score']):
        ax.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.008,
            f'{val:.4f}', ha='center', va='bottom', fontsize=10, fontweight='bold'
        )

    ax.set_title('Model Comparison Results', fontsize=18, fontweight='bold', pad=15)
    ax.set_xlabel('Algorithm', fontsize=13, fontweight='600')
    ax.set_ylabel('F1 Score', fontsize=13, fontweight='600')
    ax.set_ylim(0, min(1.05, results_df['F1 Score'].max() + 0.1))

    plt.xticks(rotation=30, ha='right', fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '10_model_comparison_dashboard.png'), dpi=150)
    plt.close()


# ── Doğrudan çalıştırma desteği ──
if __name__ == '__main__':
    test_df = pd.read_csv('StudentsPerformance.csv')
    if 'Percentage' not in test_df.columns:
        test_df['Percentage'] = test_df[['math score', 'reading score', 'writing score']].mean(axis=1)

    results, best = run_ml_pipeline(test_df)
    if results is not None:
        print(results.to_string(index=False))
        print(f"\nEn İyi Model: {best['name']} (F1: {best['f1']})")
        generate_ml_comparison_chart(results)
        print("Grafik kaydedildi: dashboard_outputs/10_model_comparison_dashboard.png")
    else:
        print("ML pipeline çalıştırılamadı.")
