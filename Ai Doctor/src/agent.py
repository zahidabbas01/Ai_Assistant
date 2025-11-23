"""
Intelligent Agent Module - Main orchestrator for the AI Healthcare Assistant
Implements goal-based agent architecture
"""

from typing import List, Dict, Optional
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.nlp_chatbot import NLPChatbot
from src.bayesian_reasoner import BayesianReasoner
from src.ml_models import MLDiseaseClassifier
from src.decision_rules import DecisionRuleEngine
from src.planner import AppointmentPlanner
from src.knowledge_base import KnowledgeBase
from src.ethics import EthicsManager
from src.utils import *


class HealthcareAgent:
    """
    Intelligent Agent for Healthcare Assistance
    Implements goal-based agent architecture with multiple AI components
    """
    
    def __init__(self):
        print_header("Initializing AI Healthcare Assistant")
        
        # Initialize components
        print("Loading NLP Chatbot...")
        self.chatbot = NLPChatbot()
        
        print("Loading Knowledge Base...")
        self.knowledge_base = KnowledgeBase()
        
        print("Loading Bayesian Reasoner...")
        self.bayesian_reasoner = BayesianReasoner(self.knowledge_base.knowledge)
        
        print("Loading ML Models...")
        self.ml_classifier = MLDiseaseClassifier()
        
        print("Loading Decision Rule Engine...")
        self.rule_engine = DecisionRuleEngine()
        
        print("Loading Appointment Planner...")
        self.planner = AppointmentPlanner()
        
        print("Loading Ethics Manager...")
        self.ethics_manager = EthicsManager()
        
        # Agent state
        self.current_symptoms = []
        self.predicted_diseases = []
        self.recommendations = {}
        self.conversation_history = []
        self.user_id = None
        
        print_success("All components loaded successfully!\n")
    
    def initialize_session(self) -> bool:
        """Initialize a new session with user consent"""
        print(self.ethics_manager.get_medical_disclaimer())
        print(self.ethics_manager.get_consent_message())
        
        consent = input().strip().lower()
        
        if consent in ['yes', 'y']:
            # Generate anonymous user ID
            import uuid
            self.user_id = self.ethics_manager.anonymize_user_id(str(uuid.uuid4()))
            print_success("\nConsent received. Starting session...\n")
            return True
        else:
            print_warning("\nConsent not provided. Cannot proceed.\n")
            return False
    
    def perceive(self, user_input: str) -> Dict:
        """
        Perceive environment (user input)
        Extract symptoms and intent
        """
        # Validate input
        is_valid, error_msg = self.chatbot.validate_input(user_input)
        if not is_valid:
            return {'valid': False, 'error': error_msg}
        
        # Detect intent
        intent = self.chatbot.detect_intent(user_input)
        
        # Extract symptoms
        symptoms = self.chatbot.extract_symptoms(user_input)
        
        # Check for emergency symptoms
        is_emergency, emergency_symptoms = self.ethics_manager.check_emergency_symptoms(symptoms)
        
        perception = {
            'valid': True,
            'input': user_input,
            'intent': intent,
            'symptoms': symptoms,
            'is_emergency': is_emergency,
            'emergency_symptoms': emergency_symptoms
        }
        
        return perception
    
    def reason(self, perception: Dict) -> Dict:
        """
        Reason about the perceived information
        Use multiple AI techniques to analyze symptoms
        """
        symptoms = perception['symptoms']
        
        if not symptoms:
            return {
                'has_diagnosis': False,
                'message': 'No symptoms detected. Please describe your symptoms.'
            }
        
        # Check for emergency first
        if perception['is_emergency']:
            return {
                'has_diagnosis': False,
                'is_emergency': True,
                'emergency_alert': self.ethics_manager.get_emergency_alert(
                    perception['emergency_symptoms']
                )
            }
        
        print_colored("\n🔍 Analyzing symptoms using multiple AI techniques...\n", Colors.OKCYAN)
        
        # 1. Bayesian Reasoning
        print("1️⃣  Bayesian Probabilistic Inference...")
        bayesian_predictions = self.bayesian_reasoner.predict_diseases(symptoms, top_n=5)
        
        # 2. Machine Learning (if trained)
        ml_predictions = []
        if self.ml_classifier.is_trained:
            print("2️⃣  Machine Learning Classification (Decision Tree + k-NN)...")
            ml_predictions = self.ml_classifier.predict_ensemble(symptoms)
        
        # 3. Combine predictions (ensemble)
        combined_predictions = self._combine_predictions(
            bayesian_predictions, 
            ml_predictions
        )
        
        # 4. Calculate uncertainty
        uncertainty = self.bayesian_reasoner.calculate_uncertainty(symptoms)
        
        # 5. Get differential diagnosis
        differential = self.bayesian_reasoner.get_differential_diagnosis(symptoms)
        
        reasoning_result = {
            'has_diagnosis': True,
            'symptoms': symptoms,
            'predictions': combined_predictions,
            'uncertainty': uncertainty,
            'differential_diagnosis': differential,
            'bayesian_predictions': bayesian_predictions,
            'ml_predictions': ml_predictions
        }
        
        return reasoning_result
    
    def _combine_predictions(self, bayesian_preds: List[Dict], 
                           ml_preds: List[Dict]) -> List[Dict]:
        """
        Combine predictions from different methods
        Uses weighted ensemble
        """
        combined = {}
        
        # Weight: 60% Bayesian, 40% ML (Bayesian more reliable for medical diagnosis)
        bayesian_weight = 0.6
        ml_weight = 0.4
        
        # Add Bayesian predictions
        for pred in bayesian_preds:
            disease = pred['disease']
            combined[disease] = {
                'disease': disease,
                'probability': pred['probability'] * bayesian_weight,
                'severity': pred.get('severity', 'unknown'),
                'description': pred.get('description', ''),
                'methods': ['Bayesian']
            }
        
        # Add ML predictions
        if ml_preds:
            for pred in ml_preds:
                disease = pred['disease']
                if disease in combined:
                    combined[disease]['probability'] += pred['probability'] * ml_weight
                    combined[disease]['methods'].append('ML')
                else:
                    combined[disease] = {
                        'disease': disease,
                        'probability': pred['probability'] * ml_weight,
                        'severity': 'unknown',
                        'description': '',
                        'methods': ['ML']
                    }
        
        # Convert to list and sort
        result = list(combined.values())
        result.sort(key=lambda x: x['probability'], reverse=True)
        
        return result
    
    def decide(self, reasoning_result: Dict) -> Dict:
        """
        Decide on actions based on reasoning
        Use decision rules to generate recommendations
        """
        if not reasoning_result.get('has_diagnosis'):
            return {'action': 'request_more_info'}
        
        if reasoning_result.get('is_emergency'):
            return {
                'action': 'emergency_alert',
                'alert': reasoning_result['emergency_alert']
            }
        
        predictions = reasoning_result['predictions']
        symptoms = reasoning_result['symptoms']
        
        # Get recommendations using rule-based system
        recommendations = self.rule_engine.get_recommendations(predictions, symptoms)
        
        # Get appointment recommendations
        if predictions:
            top_disease = predictions[0]['disease']
            urgency = recommendations.get('urgency', 'MODERATE')
            
            appointment_recs = self.planner.get_appointment_recommendations(
                top_disease, 
                urgency
            )
        else:
            appointment_recs = None
        
        decision = {
            'action': 'provide_diagnosis',
            'predictions': predictions,
            'recommendations': recommendations,
            'appointment_recommendations': appointment_recs,
            'uncertainty': reasoning_result.get('uncertainty', 0)
        }
        
        return decision
    
    def act(self, decision: Dict) -> str:
        """
        Execute the decided action
        Generate response for user
        """
        action = decision['action']
        
        if action == 'emergency_alert':
            return decision['alert']
        
        elif action == 'request_more_info':
            return self.chatbot.generate_response('symptom_prompt')
        
        elif action == 'provide_diagnosis':
            return self._generate_diagnosis_response(decision)
        
        else:
            return "I'm here to help. Please describe your symptoms."
    
    def _generate_diagnosis_response(self, decision: Dict) -> str:
        """Generate comprehensive diagnosis response"""
        response = "\n" + "="*60 + "\n"
        response += "DIAGNOSIS ANALYSIS\n"
        response += "="*60 + "\n\n"
        
        # Show predictions
        predictions = decision['predictions']
        
        if predictions:
            response += "🔬 Predicted Conditions (Top 5):\n\n"
            
            for i, pred in enumerate(predictions[:5], 1):
                confidence = pred['probability']
                disease = pred['disease']
                severity = pred.get('severity', 'unknown')
                methods = ', '.join(pred.get('methods', ['Unknown']))
                
                response += f"{i}. {disease}\n"
                response += f"   Confidence: {format_confidence(confidence)}\n"
                response += f"   Severity: {severity.upper()}\n"
                response += f"   Methods: {methods}\n"
                
                if pred.get('description'):
                    response += f"   Description: {pred['description']}\n"
                
                response += "\n"
            
            # Show uncertainty
            uncertainty = decision.get('uncertainty', 0)
            response += f"Diagnostic Uncertainty: {uncertainty*100:.1f}%\n"
            
            if uncertainty > 0.7:
                response += "⚠️  High uncertainty - multiple conditions possible\n"
            
            response += "\n"
        
        # Show recommendations
        recommendations = decision.get('recommendations', {})
        if recommendations:
            response += self.rule_engine.format_recommendations(recommendations)
        
        # Show appointment recommendations
        apt_recs = decision.get('appointment_recommendations')
        if apt_recs and apt_recs.get('success'):
            response += "\n" + "="*60 + "\n"
            response += "RECOMMENDED DOCTORS\n"
            response += "="*60 + "\n\n"
            
            for i, doc in enumerate(apt_recs['recommended_doctors'][:3], 1):
                response += f"{i}. Dr. {doc['doctor_name']}\n"
                response += f"   Specialty: {doc['specialty']}\n"
                response += f"   Experience: {doc['experience']}\n"
                response += f"   Rating: {doc['rating']}/5.0\n"
                response += f"   Hospital: {doc['hospital_name']} ({doc['location']})\n"
                response += f"   Distance: {doc['distance']}\n"
                response += f"   Fee: {doc['consultation_fee']}\n"
                response += f"   Next Available: {doc['next_available']}\n"
                response += f"   Available Days: {doc['available_days']}\n"
                response += "\n"
        
        # Add medical disclaimer
        response += "\n" + "="*60 + "\n"
        response += "⚠️  IMPORTANT DISCLAIMER\n"
        response += "="*60 + "\n"
        response += "This is an AI-generated analysis for informational purposes only.\n"
        response += "Always consult qualified healthcare professionals for proper\n"
        response += "diagnosis and treatment. Do not use this as a substitute for\n"
        response += "professional medical advice.\n"
        response += "="*60 + "\n"
        
        return response
    
    def learn(self, symptoms: List[str], confirmed_disease: str) -> bool:
        """
        Learn from confirmed diagnosis
        Update knowledge base and retrain models
        """
        print_colored("\n📚 Learning from confirmed case...\n", Colors.OKCYAN)
        
        # Update knowledge base
        kb_updated = self.knowledge_base.learn_from_case(
            symptoms, 
            confirmed_disease,
            learning_rate=0.1
        )
        
        # Update Bayesian probabilities
        self.bayesian_reasoner.update_probabilities(
            confirmed_disease,
            symptoms,
            outcome=True
        )
        
        # Add training sample to ML models
        ml_updated = self.ml_classifier.add_training_sample(symptoms, confirmed_disease)
        
        if kb_updated and ml_updated:
            print_success("✓ Knowledge base and ML models updated successfully!")
            return True
        else:
            print_warning("⚠️  Partial update - some components failed")
            return False
    
    def train_ml_models(self) -> Dict:
        """Train machine learning models"""
        print_header("Training Machine Learning Models")
        
        metrics = self.ml_classifier.train_models()
        
        if metrics:
            print_success("\n✓ ML models trained successfully!")
            
            # Save models
            self.ml_classifier.save_models()
        
        return metrics
    
    def get_explanation(self, disease_name: str, symptoms: List[str]) -> str:
        """
        Get explanation for a diagnosis
        Implements explainable AI
        """
        explanation = self.bayesian_reasoner.explain_reasoning(disease_name, symptoms)
        
        if not explanation:
            return "No explanation available for this disease."
        
        return explanation.get('reasoning', 'No reasoning available')
    
    def schedule_appointment(self, doctor_id: int, 
                           preferred_date: str = None) -> Dict:
        """Schedule an appointment with a doctor"""
        return self.planner.schedule_appointment(doctor_id, preferred_date)
    
    def get_knowledge_stats(self) -> str:
        """Get knowledge base statistics"""
        return self.knowledge_base._generate_summary()
    
    def show_transparency_info(self) -> None:
        """Show transparency information about AI methods"""
        print(self.ethics_manager.get_transparency_statement())
    
    def show_data_rights(self) -> None:
        """Show user data rights information"""
        print(self.ethics_manager.get_data_rights_info())
    
    def run_diagnosis(self, user_input: str) -> str:
        """
        Main diagnosis workflow
        Implements the agent loop: Perceive -> Reason -> Decide -> Act
        """
        # Perceive
        perception = self.perceive(user_input)
        
        if not perception['valid']:
            return f"Error: {perception['error']}"
        
        # Store symptoms
        if perception['symptoms']:
            self.current_symptoms = perception['symptoms']
        
        # Reason
        reasoning_result = self.reason(perception)
        
        # Decide
        decision = self.decide(reasoning_result)
        
        # Act
        response = self.act(decision)
        
        # Store results
        if reasoning_result.get('predictions'):
            self.predicted_diseases = reasoning_result['predictions']
        
        if decision.get('recommendations'):
            self.recommendations = decision['recommendations']
        
        # Log interaction (for learning)
        log_interaction(
            self.user_id,
            self.current_symptoms,
            self.predicted_diseases,
            self.recommendations
        )
        
        return response


def create_agent() -> HealthcareAgent:
    """Factory function to create healthcare agent"""
    return HealthcareAgent()
