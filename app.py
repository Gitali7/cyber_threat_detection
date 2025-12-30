import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from src.preprocess import load_data, preprocess_data
from src.detectors import load_model, detect_anomalies

st.set_page_config(page_title="Cyber Threat Detector", layout="wide")

st.title("🛡️ Cyber Threat Detection System")
st.markdown("### Powered by Pretrained/Unsupervised Anomaly Detection (PyOD)")

st.sidebar.header("Configuration")
model_option = st.sidebar.selectbox("Select Model", ["ECOD", "IForest", "AutoEncoder"])
contamination = st.sidebar.slider("Sensitivity (Contamination)", 0.01, 0.5, 0.1, help="Expected proportion of anomalies in the data.")

st.write("Upload your network event logs (CSV) to detect potential intrusions.")

uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None:
    try:
        # Load Data with encoding handling
        try:
            df = pd.read_csv(uploaded_file)
        except UnicodeDecodeError:
            # Fallback for non-utf-8 encoded files (common in older datasets)
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding='ISO-8859-1')
            
        st.write("### Raw Data Preview")
        st.dataframe(df.head())
        
        if st.button("Analyze for Threats"):
            with st.spinner("Preprocessing and Scanning..."):
                # Preprocess
                X_processed, y_true, scaler = preprocess_data(df)
                
                # Load Model
                model = load_model(model_option, contamination=contamination)
                
                # Detect
                y_pred, y_scores = detect_anomalies(model, X_processed)
                
                # Add results to dataframe
                results_df = df.copy()
                results_df['Anomaly_Score'] = y_scores
                results_df['Prediction'] = y_pred
                results_df['Status'] = results_df['Prediction'].apply(lambda x: "Malicious" if x == 1 else "Normal")
                
                # Metrics
                n_malicious = np.sum(y_pred == 1)
                n_normal = len(y_pred) - n_malicious
                
                col1, col2 = st.columns(2)
                col1.metric("Normal Events", n_normal)
                col2.metric("Potential Threats Detected", int(n_malicious), delta_color="inverse")
                
                # Visualization
                st.write("### Anomaly Score Distribution")
                fig, ax = plt.subplots(figsize=(10, 4))
                ax.hist(y_scores, bins=50, color='skyblue', alpha=0.7, label='Anomaly Scores')
                ax.set_xlabel("Anomaly Score (Higher is worse)")
                ax.set_ylabel("Frequency")
                st.pyplot(fig)
                
                # Show malicious entries
                if n_malicious > 0:
                    st.warning("⚠️ The following events were flagged as malicious:")
                    st.dataframe(results_df[results_df['Prediction'] == 1])
                    
                    # [FEATURE] Download Button
                    csv = results_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="Download Analysis Report",
                        data=csv,
                        file_name="threat_detection_report.csv",
                        mime="text/csv",
                    )
                    
                    # [FEATURE] Explainability (Simple Mean Deviation)
                    st.write("### 🔍 Attack Signature Analysis")
                    st.info("Direct comparison of average feature values: Malicious vs Normal")
                    
                    # Compute mean of numerical columns for Normal vs Malicious
                    numeric_cols = results_df.select_dtypes(include=[np.number]).columns
                    # Exclude the score/prediction columns we just added
                    cols_to_exclude = ['Anomaly_Score', 'Prediction', 'label', 'class', 'attack_cat'] 
                    numeric_cols = [c for c in numeric_cols if c not in cols_to_exclude]
                    
                    if len(numeric_cols) > 0:
                        means = results_df.groupby('Status')[numeric_cols].mean()
                        if 'Malicious' in means.index and 'Normal' in means.index:
                            # Calculate % difference
                            normal_means = means.loc['Normal']
                            malicious_means = means.loc['Malicious']
                            
                            # Avoid division by zero
                            diff = ((malicious_means - normal_means) / (normal_means + 1e-9)) * 100
                            diff = diff.sort_values(ascending=False).head(5) # Top 5 deviating features
                            
                            st.write("Top features deviation (%) in Malicious packets:")
                            st.bar_chart(diff)
                else:
                    st.success("✅ No threats detected.")
                    
    except Exception as e:
        st.error(f"An error occurred: {e}")
else:
    st.info("Please upload a CSV file to begin.")
