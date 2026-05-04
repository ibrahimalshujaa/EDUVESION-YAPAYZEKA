# Modern UI React Dashboard Implementation Plan

The current application is a functional Streamlit dashboard (`main.py`) that handles file uploads (CSV, Excel, Images, PDFs) and displays data visualizations for student performance. Streamlit is great for quick data apps, but it has significant limitations when it comes to custom, professional, and "WOW" aesthetics.

To meet your requirement of a **modern, highly professional, and amazing UI**, I propose rebuilding this dashboard as a modern **React Web Application**. 

## User Review Required

> [!IMPORTANT]
> Since we are moving from Python to a React web app, data parsing will happen directly in the browser. Before I begin, please review and approve this technical approach. Do you prefer this complete React overhaul for the premium UI, or did you want to stick strictly to Python/Streamlit and only try to enhance Streamlit's native styling (which will have visual limitations)?

## Proposed Changes

We will create a new Vite + React project in your directory containing the following:

### 1. Modern Tech Stack
- **Framework**: React via Vite for lightning-fast development and optimized modern UI capabilities.
- **Styling**: Premium Vanilla CSS focusing on "glassmorphism", smooth gradients, dark mode features, and micro-animations to give it a living, dynamic feel.
- **Data Parsing APIs**: `papaparse` for CSVs, allowing you to drag and drop your data effortlessly.
- **Charts**: `recharts` to render stunning, interactive data visualizations that replicate your Streamlit Seaborn/Matplotlib graphs (Correlation, Gender, Race, Distribution).

### 2. File Outline

#### [NEW] `index.html` & `package.json`
Vite entry points configured for React.

#### [NEW] `src/index.css`
A comprehensive design system featuring specific colors (e.g., deep purples/blues for a modern dark mode or vibrant light aesthetic), typography (Google Fonts like 'Inter' or 'Outfit'), and animation utilities.

#### [NEW] `src/App.jsx`
The main routing and layout shell of the dashboard.

#### [NEW] `src/components/UploadArea.jsx`
A visually impressive drag-and-drop zone replacing the standard file uploader button.

#### [NEW] `src/components/Dashboard.jsx`
The visual core. This will replace the Streamlit sidebar/selectbox with a beautiful, unified grid layout displaying:
1. **Correlation Metrics/Heatmap**
2. **Scores by Gender** (Interactive Bar Charts)
3. **Scores by Race** (Interactive Bar Charts)
4. **Score Distribution** (Smooth Area/Line Charts)

#### [NEW] `src/utils/dataParser.js`
Logic to parse CSV/Excel/PDF/Images locally in the browser.

## Open Questions

> [!WARNING]
> 1. **Data Focus**: The current Streamlit app supports PDF, CSV, Excel, and Images. Since the charts are specifically hardcoded to look for "math score", "reading score", "writing score" (from the common Student Performance Kaggle Dataset), do you want this new UI to heavily prioritize this specific dataset structure? 
> 2. **Design Preference**: Do you prefer a sleek **Dark Mode** dashboard (highly popular for modern analytics) or a clean, vibrant **Light Mode** dashboard?

## Verification Plan

### Automated Tests
- Standard Vite React build test (`npm run build`) to ensure all components compile without errors.

### Manual Verification
- We will run the local development server (`npm run dev`), upload sample student performance data via the frontend interface, and verify that the graphs accurately reflect the correct averages and metrics similar to the output from the pandas aggregations in `main.py`.
