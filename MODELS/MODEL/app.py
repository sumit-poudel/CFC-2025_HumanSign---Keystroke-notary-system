from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
import numpy as np
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load the trained model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "random_forest_model.pkl")

try:
    with open(MODEL_PATH, 'rb') as f:
        model_data = pickle.load(f)
    
    model = model_data['model']
    feature_columns = model_data['features']
    print(f"✓ Model loaded successfully")
    print(f"✓ Test accuracy: {model_data['test_accuracy']:.4f}")
    print(f"✓ Number of features: {len(feature_columns)}")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None
    feature_columns = None

def extract_features_from_json(data):
    """
    Extract features from the JSON keystroke data.
    
    Expected JSON format:
    {
        "H": [list of hold times],
        "DD": [list of down-down times],
        "UD": [list of up-down times]
    }
    """
    try:
        # Convert lists to arrays
        H = np.array(data.get('H', []))
        DD = np.array(data.get('DD', []))
        UD = np.array(data.get('UD', []))
        
        # Calculate statistical features for each metric
        features = {}
        
        # H (Hold time) statistics
        if len(H) > 0:
            features['H.mean'] = np.mean(H)
            features['H.sd'] = np.std(H)
            features['H.min'] = np.min(H)
            features['H.max'] = np.max(H)
            features['H.median'] = np.median(H)
            features['H.q1'] = np.percentile(H, 25)
            features['H.q3'] = np.percentile(H, 75)
            features['H.iqr'] = features['H.q3'] - features['H.q1']
        
        # DD (Down-Down time) statistics
        if len(DD) > 0:
            features['DD.mean'] = np.mean(DD)
            features['DD.sd'] = np.std(DD)
            features['DD.min'] = np.min(DD)
            features['DD.max'] = np.max(DD)
            features['DD.median'] = np.median(DD)
            features['DD.q1'] = np.percentile(DD, 25)
            features['DD.q3'] = np.percentile(DD, 75)
            features['DD.iqr'] = features['DD.q3'] - features['DD.q1']
        
        # UD (Up-Down time) statistics
        if len(UD) > 0:
            features['UD.mean'] = np.mean(UD)
            features['UD.sd'] = np.std(UD)
            features['UD.min'] = np.min(UD)
            features['UD.max'] = np.max(UD)
            features['UD.median'] = np.median(UD)
            features['UD.q1'] = np.percentile(UD, 25)
            features['UD.q3'] = np.percentile(UD, 75)
            features['UD.iqr'] = features['UD.q3'] - features['UD.q1']
        
        # Additional cross-metric features
        if len(H) > 0 and len(DD) > 0:
            features['H_DD_ratio'] = features['H.mean'] / features['DD.mean'] if features['DD.mean'] != 0 else 0
        
        if len(UD) > 0 and len(DD) > 0:
            features['UD_DD_ratio'] = features['UD.mean'] / features['DD.mean'] if features['DD.mean'] != 0 else 0
        
        return features
    
    except Exception as e:
        raise ValueError(f"Error extracting features: {str(e)}")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict whether keystroke data is from AI or human.
    
    Expected JSON payload:
    {
        "H": [list of hold times],
        "DD": [list of down-down times],
        "UD": [list of up-down times]
    }
    
    Returns:
    {
        "prediction": "ai" or "human",
        "confidence": probability score,
        "probabilities": {
            "ai": probability,
            "human": probability
        }
    }
    """
    if model is None:
        return jsonify({
            'error': 'Model not loaded'
        }), 500
    
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400
        
        # Validate required fields
        required_fields = ['H', 'DD', 'UD']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Extract features from the JSON data
        features = extract_features_from_json(data)
        
        # Create a DataFrame with the features
        df = pd.DataFrame([features])
        
        # Ensure all model features are present (fill missing with 0)
        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0
        
        # Select only the features used by the model in the correct order
        X = df[feature_columns]
        
        # Make prediction
        prediction = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]
        
        # Get class labels
        classes = model.classes_
        
        # Create probability dictionary
        prob_dict = {
            str(classes[i]): float(probabilities[i]) 
            for i in range(len(classes))
        }
        
        # Get confidence (probability of predicted class)
        confidence = float(max(probabilities))
        
        return jsonify({
            'prediction': str(prediction),
            'confidence': confidence,
            'probabilities': prob_dict,
            'features_extracted': len(features),
            'sample_info': {
                'H_count': len(data.get('H', [])),
                'DD_count': len(data.get('DD', [])),
                'UD_count': len(data.get('UD', []))
            }
        })
    
    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 400
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """
    Predict multiple keystroke samples at once.
    
    Expected JSON payload:
    {
        "samples": [
            {"H": [...], "DD": [...], "UD": [...]},
            {"H": [...], "DD": [...], "UD": [...]}
        ]
    }
    """
    if model is None:
        return jsonify({
            'error': 'Model not loaded'
        }), 500
    
    try:
        data = request.get_json()
        
        if not data or 'samples' not in data:
            return jsonify({
                'error': 'No samples provided'
            }), 400
        
        samples = data['samples']
        results = []
        
        for idx, sample in enumerate(samples):
            try:
                features = extract_features_from_json(sample)
                df = pd.DataFrame([features])
                
                # Ensure all model features are present
                for col in feature_columns:
                    if col not in df.columns:
                        df[col] = 0
                
                X = df[feature_columns]
                prediction = model.predict(X)[0]
                probabilities = model.predict_proba(X)[0]
                classes = model.classes_
                
                prob_dict = {
                    str(classes[i]): float(probabilities[i]) 
                    for i in range(len(classes))
                }
                
                results.append({
                    'index': idx,
                    'prediction': str(prediction),
                    'confidence': float(max(probabilities)),
                    'probabilities': prob_dict
                })
            
            except Exception as e:
                results.append({
                    'index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'results': results,
            'total_samples': len(samples),
            'successful_predictions': len([r for r in results if 'prediction' in r])
        })
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
