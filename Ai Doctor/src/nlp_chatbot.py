"""
NLP Chatbot Module - Natural Language Processing for user interaction
Handles symptom extraction, intent recognition, and conversational responses
"""

import re
import nltk
from typing import List, Dict, Tuple
import random

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


class NLPChatbot:
    """NLP-powered chatbot for healthcare interaction"""
    
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Symptom keywords and their normalized forms
        self.symptom_keywords = {
            'fever': ['fever', 'temperature', 'hot', 'burning', 'feverish'],
            'cough': ['cough', 'coughing', 'coughed'],
            'fatigue': ['tired', 'fatigue', 'exhausted', 'weakness', 'weak', 'energy'],
            'headache': ['headache', 'head', 'pain in head', 'migraine'],
            'sore_throat': ['sore throat', 'throat pain', 'throat', 'swallowing'],
            'runny_nose': ['runny nose', 'nasal', 'nose', 'sneezing', 'sneeze'],
            'body_ache': ['body ache', 'body pain', 'aching', 'aches'],
            'shortness_of_breath': ['breath', 'breathing', 'breathless', 'shortness of breath'],
            'chest_pain': ['chest pain', 'chest', 'heart pain'],
            'nausea': ['nausea', 'nauseous', 'sick', 'queasy'],
            'vomiting': ['vomit', 'vomiting', 'throw up', 'throwing up'],
            'diarrhea': ['diarrhea', 'loose stool', 'stomach'],
            'loss_of_taste': ['taste', 'no taste', 'cannot taste'],
            'loss_of_smell': ['smell', 'no smell', 'cannot smell'],
            'rash': ['rash', 'skin', 'spots', 'itchy'],
            'joint_pain': ['joint', 'joints', 'joint pain', 'arthritis'],
            'muscle_pain': ['muscle', 'muscles', 'muscle pain'],
            'chills': ['chills', 'shivering', 'cold', 'shaking'],
            'sweating': ['sweat', 'sweating', 'perspiration'],
            'dizziness': ['dizzy', 'dizziness', 'lightheaded', 'vertigo']
        }
        
        # Intent patterns
        self.intent_patterns = {
            'greeting': [r'\b(hi|hello|hey|greetings)\b'],
            'symptom_report': [r'\b(have|experiencing|feeling|suffering)\b', 
                             r'\b(symptom|symptoms|sick|ill|unwell)\b'],
            'question': [r'\b(what|why|how|when|where|can|should|is|are)\b'],
            'appointment': [r'\b(appointment|schedule|book|doctor|hospital)\b'],
            'help': [r'\b(help|assist|support)\b'],
            'goodbye': [r'\b(bye|goodbye|exit|quit|thanks|thank you)\b']
        }
        
        # Response templates
        self.responses = {
            'greeting': [
                "Hello! I'm your AI Healthcare Assistant. How can I help you today?",
                "Hi there! I'm here to help with your health concerns. What symptoms are you experiencing?",
                "Welcome! I can help analyze your symptoms and provide recommendations. What brings you here today?"
            ],
            'symptom_prompt': [
                "Please describe your symptoms. What are you experiencing?",
                "I'm here to help. Can you tell me about your symptoms?",
                "What symptoms are you currently experiencing?"
            ],
            'clarification': [
                "Could you provide more details about your symptoms?",
                "I'd like to understand better. Can you describe your symptoms more specifically?",
                "Please tell me more about what you're experiencing."
            ],
            'goodbye': [
                "Take care! Remember to consult a healthcare professional if symptoms persist.",
                "Goodbye! Wishing you good health. Don't hesitate to seek professional medical help.",
                "Thank you for using the AI Healthcare Assistant. Stay healthy!"
            ],
            'help': [
                "I can help you by:\n1. Analyzing your symptoms\n2. Suggesting possible conditions\n3. Recommending actions\n4. Scheduling appointments\nJust describe your symptoms to get started!",
                "I'm here to assist with symptom analysis and health recommendations. Tell me what symptoms you're experiencing."
            ]
        }
    
    def preprocess_text(self, text: str) -> List[str]:
        """Preprocess user input text"""
        # Convert to lowercase
        text = text.lower()
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        processed_tokens = [
            self.lemmatizer.lemmatize(token) 
            for token in tokens 
            if token.isalnum() and token not in self.stop_words
        ]
        
        return processed_tokens
    
    def extract_symptoms(self, text: str) -> List[str]:
        """Extract symptoms from user input using NLP"""
        text = text.lower()
        detected_symptoms = []
        
        # Check for each symptom keyword
        for symptom, keywords in self.symptom_keywords.items():
            for keyword in keywords:
                # Use word boundaries for better matching
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, text):
                    if symptom not in detected_symptoms:
                        detected_symptoms.append(symptom)
                    break
        
        return detected_symptoms
    
    def detect_intent(self, text: str) -> str:
        """Detect user intent from input"""
        text = text.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    return intent
        
        return 'unknown'
    
    def generate_response(self, intent: str, context: Dict = None) -> str:
        """Generate appropriate response based on intent"""
        if intent in self.responses:
            response = random.choice(self.responses[intent])
            
            # Add context-specific information
            if context:
                if 'symptoms_found' in context and context['symptoms_found']:
                    response += f"\n\nI detected these symptoms: {', '.join(context['symptoms_found'])}"
                    response += "\nIs this correct? (yes/no)"
                elif 'no_symptoms' in context and context['no_symptoms']:
                    response += "\n\nI couldn't detect specific symptoms. Please describe them more clearly."
            
            return response
        
        return "I'm here to help with your health concerns. Please describe your symptoms."
    
    def ask_followup_questions(self, current_symptoms: List[str], 
                               all_symptoms: List[str]) -> List[str]:
        """Generate follow-up questions for missing symptoms"""
        questions = []
        
        # Common symptom groups to ask about
        symptom_groups = {
            'respiratory': ['cough', 'shortness_of_breath', 'chest_pain'],
            'fever_related': ['fever', 'chills', 'sweating'],
            'digestive': ['nausea', 'vomiting', 'diarrhea'],
            'pain': ['headache', 'body_ache', 'muscle_pain', 'joint_pain']
        }
        
        for group_name, group_symptoms in symptom_groups.items():
            # Check if any symptom in group is present
            has_group_symptom = any(s in current_symptoms for s in group_symptoms)
            
            if has_group_symptom:
                # Ask about other symptoms in the same group
                for symptom in group_symptoms:
                    if symptom not in current_symptoms and symptom in all_symptoms:
                        questions.append(self._format_symptom_question(symptom))
                        if len(questions) >= 3:  # Limit to 3 questions
                            return questions
        
        return questions
    
    def _format_symptom_question(self, symptom: str) -> str:
        """Format a question about a specific symptom"""
        symptom_questions = {
            'fever': "Do you have a fever or elevated temperature?",
            'cough': "Are you experiencing any coughing?",
            'fatigue': "Do you feel unusually tired or fatigued?",
            'headache': "Do you have a headache?",
            'sore_throat': "Is your throat sore or painful?",
            'runny_nose': "Do you have a runny or stuffy nose?",
            'body_ache': "Are you experiencing body aches?",
            'shortness_of_breath': "Do you have difficulty breathing or shortness of breath?",
            'chest_pain': "Do you have any chest pain or discomfort?",
            'nausea': "Do you feel nauseous?",
            'vomiting': "Have you been vomiting?",
            'diarrhea': "Do you have diarrhea?",
            'chills': "Are you experiencing chills?",
            'sweating': "Do you have excessive sweating?",
            'dizziness': "Do you feel dizzy or lightheaded?"
        }
        
        return symptom_questions.get(symptom, f"Do you have {symptom.replace('_', ' ')}?")
    
    def parse_yes_no(self, text: str) -> bool:
        """Parse yes/no response"""
        text = text.lower().strip()
        
        yes_patterns = ['yes', 'yeah', 'yep', 'sure', 'correct', 'right', 'y']
        no_patterns = ['no', 'nope', 'nah', 'wrong', 'incorrect', 'n']
        
        for pattern in yes_patterns:
            if pattern in text:
                return True
        
        for pattern in no_patterns:
            if pattern in text:
                return False
        
        return None  # Unclear response
    
    def format_symptom_list(self, symptoms: List[str]) -> str:
        """Format symptom list for display"""
        if not symptoms:
            return "No symptoms detected"
        
        formatted = []
        for symptom in symptoms:
            # Convert underscore to space and capitalize
            formatted_symptom = symptom.replace('_', ' ').title()
            formatted.append(formatted_symptom)
        
        return ", ".join(formatted)
    
    def get_conversation_starter(self) -> str:
        """Get conversation starter message"""
        return """
╔════════════════════════════════════════════════════════════════╗
║          Welcome to AI Healthcare Assistant Chatbot           ║
╚════════════════════════════════════════════════════════════════╝

Hello! I'm your AI-powered healthcare assistant. I can help you:

✓ Analyze your symptoms
✓ Suggest possible conditions
✓ Provide health recommendations
✓ Schedule doctor appointments

Please describe your symptoms in natural language, and I'll do my
best to assist you.

Example: "I have a fever, cough, and feeling very tired"

Type 'help' for more information or 'quit' to exit.
"""
    
    def validate_input(self, text: str) -> Tuple[bool, str]:
        """Validate user input"""
        if not text or len(text.strip()) == 0:
            return False, "Please enter some text."
        
        if len(text) > 500:
            return False, "Input too long. Please keep it under 500 characters."
        
        # Check for potentially harmful input
        harmful_patterns = [r'<script', r'javascript:', r'eval\(']
        for pattern in harmful_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False, "Invalid input detected."
        
        return True, ""
    
    def get_symptom_severity_question(self, symptom: str) -> str:
        """Ask about symptom severity"""
        return f"On a scale of 1-10, how severe is your {symptom.replace('_', ' ')}? (1=mild, 10=severe)"
    
    def parse_severity(self, text: str) -> int:
        """Parse severity rating from text"""
        # Look for numbers 1-10
        numbers = re.findall(r'\b([1-9]|10)\b', text)
        if numbers:
            return int(numbers[0])
        return 5  # Default to moderate if unclear


# Create global chatbot instance
chatbot = NLPChatbot()
