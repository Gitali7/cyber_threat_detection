import pandas as pd
import numpy as np

def generate_synthetic_data(num_samples=1000, contamination=0.1):
    """
    Generates a synthetic network log dataset roughly mimicking KDD structure.
    """
    print(f"Generating {num_samples} samples with {contamination} contamination...")
    
    # Normal traffic simulation
    n_normal = int(num_samples * (1 - contamination))
    normal_data = {
        'duration': np.random.exponential(scale=2, size=n_normal),
        'src_bytes': np.random.normal(loc=200, scale=50, size=n_normal),
        'dst_bytes': np.random.normal(loc=5000, scale=1000, size=n_normal),
        'count': np.random.poisson(lam=10, size=n_normal),
        'srv_count': np.random.poisson(lam=8, size=n_normal),
        'serror_rate': np.random.beta(a=1, b=50, size=n_normal),
        'same_srv_rate': np.random.beta(a=50, b=1, size=n_normal),
        'label': 0 # Normal
    }
    
    # Anomalous/Attack traffic simulation (Distinctly different statistics)
    n_anom = num_samples - n_normal
    anom_data = {
        'duration': np.random.exponential(scale=10, size=n_anom), # Longer duration?? or shorter
        'src_bytes': np.random.normal(loc=50, scale=10, size=n_anom), # Weird sizes
        'dst_bytes': np.random.normal(loc=100, scale=20, size=n_anom),
        'count': np.random.poisson(lam=150, size=n_anom), # High frequency (DoS?)
        'srv_count': np.random.poisson(lam=150, size=n_anom),
        'serror_rate': np.random.beta(a=50, b=1, size=n_anom), # High error rate
        'same_srv_rate': np.random.beta(a=1, b=50, size=n_anom),
        'label': 1 # Malicious
    }
    
    df_normal = pd.DataFrame(normal_data)
    df_anom = pd.DataFrame(anom_data)
    
    # Combine
    df = pd.concat([df_normal, df_anom]).sample(frac=1).reset_index(drop=True)
    
    # Add some categorical dummy cols for realism
    protocols = ['tcp'] * int(n_normal * 0.8) + ['udp'] * int(n_normal * 0.2)
    protocols += ['tcp'] * n_anom # Attackers might use tcp mostly here
    # (Simplified, just assigning randomly for this demo to match length)
    df['protocol_type'] = np.random.choice(['tcp', 'udp', 'icmp'], size=num_samples)
    
    # Ensure no negative values for bytes/duration
    df[df.select_dtypes(include=[np.number]).columns] = df.select_dtypes(include=[np.number]).abs()
    
    return df

if __name__ == "__main__":
    df = generate_synthetic_data()
    output_path = "data/sample_network_logs.csv"
    df.to_csv(output_path, index=False)
    print(f"Sample data saved to {output_path}")
