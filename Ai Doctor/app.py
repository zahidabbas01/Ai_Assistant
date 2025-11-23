"""
Flask Web Interface for AI Healthcare Assistant
Web-based interface with modern UI
"""

from flask import Flask, render_template, request, jsonify, session, send_file
from flask_cors import CORS
import json
import os
import sys
import io
try:
    import pytesseract
    from PIL import Image
    import cv2
    import numpy as np
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("Warning: OCR libraries not available. Image processing will be disabled.")

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.agent import HealthcareAgent
from src.utils import *
from src.pdf_report import generate_pdf_report
from src.doc_report import generate_doc_report

app = Flask(__name__)
app.secret_key = 'ai-healthcare-assistant-secret-key'
CORS(app)

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Global agent instance
agent = None

def get_agent():
    """Get or create agent instance"""
    global agent
    if agent is None:
        try:
            agent = HealthcareAgent()
        except Exception as e:
            print(f"Error creating agent: {e}")
            return None
    return agent

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/initialize', methods=['POST', 'OPTIONS'])
def initialize_session():
    """Initialize user session"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent initialization failed'})
    
    # Generate session ID
    import uuid
    session_id = str(uuid.uuid4())
    session['user_id'] = session_id
    
    return jsonify({
        'success': True,
        'session_id': session_id,
        'message': 'Session initialized successfully'
    })

@app.route('/api/diagnose', methods=['POST', 'OPTIONS'])
def diagnose():
    """Run diagnosis"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})
    
    data = request.get_json()
    user_input = data.get('symptoms', '').strip()
    
    if not user_input:
        return jsonify({'success': False, 'error': 'No symptoms provided'})
    
    try:
        # Run diagnosis
        response = agent.run_diagnosis(user_input)
        
        # Parse response for structured data
        result = {
            'success': True,
            'response': response,
            'symptoms': agent.current_symptoms,
            'predictions': agent.predicted_diseases,
            'recommendations': agent.recommendations
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/appointment', methods=['POST'])
def schedule_appointment():
    """Schedule appointment"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})
    
    data = request.get_json()
    doctor_id = data.get('doctor_id')
    preferred_date = data.get('preferred_date')
    
    if not doctor_id:
        return jsonify({'success': False, 'error': 'Doctor ID required'})
    
    try:
        appointment = agent.schedule_appointment(int(doctor_id), preferred_date)
        return jsonify(appointment)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Get recommended doctors"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})
    
    disease = request.args.get('disease', 'Common Cold')
    urgency = request.args.get('urgency', 'MODERATE')
    
    try:
        recommendations = agent.planner.get_appointment_recommendations(disease, urgency)
        return jsonify(recommendations)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/learn', methods=['POST'])
def learn_from_case():
    """Learn from confirmed case"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})
    
    data = request.get_json()
    symptoms = data.get('symptoms', [])
    disease = data.get('disease', '')
    
    if not symptoms or not disease:
        return jsonify({'success': False, 'error': 'Symptoms and disease required'})
    
    try:
        success = agent.learn(symptoms, disease)
        return jsonify({'success': success})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get knowledge base statistics"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})
    
    try:
        stats = agent.get_knowledge_stats()
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/generate_report', methods=['POST'])
def generate_report():
    """Generate and return PDF medical report"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})

    data = request.get_json()
    symptoms_input = data.get('symptoms', '')
    if not symptoms_input:
        return jsonify({'success': False, 'error': 'No symptoms provided'})

    try:
        # Run diagnosis to get predictions and recommendations
        response = agent.run_diagnosis(symptoms_input)

        # Pack required data for PDF report
        symptoms = agent.current_symptoms
        predictions = agent.predicted_diseases
        recommendations = agent.recommendations
        appointment_recs = None
        # Try to get appointment recommendations if possible
        if predictions:
            top_disease = predictions[0]['disease']
            urgency = recommendations.get('urgency', 'MODERATE')
            appointment_recs = agent.planner.get_appointment_recommendations(top_disease, urgency)
        
        # Generate PDF bytes
        pdf_bytes = generate_pdf_report(symptoms, predictions, recommendations, appointment_recs)
        return send_file(io.BytesIO(pdf_bytes), mimetype='application/pdf', as_attachment=True,
                         download_name='medical_diagnosis_report.pdf')
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    
@app.route('/api/train', methods=['POST'])
def train_models():
    """Train ML models"""
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})

    try:
        metrics = agent.train_ml_models()
        return jsonify({'success': True, 'metrics': metrics})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/process_image', methods=['POST'])
def process_image():
    """Process uploaded medical report image"""
    if not OCR_AVAILABLE:
        return jsonify({'success': False, 'error': 'OCR libraries not available'})

    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'})

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})

        # Read image
        image = Image.open(io.BytesIO(file.read()))

        # Preprocess image for better OCR
        # Convert to grayscale
        image = image.convert('L')

        # Convert PIL to numpy array for OpenCV processing
        image_np = np.array(image)

        # Apply some preprocessing
        # Thresholding to get better contrast
        _, image_np = cv2.threshold(image_np, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Convert back to PIL Image
        image = Image.fromarray(image_np)

        # Extract text using Tesseract
        extracted_text = pytesseract.image_to_string(image, lang='eng')

        # Clean up the text
        extracted_text = extracted_text.strip()

        if not extracted_text:
            return jsonify({'success': False, 'error': 'No text could be extracted from the image'})

        return jsonify({
            'success': True,
            'extracted_text': extracted_text
        })

    except Exception as e:
        return jsonify({'success': False, 'error': f'Error processing image: {str(e)}'})

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.route('/api/generate_report_doc', methods=['POST', 'OPTIONS'])
def generate_report_doc():
    '''Generate and return DOCX medical report'''
    agent = get_agent()
    if not agent:
        return jsonify({'success': False, 'error': 'Agent not available'})

    data = request.get_json()
    symptoms_input = data.get('symptoms', '')
    if not symptoms_input:
        return jsonify({'success': False, 'error': 'No symptoms provided'})

    try:
        # Run diagnosis to get predictions and recommendations
        response = agent.run_diagnosis(symptoms_input)

        # Pack required data for DOC report
        symptoms = agent.current_symptoms
        predictions = agent.predicted_diseases
        recommendations = agent.recommendations
        appointment_recs = None
        # Try to get appointment recommendations if possible
        if predictions:
            top_disease = predictions[0]['disease']
            urgency = recommendations.get('urgency', 'MODERATE')
            appointment_recs = agent.planner.get_appointment_recommendations(top_disease, urgency)

        # Generate DOCX bytes
        docx_bytes = generate_doc_report(symptoms, predictions, recommendations, appointment_recs)
        return send_file(io.BytesIO(docx_bytes), mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document', as_attachment=True,
                         download_name='medical_diagnosis_report.docx')
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print_header("Starting AI Healthcare Assistant Web Server")
    print("Access the web interface at: http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
