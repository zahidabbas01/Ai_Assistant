"""
Decision Rules Module - Rule-based recommendation system
Implements expert system rules for medical recommendations
"""

from typing import List, Dict, Tuple
from enum import Enum


class ActionType(Enum):
    """Types of recommended actions"""
    EMERGENCY = "EMERGENCY - Call 911 immediately"
    URGENT_CARE = "Visit urgent care or ER within 24 hours"
    DOCTOR_VISIT = "Schedule doctor appointment within 1-3 days"
    MONITOR = "Monitor symptoms and rest at home"
    LIFESTYLE = "Lifestyle changes and home remedies"
    PREVENTIVE = "Preventive care and follow-up"


class Severity(Enum):
    """Severity levels"""
    CRITICAL = 4
    HIGH = 3
    MODERATE = 2
    LOW = 1


class DecisionRuleEngine:
    """
    Rule-based expert system for medical recommendations
    Uses if-then rules based on medical guidelines
    """
    
    def __init__(self):
        self.emergency_rules = self._load_emergency_rules()
        self.severity_rules = self._load_severity_rules()
        self.treatment_rules = self._load_treatment_rules()
        self.lifestyle_rules = self._load_lifestyle_rules()
    
    def _load_emergency_rules(self) -> Dict:
        """Load emergency symptom rules"""
        return {
            'chest_pain': {
                'action': ActionType.EMERGENCY,
                'reason': 'Chest pain may indicate heart attack or serious cardiac condition',
                'immediate_steps': [
                    'Call 911 immediately',
                    'Chew aspirin if not allergic',
                    'Stay calm and sit down',
                    'Do not drive yourself'
                ]
            },
            'shortness_of_breath': {
                'action': ActionType.EMERGENCY,
                'reason': 'Severe breathing difficulty requires immediate medical attention',
                'immediate_steps': [
                    'Call 911 if severe',
                    'Sit upright',
                    'Loosen tight clothing',
                    'Stay calm'
                ]
            },
            'severe_headache': {
                'action': ActionType.EMERGENCY,
                'reason': 'Sudden severe headache may indicate stroke or aneurysm',
                'immediate_steps': [
                    'Call 911 immediately',
                    'Note time of onset',
                    'Do not take medication without medical advice'
                ]
            },
            'loss_of_consciousness': {
                'action': ActionType.EMERGENCY,
                'reason': 'Loss of consciousness requires immediate evaluation',
                'immediate_steps': [
                    'Call 911 immediately',
                    'Check breathing and pulse',
                    'Place in recovery position if breathing'
                ]
            }
        }
    
    def _load_severity_rules(self) -> Dict:
        """Load disease severity rules"""
        return {
            'Pneumonia': {
                'severity': Severity.HIGH,
                'action': ActionType.URGENT_CARE,
                'monitoring': ['Temperature', 'Breathing rate', 'Oxygen levels']
            },
            'COVID-19': {
                'severity': Severity.HIGH,
                'action': ActionType.URGENT_CARE,
                'monitoring': ['Temperature', 'Oxygen saturation', 'Breathing']
            },
            'Flu': {
                'severity': Severity.MODERATE,
                'action': ActionType.DOCTOR_VISIT,
                'monitoring': ['Temperature', 'Hydration', 'Symptom progression']
            },
            'Common Cold': {
                'severity': Severity.LOW,
                'action': ActionType.MONITOR,
                'monitoring': ['Symptom duration', 'Fever development']
            },
            'Malaria': {
                'severity': Severity.HIGH,
                'action': ActionType.URGENT_CARE,
                'monitoring': ['Temperature cycles', 'Consciousness level']
            },
            'Dengue Fever': {
                'severity': Severity.HIGH,
                'action': ActionType.URGENT_CARE,
                'monitoring': ['Platelet count', 'Bleeding signs', 'Blood pressure']
            },
            'Tuberculosis': {
                'severity': Severity.HIGH,
                'action': ActionType.URGENT_CARE,
                'monitoring': ['Cough progression', 'Weight', 'Night sweats']
            },
            'Asthma': {
                'severity': Severity.MODERATE,
                'action': ActionType.DOCTOR_VISIT,
                'monitoring': ['Peak flow', 'Trigger exposure', 'Medication use']
            },
            'Migraine': {
                'severity': Severity.MODERATE,
                'action': ActionType.DOCTOR_VISIT,
                'monitoring': ['Frequency', 'Triggers', 'Severity']
            },
            'Gastroenteritis': {
                'severity': Severity.LOW,
                'action': ActionType.MONITOR,
                'monitoring': ['Hydration', 'Symptom duration', 'Fever']
            }
        }
    
    def _load_treatment_rules(self) -> Dict:
        """Load treatment recommendation rules"""
        return {
            'Common Cold': {
                'medications': ['Rest', 'Fluids', 'OTC pain relievers', 'Decongestants'],
                'duration': '7-10 days',
                'when_to_see_doctor': [
                    'Symptoms last more than 10 days',
                    'High fever (>101°F)',
                    'Severe symptoms'
                ]
            },
            'Flu': {
                'medications': ['Antiviral drugs (if within 48 hours)', 'Rest', 'Fluids', 'Fever reducers'],
                'duration': '1-2 weeks',
                'when_to_see_doctor': [
                    'Difficulty breathing',
                    'Chest pain',
                    'Persistent fever',
                    'Confusion'
                ]
            },
            'COVID-19': {
                'medications': ['Rest', 'Fluids', 'Fever reducers', 'Oxygen therapy if needed'],
                'duration': '2-4 weeks',
                'when_to_see_doctor': [
                    'Difficulty breathing',
                    'Persistent chest pain',
                    'Confusion',
                    'Bluish lips or face'
                ]
            },
            'Pneumonia': {
                'medications': ['Antibiotics (bacterial)', 'Rest', 'Fluids', 'Oxygen therapy'],
                'duration': '2-3 weeks',
                'when_to_see_doctor': [
                    'Immediate medical attention required',
                    'May require hospitalization'
                ]
            },
            'Migraine': {
                'medications': ['Pain relievers', 'Triptans', 'Anti-nausea drugs', 'Preventive medications'],
                'duration': '4-72 hours per episode',
                'when_to_see_doctor': [
                    'Frequent migraines',
                    'Severe pain',
                    'New symptoms'
                ]
            },
            'Gastroenteritis': {
                'medications': ['Oral rehydration', 'Rest', 'Bland diet', 'Anti-diarrheal (if appropriate)'],
                'duration': '1-3 days',
                'when_to_see_doctor': [
                    'Severe dehydration',
                    'Blood in stool',
                    'High fever',
                    'Symptoms last >3 days'
                ]
            }
        }
    
    def _load_lifestyle_rules(self) -> Dict:
        """Load lifestyle recommendation rules"""
        return {
            'respiratory_conditions': {
                'recommendations': [
                    'Avoid smoking and secondhand smoke',
                    'Stay hydrated',
                    'Use humidifier',
                    'Get adequate rest',
                    'Avoid allergens and irritants'
                ]
            },
            'infectious_diseases': {
                'recommendations': [
                    'Isolate to prevent spread',
                    'Wash hands frequently',
                    'Cover coughs and sneezes',
                    'Disinfect surfaces',
                    'Avoid close contact with others'
                ]
            },
            'chronic_conditions': {
                'recommendations': [
                    'Regular medical follow-ups',
                    'Medication adherence',
                    'Lifestyle modifications',
                    'Stress management',
                    'Regular exercise (as appropriate)'
                ]
            },
            'general_wellness': {
                'recommendations': [
                    'Maintain healthy diet',
                    'Regular exercise',
                    'Adequate sleep (7-9 hours)',
                    'Stress management',
                    'Regular health check-ups'
                ]
            }
        }
    
    def evaluate_symptoms(self, symptoms: List[str]) -> Dict:
        """
        Evaluate symptoms and determine urgency level
        Returns action recommendation and reasoning
        """
        # Check for emergency symptoms first
        for symptom in symptoms:
            if symptom in self.emergency_rules:
                rule = self.emergency_rules[symptom]
                return {
                    'urgency': 'CRITICAL',
                    'action': rule['action'].value,
                    'reason': rule['reason'],
                    'immediate_steps': rule['immediate_steps'],
                    'severity_score': Severity.CRITICAL.value
                }
        
        # Check for high-risk symptom combinations
        high_risk_combinations = [
            (['fever', 'shortness_of_breath', 'chest_pain'], 'Possible pneumonia or COVID-19'),
            (['fever', 'severe_headache', 'rash'], 'Possible meningitis'),
            (['fever', 'vomiting', 'diarrhea'], 'Severe gastroenteritis with dehydration risk')
        ]
        
        for symptom_combo, condition in high_risk_combinations:
            if all(s in symptoms for s in symptom_combo):
                return {
                    'urgency': 'HIGH',
                    'action': ActionType.URGENT_CARE.value,
                    'reason': f'{condition} - requires prompt medical evaluation',
                    'immediate_steps': [
                        'Seek medical attention within 24 hours',
                        'Monitor symptoms closely',
                        'Stay hydrated'
                    ],
                    'severity_score': Severity.HIGH.value
                }
        
        # Moderate urgency
        moderate_symptoms = ['fever', 'persistent_cough', 'body_ache', 'fatigue']
        if any(s in symptoms for s in moderate_symptoms):
            return {
                'urgency': 'MODERATE',
                'action': ActionType.DOCTOR_VISIT.value,
                'reason': 'Symptoms suggest possible infection or illness requiring medical evaluation',
                'immediate_steps': [
                    'Schedule doctor appointment within 1-3 days',
                    'Rest and stay hydrated',
                    'Monitor temperature',
                    'Take OTC medications as appropriate'
                ],
                'severity_score': Severity.MODERATE.value
            }
        
        # Low urgency
        return {
            'urgency': 'LOW',
            'action': ActionType.MONITOR.value,
            'reason': 'Mild symptoms that can be managed at home',
            'immediate_steps': [
                'Rest and monitor symptoms',
                'Stay hydrated',
                'Use home remedies',
                'Seek medical attention if symptoms worsen'
            ],
            'severity_score': Severity.LOW.value
        }
    
    def get_recommendations(self, predicted_diseases: List[Dict], 
                          symptoms: List[str]) -> Dict:
        """
        Generate comprehensive recommendations based on predicted diseases
        """
        if not predicted_diseases:
            return self.evaluate_symptoms(symptoms)
        
        # Get top predicted disease
        top_disease = predicted_diseases[0]
        disease_name = top_disease['disease']
        confidence = top_disease.get('probability', 0)
        
        recommendations = {
            'disease': disease_name,
            'confidence': confidence,
            'urgency': 'MODERATE',
            'action': ActionType.DOCTOR_VISIT.value,
            'immediate_steps': [],
            'treatment': {},
            'lifestyle': [],
            'monitoring': [],
            'when_to_seek_help': []
        }
        
        # Check emergency symptoms first
        symptom_eval = self.evaluate_symptoms(symptoms)
        if symptom_eval['urgency'] == 'CRITICAL':
            return symptom_eval
        
        # Get disease-specific rules
        if disease_name in self.severity_rules:
            severity_rule = self.severity_rules[disease_name]
            recommendations['urgency'] = severity_rule['severity'].name
            recommendations['action'] = severity_rule['action'].value
            recommendations['monitoring'] = severity_rule['monitoring']
        
        # Get treatment recommendations
        if disease_name in self.treatment_rules:
            treatment_rule = self.treatment_rules[disease_name]
            recommendations['treatment'] = {
                'medications': treatment_rule['medications'],
                'duration': treatment_rule['duration']
            }
            recommendations['when_to_seek_help'] = treatment_rule['when_to_see_doctor']
        
        # Get lifestyle recommendations
        category = self._categorize_disease(disease_name)
        if category in self.lifestyle_rules:
            recommendations['lifestyle'] = self.lifestyle_rules[category]['recommendations']
        
        # Generate immediate steps based on severity
        recommendations['immediate_steps'] = self._generate_immediate_steps(
            recommendations['urgency'],
            disease_name
        )
        
        return recommendations
    
    def _categorize_disease(self, disease_name: str) -> str:
        """Categorize disease for lifestyle recommendations"""
        respiratory = ['Common Cold', 'Flu', 'COVID-19', 'Pneumonia', 'Bronchitis', 
                      'Asthma', 'Tuberculosis']
        infectious = ['Flu', 'COVID-19', 'Malaria', 'Dengue Fever', 'Typhoid', 
                     'Tuberculosis', 'Strep Throat']
        chronic = ['Asthma', 'Hypertension', 'Diabetes', 'Migraine']
        
        if disease_name in respiratory:
            return 'respiratory_conditions'
        elif disease_name in infectious:
            return 'infectious_diseases'
        elif disease_name in chronic:
            return 'chronic_conditions'
        else:
            return 'general_wellness'
    
    def _generate_immediate_steps(self, urgency: str, disease: str) -> List[str]:
        """Generate immediate action steps based on urgency"""
        if urgency == 'CRITICAL':
            return [
                '🚨 Call 911 or emergency services immediately',
                'Do not wait or try to drive yourself',
                'Stay calm and follow emergency dispatcher instructions'
            ]
        elif urgency == 'HIGH':
            return [
                '⚠️ Seek medical attention within 24 hours',
                'Visit urgent care or emergency room',
                'Monitor symptoms closely',
                'Have someone stay with you if possible'
            ]
        elif urgency == 'MODERATE':
            return [
                '📞 Schedule doctor appointment within 1-3 days',
                'Rest and avoid strenuous activities',
                'Stay well hydrated',
                'Monitor temperature and symptoms',
                'Take appropriate OTC medications'
            ]
        else:  # LOW
            return [
                '🏠 Rest at home and monitor symptoms',
                'Stay hydrated with water and fluids',
                'Use home remedies as appropriate',
                'Seek medical attention if symptoms worsen or persist',
                'Maintain good hygiene'
            ]
    
    def format_recommendations(self, recommendations: Dict) -> str:
        """Format recommendations for display"""
        output = "\n" + "="*60 + "\n"
        output += "RECOMMENDATIONS\n"
        output += "="*60 + "\n\n"
        
        # Urgency and action
        output += f"Urgency Level: {recommendations['urgency']}\n"
        output += f"Recommended Action: {recommendations['action']}\n\n"
        
        # Immediate steps
        if recommendations.get('immediate_steps'):
            output += "Immediate Steps:\n"
            for step in recommendations['immediate_steps']:
                output += f"  • {step}\n"
            output += "\n"
        
        # Treatment
        if recommendations.get('treatment'):
            treatment = recommendations['treatment']
            output += "Treatment:\n"
            if treatment.get('medications'):
                output += "  Medications/Care:\n"
                for med in treatment['medications']:
                    output += f"    - {med}\n"
            if treatment.get('duration'):
                output += f"  Expected Duration: {treatment['duration']}\n"
            output += "\n"
        
        # Monitoring
        if recommendations.get('monitoring'):
            output += "Monitor:\n"
            for item in recommendations['monitoring']:
                output += f"  • {item}\n"
            output += "\n"
        
        # Lifestyle
        if recommendations.get('lifestyle'):
            output += "Lifestyle Recommendations:\n"
            for rec in recommendations['lifestyle']:
                output += f"  • {rec}\n"
            output += "\n"
        
        # When to seek help
        if recommendations.get('when_to_seek_help'):
            output += "⚠️  Seek Medical Help If:\n"
            for condition in recommendations['when_to_seek_help']:
                output += f"  • {condition}\n"
            output += "\n"
        
        output += "="*60 + "\n"
        
        return output


# Global rule engine instance
rule_engine = DecisionRuleEngine()
