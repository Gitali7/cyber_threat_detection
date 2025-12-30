# Cyber Threat Detection Project Overview

## 1. Why We Are Building This (Purpose)
The primary goal of this project is to **detect network intrusions and cyber threats** (such as DoS attacks, probes, or unauthorized access) in a network environment.

Traditional signature-based detection can only find *known* attacks. We are building an **Unsupervised Anomaly Detection System** because:
- **Zero-Day Attacks**: New, unknown attacks do not have existing signatures.
- **Data Imbalance**: In real-world network traffic, malicious events are extremely rare compared to normal traffic. Standard supervised learning often struggles with such severe class imbalance.
- **Adaptability**: An unsupervised system learns "what is normal" from the data itself and flags anything that deviates significantly, making it adaptable to different network environments without manual labeling.

## 2. Detailed Data Steps (Pipeline)
The application follows a strict data processing pipeline (`src/preprocess.py` and `app.py`):

1.  **Data Ingestion**:
    - The user uploads a CSV file containing network event logs (e.g., protocol type, packet size, flags).
    - If the file has encoding issues (common with older datasets like KDD Cup '99), the system automatically retries with 'ISO-8859-1'.

2.  **Label Handling**:
    - If the dataset contains ground-truth labels (e.g., columns like `label`, `class`, or `attack_cat`), they are separated and stored for **validation purposes only**.
    - The actual detection models *do not* see these labels during the "training/fitting" phase, ensuring the process remains unsupervised.

3.  **Missing Value Imputation**:
    - Any missing values (`NaN`) are filled with `0` to ensure mathematical stability for the models.

4.  **Categorical Encoding**:
    - **High Cardinality Check**: The system scans for categorical columns with too many unique values (e.g., >50, like specific IP addresses or IDs). These are dropped to prevent memory explosion and overfitting.
    - **One-Hot Encoding**: Remaining categorical features (like `protocol_type` or `service`) are converted into numerical binary vectors (0s and 1s) using `pd.get_dummies`.

5.  **Normalization (Scaling)**:
    - All numerical features are scaled using `MinMaxScaler` to a range of `[0, 1]`.
    - This is critical because distance-based anomaly detection models are sensitive to the scale of input data (e.g., "Duration=5000" shouldn't dominate "Num_Failed_Logins=2").

## 3. Techniques & Methodology
We utilize the **PyOD (Python Outlier Detection)** library to implement state-of-the-art unsupervised algorithms.

### A. ECOD (Empirical Cumulative Distribution Functions)
- **What it is**: A parameter-free, probability-based detection method.
- **How it works**: It estimates the distribution of the data for each dimension and flags observations that lie in the "tails" (extreme ends) of these distributions.
- **Why we use it**:
    - **Speed**: Extremely fast to train and predict.
    - **No Hyperparameters**: Does not require tuning (like "number of neighbors"), making it robust for users who aren't ML experts.
    - **Interpretability**: It works independently on features, making it easier to see *which* feature contributed to the anomaly score.

### B. Isolation Forest (IForest)
- **What it is**: A tree-based ensemble method.
- **How it works**: It randomly selects a feature and a split value to isolate observations. Anomalies (which are few and different) are easier to isolate and end up with shorter path lengths in the trees.
- **Why we use it**:
    - **Industry Standard**: It is one of the most effective algorithms for high-dimensional anomaly detection.
    - **Robustness**: Efficient at handling complex, non-linear relationships in data.

### C. AutoEncoder
- **What it is**: A Neural Network designed to learn a compressed representation of the data.
- **How it works**: It tries to compress the input (Encoder) and then reconstruct it (Decoder). It is trained on the majority "normal" data.
- **Why we use it**:
    - **Reconstruction Error**: When it encounters an anomaly (malicious traffic), it fails to reconstruct it accurately, resulting in a high "reconstruction error" which serves as the anomaly score.
    - **Non-Linearity**: Captures very complex patterns that statistical methods might miss.

## Summary
By combining robust preprocessing with advanced unsupervised learning, the system provides a "safety net" that can identify suspicious network activity purely by recognizing that **"this looks different from the usual traffic."**
