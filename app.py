import os
import re
import pandas as pd
from io import BytesIO
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file, Response, stream_with_context
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from datetime import datetime
from generate_dashboards import generate_dashboards_from_df
from ml_models import run_ml_pipeline, generate_ml_comparison_chart
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# OpenAI Client
openai_client = None
if OPENAI_API_KEY and OPENAI_API_KEY.strip() != "" and OPENAI_API_KEY != "your_openai_api_key_here":
    try:
        from openai import OpenAI
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        openai_client = None

if GEMINI_API_KEY and GEMINI_API_KEY != "buraya_api_key_yaz" and GEMINI_API_KEY.strip() != "":
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except:
        pass

app = Flask(__name__)

# Veriyi Yükle (Load the dataset)
TARGET_COLS = ['math score', 'reading score', 'writing score']
df = pd.read_csv("StudentsPerformance.csv")
if 'Percentage' not in df.columns:
    df['Percentage'] = df[TARGET_COLS].mean(axis=1)

# Makine Öğrenmesi Pipeline (uygulama başlangıcında çalıştır)
try:
    ml_results, best_model_info = run_ml_pipeline(df, TARGET_COLS)
    if ml_results is not None:
        generate_ml_comparison_chart(ml_results)
except Exception:
    ml_results, best_model_info = None, None

def normalize_question(text):
    if not text:
        return ""
    text = text.lower()
    tr_map = {'ç': 'c', 'ğ': 'g', 'ı': 'i', 'i': 'i', 'ö': 'o', 'ş': 's', 'ü': 'u'}
    for tr, en in tr_map.items():
        text = text.replace(tr, en)
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_dataset_summary(active_df):
    if active_df is None:
        return "Veri seti mevcut değil."
    
    num_cols = active_df.select_dtypes(include=['number'])
    cat_cols = active_df.select_dtypes(include=['object', 'string'])
    
    missing_count = active_df.isnull().sum().sum()
    
    avg_success = "Bilinmiyor"
    passed = "Bilinmiyor"
    failed = "Bilinmiyor"
    if 'Percentage' in active_df.columns:
        avg_success = f"%{active_df['Percentage'].mean():.2f}"
        passed = len(active_df[active_df['Percentage'] >= 50])
        failed = len(active_df[active_df['Percentage'] < 50])
        
    best_course = "Bilinmiyor"
    worst_course = "Bilinmiyor"
    if not num_cols.empty:
        avgs = num_cols.mean()
        best_course = f"{avgs.idxmax()} ({avgs.max():.2f})"
        worst_course = f"{avgs.idxmin()} ({avgs.min():.2f})"
        
    summary = f"""
- Toplam satır sayısı: {active_df.shape[0]}
- Toplam sütun sayısı: {active_df.shape[1]}
- Sütun isimleri: {', '.join(active_df.columns)}
- Sayısal sütunlar: {len(num_cols.columns)} adet ({', '.join(num_cols.columns)})
- Kategorik sütunlar: {len(cat_cols.columns)} adet ({', '.join(cat_cols.columns)})
- Eksik veri sayısı: {missing_count}
- Ortalama başarı: {avg_success}
- Başarılı öğrenci sayısı: {passed}
- Başarısız öğrenci sayısı: {failed}
- En yüksek ortalamaya sahip sütun: {best_course}
- En düşük ortalamaya sahip sütun: {worst_course}
- Kullanılan analiz sütunları (hedef): {', '.join(TARGET_COLS)}
"""
    return summary

def local_chatbot_response(user_input, active_df):
    norm_q = normalize_question(user_input)
    
    if active_df is None:
        return "Veri seti henüz yüklenmedi."

    # 0. Makine Öğrenmesi Soruları
    if any(q in norm_q for q in ['en iyi algoritma', 'en iyi model', 'best model', 'best algorithm']):
        if best_model_info:
            return (f"En iyi makine öğrenmesi modeli: <b>{best_model_info['name']}</b><br>"
                    f"- F1 Score: <b>{best_model_info['f1']}</b><br>"
                    f"- Accuracy: <b>{best_model_info['accuracy']}</b><br>"
                    f"- Precision: <b>{best_model_info['precision']}</b><br>"
                    f"- Recall: <b>{best_model_info['recall']}</b>")
        return "Makine öğrenmesi modeli henüz çalıştırılmamış veya veri seti uygun değil."

    if any(q in norm_q for q in ['accuracy', 'dogruluk', 'doğruluk']):
        if ml_results is not None:
            lines = [f"- {row['Algorithm']}: <b>{row['Accuracy']}</b>" for _, row in ml_results.iterrows()]
            return f"Modellerin Accuracy (Doğruluk) değerleri:<br>{'<br>'.join(lines)}"
        return "Makine öğrenmesi modeli henüz çalıştırılmamış."

    if any(q in norm_q for q in ['f1 score', 'f1 skoru', 'f1score']):
        if ml_results is not None:
            best_f1 = ml_results.iloc[0]
            return (f"F1 Score, modelin precision ve recall dengesini ölçen bir metriktir.<br><br>"
                    f"En yüksek F1 Score: <b>{best_f1['Algorithm']}</b> — <b>{best_f1['F1 Score']}</b>")
        return "Makine öğrenmesi modeli henüz çalıştırılmamış."

    if any(q in norm_q for q in ['hangi algoritmalar', 'makine ogrenmesi', 'ml algoritma', 'kullanilan algoritmalar']):
        algos = [
            'Logistic Regression', 'Decision Tree', 'Random Forest',
            'KNN', 'SVM', 'Naive Bayes', 'Gradient Boosting', 'AdaBoost'
        ]
        algo_str = '<br>'.join([f'- {a}' for a in algos])
        return f"Projede kullanılan 8 makine öğrenmesi algoritması:<br>{algo_str}"

    if any(q in norm_q for q in ['model karsilastirma', 'model sonuc', 'model kiyaslama', 'model comparison']):
        if ml_results is not None:
            best_f1 = ml_results.iloc[0]
            worst_f1 = ml_results.iloc[-1]
            return (f"Model Karşılaştırma Sonuçları:<br><br>"
                    f"En başarılı model: <b>{best_f1['Algorithm']}</b> (F1: {best_f1['F1 Score']})<br>"
                    f"En düşük performanslı model: <b>{worst_f1['Algorithm']}</b> (F1: {worst_f1['F1 Score']})<br><br>"
                    f"Toplam <b>{len(ml_results)}</b> algoritma test edilmiştir.")
        return "Makine öğrenmesi modeli henüz çalıştırılmamış veya veri seti uygun değil."

    # 1. Genel Veri Soruları
    if any(q in norm_q for q in ['kac satir', 'satir sayisi']):
        return f"Veri setinde toplam <b>{active_df.shape[0]}</b> satır (öğrenci/kayıt) bulunmaktadır."
    elif any(q in norm_q for q in ['kac sutun', 'sutun sayisi']):
        return f"Veri setinde toplam <b>{active_df.shape[1]}</b> sütun bulunmaktadır."
    elif any(q in norm_q for q in ['sutun isimleri', 'hangi sutunlar']):
        cols = ", ".join(active_df.columns.tolist())
        return f"Veri setindeki sütunlar şunlardır:<br><b>{cols}</b>"
    elif any(q in norm_q for q in ['veri seti ozeti', 'ozet']):
        num_cols = len(active_df.select_dtypes(include=['number']).columns)
        cat_cols = len(active_df.select_dtypes(include=['object', 'string']).columns)
        return f"Veri seti özeti:<br>- Toplam Satır: <b>{active_df.shape[0]}</b><br>- Toplam Sütun: <b>{active_df.shape[1]}</b><br>- Sayısal Sütunlar: <b>{num_cols}</b><br>- Kategorik Sütunlar: <b>{cat_cols}</b>"
    elif any(q in norm_q for q in ['eksik', 'bos', 'null']):
        missing = active_df.isnull().sum().sum()
        if missing > 0:
            return f"Veri setinde toplam <b>{missing}</b> adet eksik (boş) değer bulunmaktadır."
        return "Veri setinde hiç eksik (boş) değer bulunmamaktadır. Veri tertemiz!"

    # 2. Özel Sütun Yakalama (Synonym Mapping & Dinamik Arama)
    words = norm_q.split()
    target_col = None
    
    synonyms = {
        'cinsiyet': ['sex', 'gender', 'cinsiyet'],
        'sex': ['sex', 'gender', 'cinsiyet'],
        'gender': ['sex', 'gender', 'cinsiyet'],
        'yas': ['age', 'yas', 'yaş'],
        'age': ['age', 'yas', 'yaş'],
        'okul': ['school', 'okul', 'campus'],
        'school': ['school', 'okul', 'campus'],
        'not': TARGET_COLS + ['Percentage', 'score'],
        'basari': TARGET_COLS + ['Percentage', 'score']
    }

    matched_cols = []
    # Eş anlamlıları ara
    for w in words:
        if w in synonyms:
            for s in synonyms[w]:
                if s in active_df.columns:
                    matched_cols.append(s)
                    
    # Direkt sütun adını ara
    for c in active_df.columns:
        norm_c = normalize_question(c)
        if norm_c and norm_c in norm_q:
            matched_cols.append(c)

    if matched_cols:
        col = matched_cols[0] # İlk eşleşeni al
        is_numeric = pd.api.types.is_numeric_dtype(active_df[col])
        is_categorical = pd.api.types.is_object_dtype(active_df[col]) or pd.api.types.is_string_dtype(active_df[col])
        
        # Soru türünü anlama
        if any(q in norm_q for q in ['ortalama', 'mean']):
            if is_numeric:
                return f"<b>{col}</b> sütunu ortalaması: <b>{active_df[col].mean():.2f}</b>"
            return f"<b>{col}</b> sayısal bir sütun olmadığı için ortalaması hesaplanamaz."
        elif any(q in norm_q for q in ['en yuksek', 'max']):
            if is_numeric:
                return f"<b>{col}</b> sütunundaki en yüksek değer: <b>{active_df[col].max()}</b>"
        elif any(q in norm_q for q in ['en dusuk', 'min']):
            if is_numeric:
                return f"<b>{col}</b> sütunundaki en düşük değer: <b>{active_df[col].min()}</b>"
        elif any(q in norm_q for q in ['dagilim', 'farkli', 'hangi']):
            if is_categorical:
                counts = active_df[col].value_counts()
                dist_str = "<br>".join([f"- {k}: <b>{v}</b>" for k, v in counts.items()])
                return f"<b>{col}</b> sütunu dağılımı:<br>{dist_str}"
            else:
                return f"<b>{col}</b> sayısal bir sütundur, benzersiz değer sayısı: <b>{active_df[col].nunique()}</b>"
        
        # Eğer sadece sütun adı söylenmişse genel bilgisini ver
        if is_numeric:
            return f"<b>{col}</b> (Sayısal):<br>- Ortalama: {active_df[col].mean():.2f}<br>- Min: {active_df[col].min()}<br>- Max: {active_df[col].max()}<br>- Medyan: {active_df[col].median()}"
        elif is_categorical:
            mode_val = active_df[col].mode()[0]
            unique_count = active_df[col].nunique()
            return f"<b>{col}</b> (Kategorik):<br>- Farklı Değer Sayısı: {unique_count}<br>- En Sık Tekrar Eden: <b>{mode_val}</b>"

    # 3. Sayısal ve Kategorik Genel Sorular
    num_df = active_df.select_dtypes(include=['number'])
    cat_df = active_df.select_dtypes(include=['object', 'string'])
    
    if any(q in norm_q for q in ['en yuksek ortalama', 'en basarili ders']):
        if not num_df.empty:
            avgs = num_df.mean()
            return f"En yüksek ortalamaya sahip sütun: <b>{avgs.idxmax()}</b> ({avgs.max():.2f})"
        return "Sayısal sütun bulunamadı."
        
    elif any(q in norm_q for q in ['en dusuk ortalama', 'en zayif ders']):
        if not num_df.empty:
            avgs = num_df.mean()
            return f"En düşük ortalamaya sahip sütun: <b>{avgs.idxmin()}</b> ({avgs.min():.2f})"
        return "Sayısal sütun bulunamadı."
        
    elif any(q in norm_q for q in ['kategorik sutunlar']):
        if not cat_df.empty:
            cols = ", ".join(cat_df.columns.tolist())
            return f"Kategorik sütunlar şunlardır:<br><b>{cols}</b>"
        return "Kategorik sütun bulunmamaktadır."

    elif any(q in norm_q for q in ['basarili ogrenci', 'gecen ogrenci']):
        if 'Percentage' in active_df.columns:
            passed = len(active_df[active_df['Percentage'] >= 50])
            return f"50 puan ve üzeri alan başarılı öğrenci sayısı: <b>{passed}</b>"
            
    elif any(q in norm_q for q in ['basarisiz ogrenci', 'kalan ogrenci']):
        if 'Percentage' in active_df.columns:
            failed = len(active_df[active_df['Percentage'] < 50])
            return f"50 puan altı alan başarısız öğrenci sayısı: <b>{failed}</b>"

    elif any(q in norm_q for q in ['ortalama basari', 'genel ortalama']):
        if 'Percentage' in active_df.columns:
            return f"Tüm öğrencilerin genel başarı (ortalama) yüzdesi: <b>%{active_df['Percentage'].mean():.2f}</b>"

    # 4. Dinamik Şablon Hata Yakalama (olmayan sütunlar için)
    match = re.search(r'([a-z0-9_]+)\s+(ortalamasi|dagilimi|en yuksek|en dusuk)', norm_q)
    if match:
        unknown_col = match.group(1)
        return f"Veri setinizde <b>'{unknown_col}'</b> adında bir sütun veya eşleşen bir özellik bulunamadı. Lütfen sütun isimlerini kontrol edin."

    # Anlaşılamadı Fallback
    return ("Üzgünüm, sorunuzu tam anlayamadım.<br><br>"
            "<b>Şunu sorabilirsiniz:</b><br>"
            "- Veri setinde kaç satır var?<br>"
            "- Sütun isimleri nelerdir?<br>"
            "- Eksik veri var mı?<br>"
            "- Ortalama başarı kaç?<br>"
            "- En başarılı ders hangisi?<br>"
            "- age ortalaması kaç?<br>"
            "- sex dağılımı nedir?<br>"
            "- En iyi algoritma hangisi?<br>"
            "- Model karşılaştırma sonucu nedir?<br>"
            "- Hangi algoritmalar kullanıldı?")

def gemini_chatbot_response(question, summary):
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        prompt = f"""
Sen EduVision adlı öğrenci başarı tahmin sistemi için çalışan bir analiz asistanısın.
Kullanıcıya sadece verilen veri seti özetine göre cevap ver.
Bilmediğin veya özette olmayan bilgiyi uydurma.
Cevapları Türkçe ver.
Cevapları kısa, net ve anlaşılır yaz.
Eğer kullanıcı genel soru sorarsa veri seti üzerinden yorum yap.
Eğer soru veri setiyle ilgili değilse kibarca sadece veri analizi hakkında yardımcı olabileceğini söyle.

Veri seti özeti:
{summary}

Kullanıcı sorusu:
{question}
"""
        response = model.generate_content(prompt)
        text = response.text.replace("\n", "<br>") 
        return text
    except Exception as e:
        return None

def get_chatbot_response(user_input):
    if GEMINI_API_KEY and GEMINI_API_KEY != "buraya_api_key_yaz" and GEMINI_API_KEY.strip() != "":
        summary = get_dataset_summary(df)
        gemini_reply = gemini_chatbot_response(user_input, summary)
        if gemini_reply:
            return gemini_reply
            
    return local_chatbot_response(user_input, df)

@app.route('/')
def index():
    images = [
        "1_overview_dashboard.png",
        "2_gender_analysis_dashboard.png",
        "3_parental_education_dashboard.png",
        "4_lunch_impact_dashboard.png",
        "5_test_preparation_dashboard.png",
        "6_correlation_dashboard.png"
    ]
    
    # İstatistikleri Hesapla
    total_students = len(df)
    avg_success = round(df['Percentage'].mean(), 1) if 'Percentage' in df.columns else 0
    
    avgs = {col: df[col].mean() for col in TARGET_COLS}
    best_course = max(avgs, key=avgs.get) if avgs else "Bilinmiyor"
    worst_course = min(avgs, key=avgs.get) if avgs else "Bilinmiyor"
    
    passed = len(df[df['Percentage'] >= 50])
    failed = len(df) - passed
    
    stats = {
        'total_students': total_students,
        'avg_success': avg_success,
        'best_course': best_course,
        'worst_course': worst_course,
        'passed': passed,
        'failed': failed
    }

    dynamic_cat_col = None
    if df is not None:
        cat_cols = df.select_dtypes(include=['object', 'string']).columns.tolist()
        priority_cols = ['race/ethnicity', 'ethnicity', 'group', 'school', 'sex', 'address']
        for col in priority_cols:
            if col in cat_cols:
                dynamic_cat_col = col
                break
        if not dynamic_cat_col and cat_cols:
            dynamic_cat_col = cat_cols[0]
            
    # ML sonuçlarını template-safe listeye dönüştür
    ml_results_list = []
    if ml_results is not None and not ml_results.empty:
        from types import SimpleNamespace
        for _, row in ml_results.iterrows():
            ml_results_list.append(SimpleNamespace(
                Algorithm=row['Algorithm'],
                Accuracy=row['Accuracy'],
                Precision=row['Precision'],
                Recall=row['Recall'],
                F1Score=row['F1 Score'],
            ))

    return render_template('index.html', images=images, stats=stats, df=df, dynamic_cat_col=dynamic_cat_col,
                           ml_results=ml_results, best_model_info=best_model_info,
                           ml_results_list=ml_results_list)

@app.route('/chat')
def chat():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    data = request.get_json()
    message = data.get('message', '')
    response = get_chatbot_response(message)
    return jsonify({"response": response})

@app.route('/api/chat/stream', methods=['POST'])
def chat_stream():
    """Gemini streaming endpoint — token-by-token SSE."""
    data = request.get_json()
    message = data.get('message', '')
    
    # Gemini API kullanılabilir mi kontrol et
    gemini_available = GEMINI_API_KEY and GEMINI_API_KEY != "buraya_api_key_yaz" and GEMINI_API_KEY.strip() != ""
    
    if not gemini_available:
        # Fallback: Gemini yoksa yerel yanıtı tek parça gönder
        response = local_chatbot_response(message, df)
        def fallback_gen():
            yield f"data: {response}\n\n"
            yield "data: [DONE]\n\n"
        return Response(stream_with_context(fallback_gen()), content_type='text/event-stream')
    
    # Veri seti özetini al
    summary = get_dataset_summary(df)
    
    # ML sonuçlarını da ekle
    ml_context = ""
    if ml_results is not None and best_model_info is not None:
        ml_context = f"""\nMakine Öğrenmesi Sonuçları:
- En iyi model: {best_model_info['name']} (F1: {best_model_info['f1']})
- Kullanılan algoritmalar: Logistic Regression, Decision Tree, Random Forest, KNN, SVM, Naive Bayes, Gradient Boosting, AdaBoost"""
    
    prompt = f"""Sen EduVision adlı öğrenci başarı tahmin sistemi için çalışan bir analiz asistanısın.
Kullanıcıya sadece verilen veri seti özetine göre cevap ver.
Bilmediğin veya özette olmayan bilgiyi uydurma.
Cevapları Türkçe ver.
Cevapları kısa, net ve anlaşılır yaz.
Eğer kullanıcı genel soru sorarsa veri seti üzerinden yorum yap.
Eğer soru veri setiyle ilgili değilse kibarca sadece veri analizi hakkında yardımcı olabileceğini söyle.

Veri seti özeti:
{summary}
{ml_context}

Kullanıcı sorusu:
{message}"""
    
    def generate():
        try:
            model = genai.GenerativeModel('gemini-2.0-flash')
            response = model.generate_content(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield f"data: {chunk.text}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            # Gemini hatası → yerel fallback
            fallback = local_chatbot_response(message, df)
            yield f"data: {fallback}\n\n"
            yield "data: [DONE]\n\n"
    
    return Response(stream_with_context(generate()), content_type='text/event-stream')

@app.route('/api/upload-csv', methods=['POST'])
def upload_csv():
    global df, TARGET_COLS
    if 'file' not in request.files:
        return jsonify({"error": "Dosya bulunamadı."}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Dosya seçilmedi."}), 400
        
    if not file.filename.endswith('.csv'):
        return jsonify({"error": "Lütfen sadece CSV dosyası yükleyin."}), 400

    try:
        new_df = pd.read_csv(file)
        
        excluded_words = ['id', 'index', 'student_id', 'school_id', 'code', 'number', 'phone', 'year', 'age']
        all_num_cols = new_df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        
        num_cols = [c for c in all_num_cols if not any(ex in c.lower() for ex in excluded_words)]
        
        targets = []
        if set(['G1', 'G2', 'G3']).issubset(new_df.columns):
            targets = ['G1', 'G2', 'G3']
        elif set(['math score', 'reading score', 'writing score']).issubset(new_df.columns):
            targets = ['math score', 'reading score', 'writing score']
        elif set(['math', 'reading', 'writing']).issubset(new_df.columns):
            targets = ['math', 'reading', 'writing']
        else:
            keywords = ['score', 'grade', 'mark', 'exam', 'final', 'result', 'point', 'not', 'puan', 'başarı', 'basari']
            matched_cols = [c for c in num_cols if any(k in c.lower() for k in keywords)]
            if len(matched_cols) > 0:
                targets = matched_cols
            else:
                targets = num_cols[:3]
                
        if len(targets) == 0:
            return jsonify({"error": "Bu CSV dosyasında analiz yapılabilecek uygun sayısal başarı verisi bulunamadı."}), 400
            
        used_cols_for_analysis = targets[:3] if len(targets) > 3 else targets
        
        max_val = new_df[used_cols_for_analysis].max().max()
        avg_series = new_df[used_cols_for_analysis].mean(axis=1)
        
        if max_val <= 1:
             new_df['Percentage'] = avg_series * 100
        elif max_val <= 20:
             new_df['Percentage'] = (avg_series / 20) * 100
        else:
             new_df['Percentage'] = avg_series
            
        def get_grade(percentage):
            if percentage >= 80: return 'A'
            elif percentage >= 70: return 'B'
            elif percentage >= 60: return 'C'
            elif percentage >= 50: return 'D'
            else: return 'F'
            
        new_df['grade'] = new_df['Percentage'].apply(get_grade)
            
        required_cats = ['gender', 'parental level of education', 'lunch', 'test preparation course']
        for cat in required_cats:
            if cat not in new_df.columns:
                new_df[cat] = 'Bilinmiyor'
            
        df = new_df
        TARGET_COLS = used_cols_for_analysis
        generate_dashboards_from_df(df, used_cols=TARGET_COLS)
        
        # Makine Öğrenmesi Pipeline yeniden çalıştır
        global ml_results, best_model_info
        try:
            ml_results, best_model_info = run_ml_pipeline(df, TARGET_COLS)
            if ml_results is not None:
                generate_ml_comparison_chart(ml_results)
        except Exception:
            ml_results, best_model_info = None, None
        
        return jsonify({"success": True, "message": f"Dosya başarıyla yüklendi. Analiz için kullanılan sütunlar: {', '.join(TARGET_COLS)}"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/dashboard_outputs/<filename>')
def dashboard_images(filename):
    return send_from_directory('dashboard_outputs', filename)

@app.route('/download-report')
def download_report():
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # PDF Renk Paleti (HexColor objects)
    primary = HexColor('#4f46e5')
    secondary = HexColor('#0ea5e9')
    success = HexColor('#10b981')
    warning = HexColor('#ef4444')
    bg_light = HexColor('#f3f4f6')
    text_dark = HexColor('#1f2937')
    text_light = HexColor('#6b7280')
    
    def draw_footer_and_page(c_canvas, page_num):
        c_canvas.setFont("Helvetica-Oblique", 9)
        c_canvas.setFillColor(text_light)
        c_canvas.drawCentredString(width / 2.0, 30, "Generated by EduVision System")
        c_canvas.drawString(width - 70, 30, f"Page {page_num}")
    
    page = 1
    
    # 1. Renkli Header
    p.setFillColor(primary)
    p.rect(0, height - 100, width, 100, fill=1, stroke=0)
    
    p.setFillColor(white)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(40, height - 40, "EDUVISION Akademik Performans Analizi Raporu")
    
    p.setFont("Helvetica", 12)
    p.drawString(40, height - 60, "Ogrenci Basari Tahmin Sistemi")
    
    current_date = datetime.now().strftime("%d %B %Y %H:%M")
    p.setFont("Helvetica-Oblique", 10)
    p.drawRightString(width - 40, height - 40, current_date)
    
    # 2. KPI Kartları (Veriler)
    total_st = len(df)
    avg_percentage = df['Percentage'].mean() if 'Percentage' in df.columns else 0
    passed = len(df[df['Percentage'] >= 50]) if 'Percentage' in df.columns else 0
    failed = len(df) - passed
    
    avgs = {col: df[col].mean() for col in TARGET_COLS}
    best_course = max(avgs, key=avgs.get) if avgs else "Bulunamadi"
    worst_course = min(avgs, key=avgs.get) if avgs else "Bulunamadi"
    
    kpis = [
        {"title": "Toplam Ogrenci", "value": str(total_st), "color": primary},
        {"title": "Ortalama Basari", "value": f"%{avg_percentage:.1f}", "color": secondary},
        {"title": "Basarili Ogrenci", "value": str(passed), "color": success},
        {"title": "Basarisiz Ogrenci", "value": str(failed), "color": warning},
        {"title": "En Basarili Ders", "value": str(best_course).title(), "color": primary},
        {"title": "En Zayif Ders", "value": str(worst_course).title(), "color": warning}
    ]
    
    # KPI Grid Çizimi
    start_y = height - 150
    box_w = 160
    box_h = 70
    padding_x = (width - (3 * box_w)) / 4
    
    row, col = 0, 0
    for i, kpi in enumerate(kpis):
        x = padding_x + col * (box_w + padding_x)
        y = start_y - row * (box_h + 20)
        
        # Arka plan ve border
        p.setFillColor(bg_light)
        p.setStrokeColor(kpi["color"])
        p.setLineWidth(1)
        p.roundRect(x, y - box_h, box_w, box_h, 8, fill=1, stroke=1)
        
        # Başlık
        p.setFillColor(text_light)
        p.setFont("Helvetica", 10)
        p.drawCentredString(x + box_w/2, y - 20, kpi["title"])
        
        # Değer
        p.setFillColor(kpi["color"])
        p.setFont("Helvetica-Bold", 14)
        p.drawCentredString(x + box_w/2, y - 50, kpi["value"])
        
        col += 1
        if col == 3:
            col = 0
            row += 1
            
    cursor_y = start_y - (2 * box_h) - 60
    
    # 4. Analiz Özeti
    p.setFillColor(primary)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, cursor_y, "Analiz Ozeti")
    p.setStrokeColor(secondary)
    p.line(40, cursor_y - 5, 200, cursor_y - 5)
    
    p.setFillColor(text_dark)
    p.setFont("Helvetica", 11)
    used_cols_str = ", ".join(TARGET_COLS) if TARGET_COLS else "Yok"
    p.drawString(40, cursor_y - 25, f"- Kullanilan Sutunlar: {used_cols_str}")
    p.drawString(40, cursor_y - 45, f"- Basari Orani: %{avg_percentage:.1f}")
    
    # 5. Kısa Sonuç
    cursor_y -= 80
    p.setFillColor(primary)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, cursor_y, "Kisa Sonuc")
    p.line(40, cursor_y - 5, 200, cursor_y - 5)
    
    p.setFillColor(text_dark)
    p.setFont("Helvetica", 11)
    p.drawString(40, cursor_y - 25, "Ogrencilerin genel basari ortalamasi orta seviyededir. Basarili ve basarisiz")
    p.drawString(40, cursor_y - 40, "ogrenciler arasindaki fark sistem tarafindan analiz edilmistir.")
    
    # 6. Yorum
    cursor_y -= 75
    p.setFillColor(primary)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, cursor_y, "Yorum")
    p.line(40, cursor_y - 5, 200, cursor_y - 5)
    
    p.setFillColor(text_dark)
    p.setFont("Helvetica", 11)
    p.drawString(40, cursor_y - 25, "Bu rapor, ogrencilerin akademik performansini veri odakli sekilde")
    p.drawString(40, cursor_y - 40, "degerlendirmek icin olusturulmustur. Dusuk basari gosteren ogrenciler")
    p.drawString(40, cursor_y - 55, "icin destekleyici calismalar onerilmektedir.")
    
    draw_footer_and_page(p, page)
    p.showPage()
    page += 1
    
    # 7. Dashboards (Overview, Gender, Test Prep, Correlation, Binning, Histogram, Dynamic Group)
    dashboards = [
        ("Overview Dashboard", "1_overview_dashboard.png"),
        ("Gender Analysis Dashboard", "2_gender_analysis_dashboard.png"),
        ("Test Preparation Dashboard", "5_test_preparation_dashboard.png"),
        ("Correlation Dashboard", "6_correlation_dashboard.png"),
        ("Binning Dashboard", "7_binning_dashboard.png"),
        ("Histogram Dashboard", "8_histogram_dashboard.png"),
        ("Dynamic Group Analysis Dashboard", "9_dynamic_group_dashboard.png")
    ]
    
    img_width = 480
    img_height = 270
    
    y_pos = height - 80
    for title, filename in dashboards:
        img_path = os.path.join("dashboard_outputs", filename)
        if os.path.exists(img_path):
            if y_pos - img_height - 60 < 50:
                draw_footer_and_page(p, page)
                p.showPage()
                page += 1
                y_pos = height - 80
                
            p.setFillColor(primary)
            p.setFont("Helvetica-Bold", 14)
            p.drawString(50, y_pos, title)
            p.setStrokeColor(secondary)
            p.line(50, y_pos - 5, 250, y_pos - 5)
            
            p.drawImage(img_path, (width - img_width) / 2, y_pos - img_height - 20, width=img_width, height=img_height, preserveAspectRatio=True)
            y_pos -= (img_height + 80)
            
    draw_footer_and_page(p, page)
    
    # ── Makine Öğrenmesi Bölümü ──
    if ml_results is not None and not ml_results.empty:
        p.showPage()
        page += 1
        
        # Başlık
        p.setFillColor(primary)
        p.rect(0, height - 60, width, 60, fill=1, stroke=0)
        p.setFillColor(white)
        p.setFont("Helvetica-Bold", 16)
        p.drawCentredString(width / 2, height - 40, "Makine Ogrenmesi Model Karsilastirmasi")
        
        # Açıklama
        cursor_y = height - 90
        p.setFillColor(text_dark)
        p.setFont("Helvetica", 10)
        p.drawString(40, cursor_y, "Bu calismada ogrencilerin basari durumunu tahmin etmek amaciyla 8 farkli makine")
        p.drawString(40, cursor_y - 15, "ogrenmesi algoritmasi test edilmistir. Modeller, dogruluk, kesinlik, duyarlilik")
        p.drawString(40, cursor_y - 30, "ve F1 skoru metriklerine gore karsilastirilmistir.")
        
        # Tablo Başlıkları
        cursor_y -= 60
        col_x = [40, 180, 280, 370, 450, 530]
        headers = ['Algorithm', 'Accuracy', 'Precision', 'Recall', 'F1 Score']
        
        p.setFillColor(primary)
        p.rect(35, cursor_y - 5, width - 70, 20, fill=1, stroke=0)
        p.setFillColor(white)
        p.setFont("Helvetica-Bold", 9)
        for i, h in enumerate(headers):
            p.drawString(col_x[i], cursor_y, h)
        
        # Tablo Satırları
        p.setFont("Helvetica", 9)
        for idx, row in ml_results.iterrows():
            cursor_y -= 20
            if cursor_y < 100:
                draw_footer_and_page(p, page)
                p.showPage()
                page += 1
                cursor_y = height - 60
            
            # En iyi modeli vurgula
            if idx == 0:
                p.setFillColor(HexColor('#ecfdf5'))
                p.rect(35, cursor_y - 5, width - 70, 18, fill=1, stroke=0)
                p.setFillColor(success)
            else:
                p.setFillColor(text_dark)
            
            p.drawString(col_x[0], cursor_y, str(row['Algorithm']))
            p.drawString(col_x[1], cursor_y, str(row['Accuracy']))
            p.drawString(col_x[2], cursor_y, str(row['Precision']))
            p.drawString(col_x[3], cursor_y, str(row['Recall']))
            p.drawString(col_x[4], cursor_y, str(row['F1 Score']))
        
        # En İyi Model Bilgisi
        if best_model_info:
            cursor_y -= 40
            p.setFillColor(primary)
            p.setFont("Helvetica-Bold", 12)
            p.drawString(40, cursor_y, f"En Iyi Model: {best_model_info['name']}")
            p.setFont("Helvetica", 11)
            p.setFillColor(success)
            p.drawString(40, cursor_y - 20, f"F1 Score: {best_model_info['f1']}  |  Accuracy: {best_model_info['accuracy']}")
        
        # Grafik
        ml_chart_path = os.path.join('dashboard_outputs', '10_model_comparison_dashboard.png')
        if os.path.exists(ml_chart_path):
            cursor_y -= 50
            chart_w = 450
            chart_h = 250
            if cursor_y - chart_h < 50:
                draw_footer_and_page(p, page)
                p.showPage()
                page += 1
                cursor_y = height - 80
            p.drawImage(ml_chart_path, (width - chart_w) / 2, cursor_y - chart_h, width=chart_w, height=chart_h, preserveAspectRatio=True)
        
        draw_footer_and_page(p, page)
    
    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='EduStats_Analiz_Raporu.pdf', mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
