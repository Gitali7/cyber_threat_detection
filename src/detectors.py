

def load_model(model_name="ECOD", contamination=0.1):
    """
    Load or initialize a PyOD model.
    Since we are using unsupervised approach, we initialize a fresh model
    detector to fit on the current batch or usage.
    
    Options: 'ECOD', 'IForest', 'AutoEncoder'
    """
    # Ensure contamination is within valid bounds (0, 0.5]
    contamination = max(0.001, min(0.5, contamination))
    
    if model_name == "ECOD":
        # ECOD (Empirical Cumulative Distribution Functions) is fast and parameter-free
        from pyod.models.ecod import ECOD
        clf = ECOD(contamination=contamination)
    elif model_name == "IForest":
        from pyod.models.iforest import IForest
        clf = IForest(contamination=contamination, random_state=42)
    elif model_name == "AutoEncoder":
        # AutoEncoder requires a bit more setup (epochs, etc.), keeping it simple for demo
        # This requires torch
        try:
            from pyod.models.auto_encoder import AutoEncoder
            clf = AutoEncoder(epochs=30, batch_size=64, verbose=0, contamination=contamination)
        except ImportError:
            raise ImportError("Torch is required for AutoEncoder but not installed. Please pip install torch.")
    else:
        from pyod.models.ecod import ECOD
        clf = ECOD(contamination=contamination)
    
    return clf


def detect_anomalies(model, X):
    """
    Fit the model (unsupervised) on X and detect anomalies.
    Returns:
        scores (array): Anomaly scores (higher = more anomalous)
        predictions (array): 0 (normal) or 1 (outlier)
    """
    # Fit and Predict
    model.fit(X)
    
    # binary labels (0: normal, 1: outlier)
    y_pred = model.labels_ 
    
    # raw anomaly scores
    y_scores = model.decision_scores_ 
    
    return y_pred, y_scores
