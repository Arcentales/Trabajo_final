import numpy as np
import pandas as pd
import pickle
import json
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

def generate_mock_data(n_samples=1200):
    np.random.seed(42)
    
    tipos_tramite = [
        'Licencia de funcionamiento',
        'Permiso de construcción',
        'Constancia de posesión',
        'Certificado de residencia',
        'Reclamo ciudadano',
        'Solicitud de acceso a información'
    ]
    
    areas = [
        'Desarrollo Económico',
        'Obras',
        'Catastro',
        'Mesa de partes',
        'Atención al ciudadano'
    ]
    
    # Generate random features
    data = {
        'tipo_tramite': np.random.choice(tipos_tramite, size=n_samples),
        'area_responsable': np.random.choice(areas, size=n_samples),
        'cantidad_documentos': np.random.randint(1, 11, size=n_samples),
        'documentos_completos': np.random.choice([0, 1], size=n_samples, p=[0.25, 0.75]),
        'dias_transcurridos': np.random.randint(1, 31, size=n_samples),
        'cantidad_derivaciones': np.random.randint(1, 6, size=n_samples),
        'carga_laboral_area': np.random.randint(10, 121, size=n_samples),
        'historial_retrasos': np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3])
    }
    
    df = pd.DataFrame(data)
    
    # Define deterministic rules for risk level to simulate real patterns
    risks = []
    for idx, row in df.iterrows():
        # Rule base
        score = 0
        if row['documentos_completos'] == 0:
            score += 3
        if row['dias_transcurridos'] > 15:
            score += 4
        elif row['dias_transcurridos'] > 8:
            score += 2
            
        if row['cantidad_derivaciones'] >= 3:
            score += 2
            
        if row['carga_laboral_area'] > 80:
            score += 3
        elif row['carga_laboral_area'] > 40:
            score += 1
            
        if row['tipo_tramite'] in ['Permiso de construcción', 'Licencia de funcionamiento']:
            score += 2
            
        if row['historial_retrasos'] == 1:
            score += 2
            
        # Determine risk based on score
        if score >= 10:
            risk = 'Alto'
        elif score >= 5:
            risk = 'Medio'
        else:
            risk = 'Bajo'
            
        # Add 8% random noise to represent real-life complexity
        if np.random.rand() < 0.08:
            risk = np.random.choice(['Bajo', 'Medio', 'Alto'])
            
        risks.append(risk)
        
    df['riesgo'] = risks
    return df

def train_and_evaluate():
    print("Generating simulated historical dataset...")
    df = generate_mock_data()
    
    # Save the dataset for reference and database seeding
    df.to_csv('historic_tramites.csv', index=False)
    print("Dataset saved to historic_tramites.csv")
    
    # Split features and target
    X = df.drop('riesgo', axis=1)
    y = df['riesgo']
    
    # Define categorical and numerical features
    categorical_features = ['tipo_tramite', 'area_responsable']
    numerical_features = [
        'cantidad_documentos', 'documentos_completos', 
        'dias_transcurridos', 'cantidad_derivaciones', 
        'carga_laboral_area', 'historial_retrasos'
    ]
    
    # Create preprocessing and training pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ],
        remainder='passthrough'
    )
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('model', RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42))
    ])
    
    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Train
    print("Training Random Forest Classifier model...")
    pipeline.fit(X_train, y_train)
    
    # Evaluate
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred, labels=['Bajo', 'Medio', 'Alto'])
    
    # Generate classification report dict
    report = classification_report(y_test, y_pred, output_dict=True)
    
    print(f"\nModel Accuracy: {accuracy:.4f}")
    print("\nConfusion Matrix:")
    print(conf_matrix)
    
    # Extract feature importances
    # To get features names after OHE
    ohe = pipeline.named_steps['preprocessor'].named_transformers_['cat']
    cat_encoder_features = ohe.get_feature_names_out(categorical_features).tolist()
    feature_names = cat_encoder_features + numerical_features
    
    importances = pipeline.named_steps['model'].feature_importances_
    feature_importance_dict = dict(zip(feature_names, [float(x) for x in importances]))
    # Sort feature importances
    sorted_importances = sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True)
    
    # Prepare metrics JSON
    metrics = {
        'accuracy': float(accuracy),
        'confusion_matrix': conf_matrix.tolist(),
        'feature_importances': sorted_importances,
        'report': report
    }
    
    # Save files
    with open('model.pkl', 'wb') as f:
        pickle.dump(pipeline, f)
    print("Model saved to model.pkl")
    
    with open('metrics.json', 'w') as f:
        json.dump(metrics, f, indent=4)
    print("Metrics saved to metrics.json")

if __name__ == "__main__":
    train_and_evaluate()
