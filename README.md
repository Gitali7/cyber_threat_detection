# Cyber Threat Detection System 🛡️

A Machine Learning powered application to detect network intrusions and cyber threats using **Event Profiles** and **Pretrained Anomaly Detection Models**.

## 🚀 Key Features
- **Pretrained Models**: Leverages PyOD (Python Outlier Detection) for unsupervised anomaly detection.
- **No Training Required**: Uses methods like ECOD (Empirical Cumulative Distribution Functions) and Isolation Forest which adapt to the data provided.
- **Interactive Dashboard**: Built with Streamlit for easy log analysis.
- **Visualizations**: Anomalies vs Normal traffic distribution.

## 📂 Project Structure
```
cyber_threat_detection/
├── data/               # Folder for datasets
├── models/             # Folder for saved models
├── src/
│   ├── preprocess.py   # Data cleaning and feature extraction
│   └── detectors.py    # Model wrappers (PyOD)
├── app.py              # Main Streamlit application
├── requirements.txt    # Dependencies
└── README.md           # This file
```

## 🛠️ Setup & Installation

1.  **Clone/Naviagte** to the directory:
    ```bash
    cd cyber_threat_detection
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**:
    ```bash
    streamlit run app.py
    ```

## 📊 How to Use
1.  Open the web interface (usually `http://localhost:8501`).
2.  Upload a Network Log CSV file.
    - *Note: If you don't have one, run `python generate_sample_data.py` (if provided) or download NSL-KDD subset.*
3.  Select a Model (ECOD is recommended for speed and accuracy without tuning).
4.  Click **Analyze for Threats**.
5.  View the report of detected anomalies.

## 🧠 Methodology
We use **Unsupervised Anomaly Detection**. The model assumes that "malicious" events are rare and significantly different from "normal" background traffic in the feature space.
- **ECOD**: Unsupervised Outlier Detection Using Empirical Cumulative Distribution Functions.
- **IForest**: Isolation Forest.
- **AutoEncoder**: Neural Network based reconstruction error.
