"""
Main CLI Interface for AI Healthcare Assistant
Command-line interface for interacting with the healthcare agent
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.agent import HealthcareAgent
from src.utils import *


def print_menu():
    """Print main menu"""
    print("\n" + "="*60)
    print("AI HEALTHCARE ASSISTANT - MAIN MENU")
    print("="*60)
    print("\n1. Start Diagnosis")
    print("2. Train ML Models")
    print("3. View Knowledge Base Statistics")
    print("4. Schedule Appointment")
    print("5. Learn from Confirmed Case")
    print("6. View AI Transparency Info")
    print("7. View Data Rights")
    print("8. Help")
    print("9. Exit")
    print("\n" + "="*60)


def start_diagnosis(agent: HealthcareAgent):
    """Start diagnosis conversation"""
    print_header("SYMPTOM DIAGNOSIS")
    
    print(agent.chatbot.get_conversation_starter())
    
    # Collect symptoms
    print_colored("\nPlease describe your symptoms:", Colors.OKBLUE)
    print_colored("(You can describe them naturally, e.g., 'I have fever, cough, and feeling tired')\n", Colors.OKCYAN)
    
    user_input = input("Your symptoms: ").strip()
    
    if not user_input:
        print_warning("No input provided.")
        return
    
    # Run diagnosis
    response = agent.run_diagnosis(user_input)
    print(response)
    
    # Ask if user wants to schedule appointment
    if agent.predicted_diseases:
        print_colored("\n" + "="*60, Colors.OKBLUE)
        schedule = input("\nWould you like to schedule an appointment? (yes/no): ").strip().lower()
        
        if schedule in ['yes', 'y']:
            schedule_appointment_interactive(agent)


def train_models(agent: HealthcareAgent):
    """Train ML models"""
    print_header("TRAINING MACHINE LEARNING MODELS")
    
    print("This will train Decision Tree and k-NN classifiers on the dataset.")
    confirm = input("Continue? (yes/no): ").strip().lower()
    
    if confirm in ['yes', 'y']:
        metrics = agent.train_ml_models()
        
        if metrics:
            print("\n" + "="*60)
            print("TRAINING RESULTS")
            print("="*60)
            
            if 'decision_tree' in metrics:
                dt = metrics['decision_tree']
                print("\nDecision Tree:")
                print(f"  Training Accuracy: {dt['train_accuracy']:.3f}")
                print(f"  Test Accuracy: {dt['test_accuracy']:.3f}")
                print(f"  CV Accuracy: {dt['cv_accuracy']:.3f} (+/- {dt['cv_std']:.3f})")
            
            if 'knn' in metrics:
                knn = metrics['knn']
                print("\nk-Nearest Neighbors:")
                print(f"  Optimal k: {knn['optimal_k']}")
                print(f"  Training Accuracy: {knn['train_accuracy']:.3f}")
                print(f"  Test Accuracy: {knn['test_accuracy']:.3f}")
                print(f"  CV Accuracy: {knn['cv_accuracy']:.3f} (+/- {knn['cv_std']:.3f})")
            
            print("\n" + "="*60)


def view_kb_stats(agent: HealthcareAgent):
    """View knowledge base statistics"""
    print_header("KNOWLEDGE BASE STATISTICS")
    stats_text = agent.get_knowledge_stats()
    print(stats_text)


def schedule_appointment_interactive(agent: HealthcareAgent):
    """Interactive appointment scheduling"""
    print_header("APPOINTMENT SCHEDULING")
    
    if not agent.predicted_diseases:
        print_warning("No diagnosis available. Please run diagnosis first.")
        return
    
    # Show recommended doctors
    top_disease = agent.predicted_diseases[0]['disease']
    urgency = agent.recommendations.get('urgency', 'MODERATE')
    
    apt_recs = agent.planner.get_appointment_recommendations(top_disease, urgency)
    
    if not apt_recs.get('success'):
        print_error("No doctors available for this condition.")
        return
    
    print("\nRecommended Doctors:\n")
    
    doctors = apt_recs['recommended_doctors']
    for i, doc in enumerate(doctors, 1):
        print(f"{i}. Dr. {doc['doctor_name']}")
        print(f"   Specialty: {doc['specialty']}")
        print(f"   Hospital: {doc['hospital_name']} ({doc['location']})")
        print(f"   Rating: {doc['rating']}/5.0")
        print(f"   Fee: {doc['consultation_fee']}")
        print(f"   Next Available: {doc['next_available']}")
        print()
    
    # Select doctor
    try:
        choice = int(input("Select doctor (enter number): ").strip())
        
        if 1 <= choice <= len(doctors):
            selected_doc = doctors[choice - 1]
            
            # Get doctor ID (simplified - in real system would have proper ID mapping)
            doctor_id = choice
            
            # Schedule appointment
            print("\nScheduling appointment...")
            appointment = agent.schedule_appointment(doctor_id)
            
            if appointment.get('success'):
                print(agent.planner.format_appointment_details(appointment))
            else:
                print_error(f"Failed to schedule: {appointment.get('message', 'Unknown error')}")
        else:
            print_warning("Invalid selection.")
    
    except ValueError:
        print_error("Invalid input. Please enter a number.")


def learn_from_case(agent: HealthcareAgent):
    """Learn from a confirmed diagnosis"""
    print_header("LEARN FROM CONFIRMED CASE")
    
    print("This feature allows the system to learn from confirmed diagnoses.")
    print("Enter the symptoms and confirmed disease to update the knowledge base.\n")
    
    # Get symptoms
    symptoms_input = input("Enter symptoms (comma-separated): ").strip()
    if not symptoms_input:
        print_warning("No symptoms provided.")
        return
    
    symptoms = [s.strip().lower().replace(' ', '_') for s in symptoms_input.split(',')]
    
    # Get confirmed disease
    disease = input("Enter confirmed disease: ").strip()
    if not disease:
        print_warning("No disease provided.")
        return
    
    # Learn
    success = agent.learn(symptoms, disease)
    
    if success:
        print_success("\n✓ System has learned from this case!")
        print("The knowledge base and ML models have been updated.")
    else:
        print_error("\n✗ Failed to learn from this case.")


def show_help():
    """Show help information"""
    print_header("HELP - AI HEALTHCARE ASSISTANT")
    
    print("""
This AI Healthcare Assistant uses multiple AI techniques to help with:

1. SYMPTOM ANALYSIS
   - Describe your symptoms in natural language
   - The system will extract and analyze them
   - Get probabilistic disease predictions

2. AI TECHNIQUES USED
   - Natural Language Processing (NLP) for understanding symptoms
   - Bayesian Reasoning for probabilistic inference
   - Machine Learning (Decision Trees, k-NN) for pattern recognition
   - Rule-based Expert System for recommendations
   - Planning Algorithms for appointment scheduling

3. DIAGNOSIS PROCESS
   - Enter symptoms naturally (e.g., "I have fever and cough")
   - System analyzes using multiple AI methods
   - Provides confidence scores and recommendations
   - Suggests appropriate actions and doctors

4. APPOINTMENT SCHEDULING
   - Get doctor recommendations based on diagnosis
   - View available appointments
   - Schedule with optimal doctors

5. CONTINUOUS LEARNING
   - System learns from confirmed cases
   - Updates knowledge base automatically
   - Improves accuracy over time

6. ETHICS & PRIVACY
   - Your data is anonymized and encrypted
   - Transparent AI decision-making
   - Clear disclaimers about limitations
   - Emergency symptom detection

IMPORTANT: This is an educational AI system. Always consult
qualified healthcare professionals for medical decisions.

For more information, select option 6 (AI Transparency) from the menu.
""")


def main():
    """Main function"""
    print_header("AI-BASED SMART HEALTHCARE ASSISTANT")
    print_colored("Powered by Multiple AI Techniques\n", Colors.OKCYAN)
    
    # Create agent
    try:
        agent = HealthcareAgent()
    except Exception as e:
        print_error(f"Failed to initialize agent: {e}")
        return
    
    # Initialize session with consent
    if not agent.initialize_session():
        return
    
    # Main loop
    while True:
        try:
            print_menu()
            choice = input("\nEnter your choice (1-9): ").strip()
            
            if choice == '1':
                start_diagnosis(agent)
            
            elif choice == '2':
                train_models(agent)
            
            elif choice == '3':
                view_kb_stats(agent)
            
            elif choice == '4':
                schedule_appointment_interactive(agent)
            
            elif choice == '5':
                learn_from_case(agent)
            
            elif choice == '6':
                agent.show_transparency_info()
            
            elif choice == '7':
                agent.show_data_rights()
            
            elif choice == '8':
                show_help()
            
            elif choice == '9':
                print_colored("\n" + "="*60, Colors.OKGREEN)
                print_colored("Thank you for using AI Healthcare Assistant!", Colors.OKGREEN)
                print_colored("Stay healthy and consult professionals for medical advice.", Colors.OKGREEN)
                print_colored("="*60 + "\n", Colors.OKGREEN)
                break
            
            else:
                print_warning("Invalid choice. Please enter a number between 1 and 9.")
        
        except KeyboardInterrupt:
            print_colored("\n\nExiting...", Colors.WARNING)
            break
        
        except Exception as e:
            print_error(f"An error occurred: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
