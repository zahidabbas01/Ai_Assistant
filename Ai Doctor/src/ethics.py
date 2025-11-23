"""
AI Ethics Module - Privacy, Transparency, and Reliability Guidelines
Implements ethical considerations for AI in healthcare
"""

from typing import Dict, List
import hashlib
from datetime import datetime


class EthicsManager:
    """Manages ethical considerations for the AI Healthcare Assistant"""
    
    def __init__(self):
        self.privacy_policy = self._load_privacy_policy()
        self.transparency_guidelines = self._load_transparency_guidelines()
        self.reliability_disclaimers = self._load_reliability_disclaimers()
    
    def _load_privacy_policy(self) -> Dict:
        """Load privacy policy guidelines"""
        return {
            "data_collection": {
                "principle": "Minimal data collection",
                "description": "Only collect data necessary for diagnosis and recommendations",
                "user_consent": "Required before any data collection",
                "data_types": ["symptoms", "age_range", "medical_history"]
            },
            "data_storage": {
                "principle": "Secure storage with encryption",
                "description": "All patient data is encrypted and stored securely",
                "retention_period": "Data retained only for session duration unless explicitly saved",
                "anonymization": "Personal identifiers are hashed for privacy"
            },
            "data_sharing": {
                "principle": "No third-party sharing without consent",
                "description": "Patient data is never shared with third parties",
                "exceptions": "Only with explicit user consent for medical professionals"
            },
            "user_rights": {
                "access": "Users can access their data at any time",
                "deletion": "Users can request data deletion",
                "correction": "Users can correct inaccurate information",
                "portability": "Users can export their data"
            }
        }
    
    def _load_transparency_guidelines(self) -> Dict:
        """Load transparency guidelines"""
        return {
            "ai_disclosure": {
                "principle": "Clear AI identification",
                "message": "This is an AI-powered system, not a human doctor",
                "capabilities": "Explain what the AI can and cannot do",
                "limitations": "Be transparent about system limitations"
            },
            "decision_explanation": {
                "principle": "Explainable AI decisions",
                "confidence_scores": "Always show confidence levels",
                "reasoning": "Explain why certain diagnoses are suggested",
                "alternative_diagnoses": "Show multiple possibilities, not just top prediction"
            },
            "algorithm_transparency": {
                "methods_used": [
                    "Bayesian reasoning for probabilistic inference",
                    "Machine Learning (Decision Trees, k-NN)",
                    "Rule-based decision systems",
                    "Natural Language Processing"
                ],
                "data_sources": "Training data from medical literature and datasets",
                "update_frequency": "Model updated with new cases (with consent)"
            }
        }
    
    def _load_reliability_disclaimers(self) -> Dict:
        """Load reliability disclaimers"""
        return {
            "medical_disclaimer": {
                "text": "This AI system is for informational purposes only and should NOT replace professional medical advice, diagnosis, or treatment.",
                "severity": "CRITICAL",
                "display": "Must be shown before every diagnosis"
            },
            "accuracy_limitations": {
                "text": "AI predictions are based on patterns and probabilities. Accuracy is not guaranteed.",
                "factors": [
                    "Limited training data",
                    "Symptom overlap between diseases",
                    "Individual variations in disease presentation",
                    "Rare or uncommon conditions may not be detected"
                ]
            },
            "emergency_guidance": {
                "text": "In case of emergency symptoms (chest pain, difficulty breathing, severe bleeding, loss of consciousness), call emergency services immediately.",
                "severity": "CRITICAL"
            },
            "professional_consultation": {
                "text": "Always consult with qualified healthcare professionals for proper diagnosis and treatment.",
                "recommendation": "Use this system as a preliminary guide only"
            }
        }
    
    def anonymize_user_id(self, user_identifier: str) -> str:
        """Anonymize user identifier using hashing"""
        return hashlib.sha256(user_identifier.encode()).hexdigest()[:16]
    
    def get_consent_message(self) -> str:
        """Get user consent message"""
        message = """
╔════════════════════════════════════════════════════════════════╗
║                    USER CONSENT & PRIVACY                      ║
╚════════════════════════════════════════════════════════════════╝

By using this AI Healthcare Assistant, you acknowledge that:

1. DATA COLLECTION: We collect only symptoms and basic health information
   needed for diagnosis suggestions.

2. PRIVACY: Your data is anonymized and encrypted. We do not share your
   information with third parties without your explicit consent.

3. AI SYSTEM: This is an AI-powered system, NOT a replacement for
   professional medical advice.

4. LIMITATIONS: AI predictions are probabilistic and may not be 100%
   accurate. Always consult healthcare professionals.

5. EMERGENCY: For emergency symptoms, call emergency services immediately.

Do you consent to these terms? (yes/no): """
        return message
    
    def get_medical_disclaimer(self) -> str:
        """Get medical disclaimer"""
        return """
╔════════════════════════════════════════════════════════════════╗
║                    ⚠️  MEDICAL DISCLAIMER  ⚠️                   ║
╚════════════════════════════════════════════════════════════════╝

⚠️  IMPORTANT: This AI system provides INFORMATIONAL guidance only.

❌ NOT A SUBSTITUTE for professional medical advice, diagnosis, or
   treatment from qualified healthcare providers.

✓  USE as a preliminary guide to understand potential health concerns.

🚨 EMERGENCY: If experiencing severe symptoms (chest pain, difficulty
   breathing, severe bleeding, loss of consciousness), call emergency
   services IMMEDIATELY.

👨‍⚕️  ALWAYS consult with licensed healthcare professionals for proper
   diagnosis, treatment, and medical decisions.

📊 ACCURACY: AI predictions are based on patterns and probabilities.
   Individual cases may vary significantly.
"""
    
    def get_transparency_statement(self) -> str:
        """Get transparency statement about AI methods"""
        return """
╔════════════════════════════════════════════════════════════════╗
║                   HOW THIS AI SYSTEM WORKS                     ║
╚════════════════════════════════════════════════════════════════╝

This system uses multiple AI techniques:

1. 🤖 NATURAL LANGUAGE PROCESSING (NLP)
   - Understands your symptom descriptions
   - Extracts relevant medical information

2. 📊 BAYESIAN REASONING
   - Calculates probability of diseases given symptoms
   - Handles uncertainty in medical diagnosis

3. 🧠 MACHINE LEARNING
   - Decision Trees: Pattern recognition in symptom-disease relationships
   - k-Nearest Neighbors: Similarity-based diagnosis

4. 📋 RULE-BASED SYSTEM
   - Medical guidelines for recommendations
   - Severity-based action suggestions

5. 🗓️ PLANNING ALGORITHMS
   - Optimal appointment scheduling
   - Hospital/doctor matching

CONFIDENCE SCORES: All predictions include confidence levels to show
certainty of the diagnosis.

CONTINUOUS LEARNING: The system improves with more cases (with user
consent and privacy protection).
"""
    
    def log_ethical_compliance(self, action: str, details: Dict) -> None:
        """Log ethical compliance actions"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "details": details,
            "compliance_status": "COMPLIANT"
        }
        # In production, this would be logged to a secure audit trail
        print(f"[ETHICS LOG] {action}: {details.get('description', 'N/A')}")
    
    def validate_data_usage(self, data_type: str, purpose: str) -> bool:
        """Validate if data usage is ethical"""
        allowed_purposes = [
            "diagnosis_prediction",
            "recommendation_generation",
            "appointment_scheduling",
            "system_improvement"
        ]
        
        if purpose not in allowed_purposes:
            print(f"⚠️  Warning: Data usage for '{purpose}' not in approved list")
            return False
        
        return True
    
    def get_data_rights_info(self) -> str:
        """Get information about user data rights"""
        return """
╔════════════════════════════════════════════════════════════════╗
║                      YOUR DATA RIGHTS                          ║
╚════════════════════════════════════════════════════════════════╝

You have the following rights regarding your data:

✓ RIGHT TO ACCESS: View all data we have collected about you

✓ RIGHT TO DELETION: Request deletion of your data at any time

✓ RIGHT TO CORRECTION: Correct any inaccurate information

✓ RIGHT TO PORTABILITY: Export your data in a standard format

✓ RIGHT TO OBJECT: Opt-out of data processing for certain purposes

✓ RIGHT TO TRANSPARENCY: Understand how your data is used

To exercise these rights, contact the system administrator or use
the data management features in the application.
"""
    
    def check_emergency_symptoms(self, symptoms: List[str]) -> tuple:
        """Check for emergency symptoms that require immediate attention"""
        emergency_symptoms = {
            'chest_pain': 'Severe chest pain or pressure',
            'shortness_of_breath': 'Severe difficulty breathing',
            'loss_of_consciousness': 'Loss of consciousness or fainting',
            'severe_bleeding': 'Severe or uncontrolled bleeding',
            'severe_headache': 'Sudden severe headache (worst ever)',
            'confusion': 'Sudden confusion or difficulty speaking',
            'paralysis': 'Sudden weakness or paralysis',
            'seizure': 'Seizure or convulsions'
        }
        
        detected_emergencies = []
        for symptom in symptoms:
            if symptom in emergency_symptoms:
                detected_emergencies.append(emergency_symptoms[symptom])
        
        is_emergency = len(detected_emergencies) > 0
        
        return is_emergency, detected_emergencies
    
    def get_emergency_alert(self, emergency_symptoms: List[str]) -> str:
        """Get emergency alert message"""
        alert = """
╔════════════════════════════════════════════════════════════════╗
║                    🚨 EMERGENCY ALERT 🚨                       ║
╚════════════════════════════════════════════════════════════════╝

⚠️  CRITICAL: You have reported symptoms that may require IMMEDIATE
   medical attention:

"""
        for symptom in emergency_symptoms:
            alert += f"   • {symptom}\n"
        
        alert += """
🚑 CALL EMERGENCY SERVICES (911 or local emergency number) NOW!

DO NOT wait for an appointment or rely on this AI system.

These symptoms may indicate a life-threatening condition requiring
immediate professional medical intervention.
"""
        return alert
    
    def get_bias_mitigation_statement(self) -> str:
        """Statement about bias mitigation efforts"""
        return """
╔════════════════════════════════════════════════════════════════╗
║                    BIAS MITIGATION EFFORTS                     ║
╚════════════════════════════════════════════════════════════════╝

We are committed to reducing bias in AI healthcare:

• DIVERSE TRAINING DATA: Using datasets representing various
  demographics, ages, and populations

• REGULAR AUDITS: Monitoring for disparate performance across groups

• TRANSPARENT LIMITATIONS: Acknowledging when data is limited for
  certain populations

• CONTINUOUS IMPROVEMENT: Updating models to reduce identified biases

• HUMAN OVERSIGHT: Recommendations reviewed by medical professionals

Note: Despite these efforts, AI systems may still exhibit biases.
Always seek professional medical advice for personalized care.
"""


# Global ethics manager instance
ethics_manager = EthicsManager()
