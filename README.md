# 🎓 EDUVISION — Öğrenci Başarı Tahmin Sistemi

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Gemini_AI-Powered-4285F4?style=for-the-badge&logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Yapay zeka destekli öğrenci akademik performans analizi ve görselleştirme platformu.**

*An AI-powered student academic performance analysis and visualization platform.*

</div>

---

## 📖 Proje Hakkında / About

**EduVision**, öğrenci başarı verilerini analiz eden, 9 farklı dashboard ile görselleştiren ve Gemini AI destekli bir chatbot ile kullanıcıya doğal dilde veri içgörüleri sunan kapsamlı bir web uygulamasıdır.

**EduVision** is a comprehensive web application that analyzes student performance data, visualizes it through 9 different dashboards, and provides natural-language data insights via a Gemini AI-powered chatbot.

---

## ✨ Özellikler / Features

### 📊 Dashboard Panelleri (9 Adet)
| # | Dashboard | Açıklama |
|---|-----------|----------|
| 1 | **Overview** | Genel istatistikler, ortalama skorlar ve not dağılımı |
| 2 | **Gender Analysis** | Cinsiyete göre ders başarı karşılaştırması |
| 3 | **Parental Education** | Ebeveyn eğitim seviyesinin başarıya etkisi |
| 4 | **Lunch Impact** | Öğle yemeği türünün akademik performansa etkisi |
| 5 | **Test Preparation** | Hazırlık kursu alan/almayan öğrenci karşılaştırması |
| 6 | **Correlation Heatmap** | Dersler arası korelasyon analizi |
| 7 | **Binning** | Başarı kategorileri (Fail, Average, Good, Excellent) |
| 8 | **Histogram** | Not dağılımı ve yoğunluk grafiği |
| 9 | **Dynamic Group** | Otomatik kategorik değişken bazlı grup analizi |

### 🤖 Akıllı Chatbot
- **Gemini AI entegrasyonu** — doğal dilde Türkçe soru-cevap
- **Yerel fallback sistemi** — API olmadan da çalışan Pandas tabanlı analiz motoru
- Veri seti hakkında sorular sorabilir, istatistik alabilirsiniz

### 📁 CSV Yükleme ve Otomatik Analiz
- Herhangi bir öğrenci veri seti (CSV) yükleyebilirsiniz
- Sistem otomatik olarak başarı sütunlarını tespit eder
- Dashboard'lar yeni veriye göre yeniden oluşturulur

### 📄 PDF Rapor İndirme
- Tek tıkla profesyonel PDF raporu oluşturma
- KPI kartları, analiz özeti ve dashboard görselleri içerir

---

## 🛠️ Teknolojiler / Tech Stack

| Kategori | Teknoloji |
|----------|-----------|
| **Backend** | Python, Flask |
| **Veri Analizi** | Pandas, NumPy |
| **Görselleştirme** | Matplotlib, Seaborn |
| **Yapay Zeka** | Google Gemini AI (gemini-1.5-flash) |
| **PDF Oluşturma** | ReportLab |
| **Frontend** | HTML5, CSS3, Jinja2, JavaScript |
| **Tasarım** | Glassmorphism UI, responsive layout |

---

## 📂 Proje Yapısı / Project Structure

```
EDUVESION-YAPAYZEKA/
├── app.py                    # Ana Flask uygulaması (main backend)
├── main.py                   # Streamlit tabanlı alternatif analiz arayüzü
├── generate_dashboards.py    # 9 dashboard görselini oluşturan modül
├── StudentsPerformance.csv   # Varsayılan örnek veri seti
├── .env                      # Gemini API anahtarı (environment variables)
│
├── templates/                # Jinja2 HTML şablonları
│   ├── base.html             # Ana layout şablonu
│   ├── index.html            # Ana sayfa (dashboard panelleri)
│   └── chat.html             # Chatbot sayfası
│
├── static/
│   ├── css/style.css         # Ana stil dosyası (glassmorphism tema)
│   └── images/logo.png       # Logo görseli
│
├── dashboard_outputs/        # Otomatik oluşturulan dashboard görselleri
│   ├── 1_overview_dashboard.png
│   ├── 2_gender_analysis_dashboard.png
│   ├── ...
│   └── 9_dynamic_group_dashboard.png
│
├── dashboard/                # Vite + React tabanlı frontend (alternatif)
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
└── student-academic-performance-analysis.ipynb  # Jupyter Notebook analizi
```

---

## 🚀 Kurulum / Installation

### Gereksinimler / Prerequisites
- Python 3.10 veya üzeri
- pip (Python paket yöneticisi)

### 1. Depoyu Klonlayın / Clone the Repository
```bash
git clone https://github.com/ibrahimalshujaa/EDUVESION-YAPAYZEKA.git
cd EDUVESION-YAPAYZEKA
```

### 2. Sanal Ortam Oluşturun / Create Virtual Environment
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin / Install Dependencies
```bash
pip install flask pandas matplotlib seaborn reportlab google-generativeai python-dotenv
```

### 4. Ortam Değişkenlerini Ayarlayın / Configure Environment Variables
`.env` dosyasını düzenleyin:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

> **Not:** Gemini API anahtarı olmadan da chatbot yerel Pandas motoru ile çalışır.

### 5. Uygulamayı Başlatın / Run the Application
```bash
python app.py
```

Tarayıcınızda açın: **http://127.0.0.1:5000**

---

## 📸 Ekran Görüntüleri / Screenshots

### Ana Sayfa — Genel Değerlendirme
KPI kartları ile öğrenci sayısı, başarı ortalaması, en başarılı/zayıf dersler gösterilir.

### Dashboard Panelleri
Sekmeli arayüz ile 9 farklı analiz dashboarduna erişilebilir.

### Chatbot
Gemini AI destekli doğal dilde soru-cevap arayüzü.

---

## 💬 Chatbot Kullanımı / Chatbot Usage

Chatbot'a Türkçe veya İngilizce sorular sorabilirsiniz:

| Örnek Soru | Yanıt Türü |
|-------------|------------|
| `Veri setinde kaç satır var?` | Satır sayısı |
| `Sütun isimleri nelerdir?` | Sütun listesi |
| `Ortalama başarı kaç?` | Genel ortalama yüzdesi |
| `En başarılı ders hangisi?` | En yüksek ortalamaya sahip sütun |
| `Eksik veri var mı?` | Eksik değer kontrolü |
| `Gender dağılımı nedir?` | Cinsiyet bazlı dağılım |
| `Math score ortalaması kaç?` | Belirli sütun ortalaması |

---

## 📤 CSV Yükleme / Upload Custom Data

1. Ana sayfadaki **"CSV Dosyası Yükle"** butonuna tıklayın
2. Öğrenci başarı verisi içeren bir CSV dosyası seçin
3. **"Yükle ve Analiz Et"** butonuna tıklayın
4. Sistem otomatik olarak:
   - Başarı sütunlarını tespit eder (`score`, `grade`, `mark`, `exam` vb.)
   - Yüzde ve harf notu hesaplar
   - 9 dashboard'u yeniden oluşturur
   - Sayfayı günceller

---

## 🧪 Desteklenen Veri Formatları / Supported Data Formats

Sistem aşağıdaki sütun kalıplarını otomatik olarak tanır:

- `math score`, `reading score`, `writing score`
- `G1`, `G2`, `G3` (Portekiz öğrenci veri seti)
- `math`, `reading`, `writing`
- `score`, `grade`, `mark`, `exam`, `final`, `result` içeren sütunlar
- Herhangi 3 sayısal sütun (fallback)

---

## 👥 Katkıda Bulunanlar / Contributors

- **Ibrahim Alshujaa** — Geliştirici / Developer

---

## 📜 Lisans / License

Bu proje eğitim amaçlı geliştirilmiştir.  
This project was developed for educational purposes.

---

<div align="center">

**⭐ Bu projeyi beğendiyseniz yıldız vermeyi unutmayın! ⭐**

*If you found this project useful, please give it a star!*

</div>
