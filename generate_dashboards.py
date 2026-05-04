import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def get_grade(percentage):
    if percentage >= 80:
        return 'A'
    elif percentage >= 70:
        return 'B'
    elif percentage >= 60:
        return 'C'
    elif percentage >= 50:
        return 'D'
    else:
        return 'F'

def generate_dashboards_from_df(df, used_cols=None, output_dir='dashboard_outputs'):
    import matplotlib
    matplotlib.use('Agg') # Ensure it works without a GUI
    
    if used_cols is None:
        used_cols = ['math score', 'reading score', 'writing score']
    
    # Yuzde (Percentage) sutununu olustur (Eger yoksa)
    if 'Percentage' not in df.columns:
        df['Percentage'] = df[used_cols].mean(axis=1)

    # Harf Notu (Grade) sutununu olustur (Eger yoksa)
    if 'grade' not in df.columns:
        df['grade'] = df['Percentage'].apply(get_grade)

    # Cikti klasorunu (dashboard_outputs) olustur
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Seaborn grafik stilini ayarla
    sns.set_theme(style="whitegrid")

    # 1. Overview Dashboard (Genel Bakis)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('1. Overview Dashboard', fontsize=20, fontweight='bold')

    total_students = len(df)
    total_students = len(df)
    avg_math = df[used_cols[0]].mean() if len(used_cols) > 0 else 0
    avg_reading = df[used_cols[1]].mean() if len(used_cols) > 1 else 0
    avg_writing = df[used_cols[2]].mean() if len(used_cols) > 2 else 0
    avg_percentage = df['Percentage'].mean()

    # Genel istatistikleri metin olarak goster
    axes[0, 0].axis('off')
    stats_text = (
        f"Toplam Ogrenci Sayisi: {total_students}\n\n"
        f"Ortalama {used_cols[0] if len(used_cols)>0 else 'Course 1'}: {avg_math:.2f}\n"
        f"Ortalama {used_cols[1] if len(used_cols)>1 else 'Course 2'}: {avg_reading:.2f}\n"
        f"Ortalama {used_cols[2] if len(used_cols)>2 else 'Course 3'}: {avg_writing:.2f}\n\n"
        f"Ortalama Percentage: {avg_percentage:.2f}%"
    )
    axes[0, 0].text(0.1, 0.5, stats_text, fontsize=14, verticalalignment='center', 
                    bbox=dict(boxstyle="round,pad=1", facecolor="aliceblue", edgecolor="lightgrey"))
    axes[0, 0].set_title("Genel Istatistikler (General Stats)", pad=20)

    # Ortalama skorlar icin Bar Grafik
    scores = [avg_math, avg_reading, avg_writing, avg_percentage]
    labels = [(used_cols[0] if len(used_cols)>0 else 'C1'), 
              (used_cols[1] if len(used_cols)>1 else 'C2'), 
              (used_cols[2] if len(used_cols)>2 else 'C3'), 'Percentage']
    sns.barplot(x=labels, y=scores, ax=axes[0, 1], palette="viridis")
    axes[0, 1].set_title("Ortalama Skorlar (Average Scores)")
    axes[0, 1].set_ylabel("Skor (Score)")

    # Grade dagilimi
    grade_counts = df['grade'].value_counts().sort_index()
    sns.barplot(x=grade_counts.index, y=grade_counts.values, ax=axes[1, 0], palette="magma", order=['A', 'B', 'C', 'D', 'F'])
    axes[1, 0].set_title("Grade Dagilimi (Grade Distribution)")
    axes[1, 0].set_xlabel("Grade")
    axes[1, 0].set_ylabel("Ogrenci Sayisi (Student Count)")

    axes[1, 1].axis('off') # Sag alt kismi bos birak (Leave bottom right empty)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '1_overview_dashboard.png'))
    plt.close()

    # 2. Gender Analysis Dashboard (Cinsiyet Analizi)
    fig, ax = plt.subplots(figsize=(10, 6))
    gender_data = df.melt(id_vars=['gender'], value_vars=used_cols, 
                          var_name='Subject', value_name='Score')
    sns.barplot(data=gender_data, x='Subject', y='Score', hue='gender', palette="pastel", ax=ax)
    ax.set_title('2. Gender Analysis Dashboard', fontsize=16, fontweight='bold')
    ax.set_ylabel('Ortalama Skor (Average Score)')
    ax.set_xlabel('Dersler (Subjects)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '2_gender_analysis_dashboard.png'))
    plt.close()

    # 3. Parental Education Dashboard (Ebeveyn Egitim Analizi)
    fig, ax = plt.subplots(figsize=(12, 7))
    parental_order = df.groupby('parental level of education')['Percentage'].mean().sort_values(ascending=False).index
    sns.barplot(data=df, x='Percentage', y='parental level of education', order=parental_order, palette="mako", errorbar=None, ax=ax)
    ax.set_title('3. Parental Education Dashboard', fontsize=16, fontweight='bold')
    ax.set_xlabel('Ortalama Yuzde (Average Percentage)')
    ax.set_ylabel('Ebeveyn Egitim Seviyesi (Parental Education Level)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '3_parental_education_dashboard.png'))
    plt.close()

    # 4. Lunch Impact Dashboard (Ogle Yemegi Etkisi)
    fig, ax = plt.subplots(figsize=(10, 6))
    lunch_data = df.melt(id_vars=['lunch'], value_vars=used_cols, 
                         var_name='Subject', value_name='Score')
    sns.barplot(data=lunch_data, x='Subject', y='Score', hue='lunch', palette="Set2", ax=ax)
    ax.set_title('4. Lunch Impact Dashboard', fontsize=16, fontweight='bold')
    ax.set_ylabel('Ortalama Skor (Average Score)')
    ax.set_xlabel('Dersler (Subjects)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '4_lunch_impact_dashboard.png'))
    plt.close()

    # 5. Test Preparation Dashboard (Hazirlik Kursu Etkisi)
    fig, ax = plt.subplots(figsize=(12, 6))
    prep_data = df.melt(id_vars=['test preparation course'], 
                        value_vars=used_cols + ['Percentage'], 
                        var_name='Metric', value_name='Score')
    sns.barplot(data=prep_data, x='Metric', y='Score', hue='test preparation course', palette="coolwarm", ax=ax)
    ax.set_title('5. Test Preparation Dashboard', fontsize=16, fontweight='bold')
    ax.set_ylabel('Ortalama Skor / Yuzde (Score/Percentage)')
    ax.set_xlabel('Metrikler (Metrics)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '5_test_preparation_dashboard.png'))
    plt.close()

    # 6. Correlation Dashboard (Korelasyon Analizi - Heatmap)
    fig, ax = plt.subplots(figsize=(8, 6))
    corr_cols = used_cols + ['Percentage']
    corr_matrix = df[corr_cols].corr()
    sns.heatmap(corr_matrix, annot=True, cmap='YlGnBu', fmt='.2f', linewidths=.5, ax=ax)
    ax.set_title('6. Correlation Dashboard (Heatmap)', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '6_correlation_dashboard.png'))
    plt.close()

    # 7. Binning / Score Categories Dashboard
    fig, ax = plt.subplots(figsize=(10, 6))
    bins = [0, 50, 70, 85, 100]
    labels = ['Fail', 'Average', 'Good', 'Excellent']
    df['score_category'] = pd.cut(df['Percentage'], bins=bins, labels=labels, include_lowest=True)
    bin_counts = df['score_category'].value_counts().reindex(labels)
    sns.barplot(x=bin_counts.index, y=bin_counts.values, palette="cubehelix", ax=ax)
    ax.set_title('7. Binning / Score Categories Dashboard', fontsize=16, fontweight='bold')
    ax.set_xlabel('Kategori (Category)')
    ax.set_ylabel('Ogrenci Sayisi (Student Count)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '7_binning_dashboard.png'))
    plt.close()

    # 8. Histogram / Score Distribution Dashboard
    fig, ax = plt.subplots(figsize=(10, 6))
    hist_col = 'math score' if 'math score' in df.columns else (used_cols[0] if len(used_cols) > 0 else 'Percentage')
    sns.histplot(df[hist_col], kde=True, color="skyblue", bins=20, ax=ax)
    ax.set_title('8. Histogram / Score Distribution Dashboard', fontsize=16, fontweight='bold')
    ax.set_xlabel(f'{hist_col.title()} Dagilimi (Distribution)')
    ax.set_ylabel('Frekans (Frequency)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '8_histogram_dashboard.png'))
    plt.close()

    # 9. Dynamic Group Analysis Dashboard
    cat_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()
    priority_cols = ['race/ethnicity', 'ethnicity', 'group', 'school', 'sex', 'address']
    
    selected_cat = None
    for col in priority_cols:
        if col in cat_cols:
            selected_cat = col
            break
            
    if not selected_cat and cat_cols:
        selected_cat = cat_cols[0]
        
    if selected_cat:
        fig, ax = plt.subplots(figsize=(10, 6))
        group_order = df.groupby(selected_cat)['Percentage'].mean().sort_values(ascending=False).index
        sns.barplot(data=df, x=selected_cat, y='Percentage', order=group_order, palette="autumn", errorbar=None, ax=ax)
        ax.set_title('9. Dynamic Group Analysis Dashboard', fontsize=16, fontweight='bold')
        ax.set_xlabel(f'Grup ({selected_cat.title()})')
        ax.set_ylabel('Ortalama Yuzde (Average Percentage)')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, '9_dynamic_group_dashboard.png'))
        plt.close()
    else:
        dynamic_path = os.path.join(output_dir, '9_dynamic_group_dashboard.png')
        if os.path.exists(dynamic_path):
            os.remove(dynamic_path)

    old_ethnicity_path = os.path.join(output_dir, '9_ethnicity_dashboard.png')
    if os.path.exists(old_ethnicity_path):
        os.remove(old_ethnicity_path)

    print("All 9 dashboards have been conditionally created successfully.")

if __name__ == '__main__':
    df_raw = pd.read_csv('StudentsPerformance.csv')
    generate_dashboards_from_df(df_raw)
