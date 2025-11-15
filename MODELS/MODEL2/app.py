from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os
import numpy as np

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load the trained model and vectorizer
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "human_ai_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")

try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    
    with open(VECTORIZER_PATH, 'rb') as f:
        vectorizer = pickle.load(f)
    
    print(f"✓ Model loaded successfully from {MODEL_PATH}")
    print(f"✓ Vectorizer loaded successfully from {VECTORIZER_PATH}")
except Exception as e:
    print(f"✗ Error loading model or vectorizer: {e}")
    model = None
    vectorizer = None

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'vectorizer_loaded': vectorizer is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict whether text content is written by AI or human.
    
    Expected JSON payload:
    {
        "text": "Your text content here..."
    }
    
    Returns:
    {
        "prediction": "ai" or "human",
        "confidence": probability score,
        "probabilities": {
            "ai": probability,
            "human": probability
        },
        "text_length": number of characters,
        "word_count": number of words
    }
    """
    if model is None or vectorizer is None:
        return jsonify({
            'error': 'Model or vectorizer not loaded'
        }), 500
    
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400
        
        # Extract text
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({
                'error': 'No text provided or text is empty'
            }), 400
        
        # Vectorize the text
        text_vec = vectorizer.transform([text])
        
        # Make prediction
        prediction = model.predict(text_vec)[0]
        probabilities = model.predict_proba(text_vec)[0]
        
        # Get class labels
        classes = model.classes_
        
        # Create probability dictionary
        prob_dict = {
            str(classes[i]): float(probabilities[i]) 
            for i in range(len(classes))
        }
        
        # Get confidence (probability of predicted class)
        confidence = float(max(probabilities))
        
        # Calculate text statistics
        word_count = len(text.split())
        text_length = len(text)
        
        return jsonify({
            'prediction': str(prediction),
            'confidence': confidence,
            'probabilities': prob_dict,
            'text_stats': {
                'character_count': text_length,
                'word_count': word_count,
                'average_word_length': round(text_length / word_count, 2) if word_count > 0 else 0
            }
        })
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """
    Predict multiple text samples at once.
    
    Expected JSON payload:
    {
        "texts": [
            "First text sample...",
            "Second text sample...",
            "Third text sample..."
        ]
    }
    
    Returns:
    {
        "results": [
            {
                "index": 0,
                "text_preview": "First 50 characters...",
                "prediction": "ai" or "human",
                "confidence": probability
            },
            ...
        ],
        "summary": {
            "total_samples": number,
            "ai_count": number,
            "human_count": number
        }
    }
    """
    if model is None or vectorizer is None:
        return jsonify({
            'error': 'Model or vectorizer not loaded'
        }), 500
    
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({
                'error': 'No texts provided. Expected "texts" array in JSON payload'
            }), 400
        
        texts = data['texts']
        
        if not isinstance(texts, list):
            return jsonify({
                'error': 'texts must be an array/list'
            }), 400
        
        if len(texts) == 0:
            return jsonify({
                'error': 'texts array is empty'
            }), 400
        
        results = []
        ai_count = 0
        human_count = 0
        
        for idx, text in enumerate(texts):
            try:
                if not isinstance(text, str):
                    results.append({
                        'index': idx,
                        'error': 'Text must be a string'
                    })
                    continue
                
                text = text.strip()
                
                if not text:
                    results.append({
                        'index': idx,
                        'error': 'Text is empty'
                    })
                    continue
                
                # Vectorize and predict
                text_vec = vectorizer.transform([text])
                prediction = model.predict(text_vec)[0]
                probabilities = model.predict_proba(text_vec)[0]
                classes = model.classes_
                
                prob_dict = {
                    str(classes[i]): float(probabilities[i]) 
                    for i in range(len(classes))
                }
                
                confidence = float(max(probabilities))
                
                # Update counts
                if str(prediction) == 'ai':
                    ai_count += 1
                else:
                    human_count += 1
                
                # Create text preview (first 50 characters)
                text_preview = text[:50] + '...' if len(text) > 50 else text
                
                results.append({
                    'index': idx,
                    'text_preview': text_preview,
                    'prediction': str(prediction),
                    'confidence': confidence,
                    'probabilities': prob_dict,
                    'word_count': len(text.split())
                })
            
            except Exception as e:
                results.append({
                    'index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'results': results,
            'summary': {
                'total_samples': len(texts),
                'successful_predictions': len([r for r in results if 'prediction' in r]),
                'failed_predictions': len([r for r in results if 'error' in r]),
                'ai_count': ai_count,
                'human_count': human_count,
                'ai_percentage': round((ai_count / len(texts)) * 100, 2) if len(texts) > 0 else 0
            }
        })
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Detailed analysis of a single text.
    
    Expected JSON payload:
    {
        "text": "Your text content here..."
    }
    
    Returns detailed analysis including prediction, confidence, and text statistics.
    """
    if model is None or vectorizer is None:
        return jsonify({
            'error': 'Model or vectorizer not loaded'
        }), 500
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400
        
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({
                'error': 'No text provided or text is empty'
            }), 400
        
        # Vectorize the text
        text_vec = vectorizer.transform([text])
        
        # Make prediction
        prediction = model.predict(text_vec)[0]
        probabilities = model.predict_proba(text_vec)[0]
        classes = model.classes_
        
        prob_dict = {
            str(classes[i]): float(probabilities[i]) 
            for i in range(len(classes))
        }
        
        confidence = float(max(probabilities))
        
        # Calculate detailed text statistics
        words = text.split()
        word_count = len(words)
        text_length = len(text)
        sentences = text.split('.')
        sentence_count = len([s for s in sentences if s.strip()])
        
        # Calculate readability metrics
        avg_word_length = text_length / word_count if word_count > 0 else 0
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        # Get feature importance (number of TF-IDF features used)
        feature_vector = text_vec.toarray()[0]
        non_zero_features = np.count_nonzero(feature_vector)
        
        return jsonify({
            'prediction': str(prediction),
            'confidence': confidence,
            'probabilities': prob_dict,
            'analysis': {
                'text_statistics': {
                    'character_count': text_length,
                    'word_count': word_count,
                    'sentence_count': sentence_count,
                    'average_word_length': round(avg_word_length, 2),
                    'average_sentence_length': round(avg_sentence_length, 2)
                },
                'model_features': {
                    'non_zero_tfidf_features': int(non_zero_features),
                    'total_features': vectorizer.max_features
                },
                'interpretation': {
                    'verdict': f"This text is likely written by a {prediction.upper()}",
                    'confidence_level': 'High' if confidence > 0.8 else 'Medium' if confidence > 0.6 else 'Low',
                    'confidence_percentage': round(confidence * 100, 2)
                }
            }
        })
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
