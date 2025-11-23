"""
Utility functions for the AI Healthcare Assistant
"""

import json
import os
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any


def load_json(filepath: str) -> Dict:
    """Load JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {filepath} not found")
        return {}
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {filepath}")
        return {}


def save_json(data: Dict, filepath: str) -> bool:
    """Save data to JSON file"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving to {filepath}: {e}")
        return False


def load_csv(filepath: str) -> pd.DataFrame:
    """Load CSV file into DataFrame"""
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File {filepath} not found")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return pd.DataFrame()


def normalize_symptom(symptom: str) -> str:
    """Normalize symptom name"""
    # Convert to lowercase and replace spaces with underscores
    return symptom.lower().strip().replace(' ', '_').replace('-', '_')


def calculate_similarity(symptoms1: List[str], symptoms2: List[str]) -> float:
    """Calculate Jaccard similarity between two symptom lists"""
    set1 = set(symptoms1)
    set2 = set(symptoms2)
    
    if not set1 and not set2:
        return 0.0
    
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    
    return intersection / union if union > 0 else 0.0


def get_severity_score(severity: str) -> int:
    """Convert severity level to numeric score"""
    severity_map = {
        'mild': 1,
        'moderate': 2,
        'moderate to severe': 3,
        'severe': 4
    }
    return severity_map.get(severity.lower(), 2)


def format_confidence(confidence: float) -> str:
    """Format confidence score as percentage"""
    return f"{confidence * 100:.1f}%"


def get_time_slots(date: datetime, num_slots: int = 8) -> List[str]:
    """Generate available time slots for a given date"""
    slots = []
    start_hour = 9  # 9 AM
    
    for i in range(num_slots):
        hour = start_hour + i
        if hour < 12:
            time_str = f"{hour:02d}:00 AM"
        elif hour == 12:
            time_str = "12:00 PM"
        else:
            time_str = f"{hour-12:02d}:00 PM"
        slots.append(time_str)
    
    return slots


def get_next_available_dates(num_days: int = 7) -> List[str]:
    """Get next available dates for appointments"""
    dates = []
    current_date = datetime.now()
    
    for i in range(1, num_days + 1):
        next_date = current_date + timedelta(days=i)
        # Skip Sundays (weekday 6)
        if next_date.weekday() != 6:
            dates.append(next_date.strftime("%Y-%m-%d"))
    
    return dates


def validate_symptoms(symptoms: List[str], valid_symptoms: List[str]) -> tuple:
    """Validate user symptoms against known symptoms"""
    valid = []
    invalid = []
    
    for symptom in symptoms:
        normalized = normalize_symptom(symptom)
        if normalized in valid_symptoms:
            valid.append(normalized)
        else:
            invalid.append(symptom)
    
    return valid, invalid


def calculate_urgency(predicted_diseases: List[Dict], symptoms: List[str]) -> str:
    """Calculate urgency level based on diseases and symptoms"""
    # Check for emergency symptoms
    emergency_symptoms = ['chest_pain', 'shortness_of_breath', 'severe_headache', 
                         'confusion', 'loss_of_consciousness']
    
    for symptom in symptoms:
        if symptom in emergency_symptoms:
            return "EMERGENCY"
    
    # Check disease severity
    if predicted_diseases:
        max_severity = max([get_severity_score(d.get('severity', 'mild')) 
                           for d in predicted_diseases])
        
        if max_severity >= 4:
            return "HIGH"
        elif max_severity >= 3:
            return "MEDIUM"
        else:
            return "LOW"
    
    return "LOW"


def format_disease_info(disease_name: str, disease_data: Dict, confidence: float) -> str:
    """Format disease information for display"""
    info = f"\n{'='*60}\n"
    info += f"Disease: {disease_name}\n"
    info += f"Confidence: {format_confidence(confidence)}\n"
    info += f"Severity: {disease_data.get('severity', 'Unknown')}\n"
    info += f"Description: {disease_data.get('description', 'N/A')}\n"
    info += f"Duration: {disease_data.get('duration', 'N/A')}\n"
    info += f"{'='*60}\n"
    return info


def log_interaction(user_id: str, symptoms: List[str], predictions: List[Dict], 
                   recommendations: Dict, log_file: str = "data/interaction_log.json"):
    """Log user interaction for learning purposes"""
    try:
        # Load existing logs
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
        else:
            logs = []
        
        # Create new log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "symptoms": symptoms,
            "predictions": predictions,
            "recommendations": recommendations
        }
        
        logs.append(log_entry)
        
        # Save updated logs
        save_json(logs, log_file)
        
    except Exception as e:
        print(f"Error logging interaction: {e}")


def get_project_root() -> str:
    """Get the project root directory"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_data_path(filename: str) -> str:
    """Get full path to data file"""
    return os.path.join(get_project_root(), 'data', filename)


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_colored(text: str, color: str = Colors.OKBLUE):
    """Print colored text to terminal"""
    print(f"{color}{text}{Colors.ENDC}")


def print_header(text: str):
    """Print formatted header"""
    print_colored(f"\n{'='*60}", Colors.HEADER)
    print_colored(f"{text.center(60)}", Colors.HEADER)
    print_colored(f"{'='*60}\n", Colors.HEADER)


def print_success(text: str):
    """Print success message"""
    print_colored(f"✓ {text}", Colors.OKGREEN)


def print_warning(text: str):
    """Print warning message"""
    print_colored(f"⚠ {text}", Colors.WARNING)


def print_error(text: str):
    """Print error message"""
    print_colored(f"✗ {text}", Colors.FAIL)
