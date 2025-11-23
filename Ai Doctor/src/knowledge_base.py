"""
Knowledge Base Module - Knowledge representation and management
Implements semantic networks and knowledge updates
"""

import json
import os
from typing import Dict, List, Set, Tuple
from datetime import datetime


class KnowledgeBase:
    """
    Knowledge base for medical information
    Implements knowledge representation using semantic networks
    """
    
    def __init__(self, kb_path: str = 'data/knowledge_base.json'):
        self.kb_path = kb_path
        self.knowledge = {}
        self.semantic_network = {}
        self.update_history = []
        
        self._load_knowledge()
        self._build_semantic_network()
    
    def _load_knowledge(self) -> None:
        """Load knowledge base from file"""
        try:
            with open(self.kb_path, 'r') as f:
                self.knowledge = json.load(f)
            print(f"✓ Knowledge base loaded: {len(self.knowledge.get('diseases', {}))} diseases")
        except Exception as e:
            print(f"Error loading knowledge base: {e}")
            self.knowledge = {'diseases': {}, 'symptoms_list': []}
    
    def _build_semantic_network(self) -> None:
        """
        Build semantic network representing relationships
        Format: {entity: {relation: [related_entities]}}
        """
        self.semantic_network = {
            'diseases': {},
            'symptoms': {},
            'causes': {},
            'treatments': {}
        }
        
        # Build disease-symptom relationships
        for disease_name, disease_data in self.knowledge.get('diseases', {}).items():
            # Disease node
            self.semantic_network['diseases'][disease_name] = {
                'has_symptoms': list(disease_data.get('symptoms', {}).keys()),
                'has_severity': disease_data.get('severity', 'unknown'),
                'caused_by': disease_data.get('common_causes', []),
                'duration': disease_data.get('duration', 'unknown')
            }
            
            # Symptom nodes
            for symptom in disease_data.get('symptoms', {}).keys():
                if symptom not in self.semantic_network['symptoms']:
                    self.semantic_network['symptoms'][symptom] = {
                        'indicates': [],
                        'severity_in': {}
                    }
                
                self.semantic_network['symptoms'][symptom]['indicates'].append(disease_name)
                self.semantic_network['symptoms'][symptom]['severity_in'][disease_name] = \
                    disease_data['symptoms'][symptom]
    
    def query_disease(self, disease_name: str) -> Dict:
        """Query information about a disease"""
        return self.knowledge.get('diseases', {}).get(disease_name, {})
    
    def query_symptom(self, symptom: str) -> Dict:
        """Query which diseases are associated with a symptom"""
        if symptom not in self.semantic_network['symptoms']:
            return {}
        
        symptom_info = self.semantic_network['symptoms'][symptom]
        
        result = {
            'symptom': symptom,
            'associated_diseases': [],
            'total_diseases': len(symptom_info['indicates'])
        }
        
        for disease in symptom_info['indicates']:
            probability = symptom_info['severity_in'].get(disease, 0)
            result['associated_diseases'].append({
                'disease': disease,
                'probability': probability,
                'strength': 'strong' if probability > 0.7 else 'moderate' if probability > 0.4 else 'weak'
            })
        
        # Sort by probability
        result['associated_diseases'].sort(key=lambda x: x['probability'], reverse=True)
        
        return result
    
    def find_related_diseases(self, disease_name: str, 
                            similarity_threshold: float = 0.3) -> List[Dict]:
        """
        Find diseases related to given disease based on symptom overlap
        """
        if disease_name not in self.knowledge.get('diseases', {}):
            return []
        
        target_symptoms = set(self.knowledge['diseases'][disease_name].get('symptoms', {}).keys())
        related = []
        
        for other_disease, other_data in self.knowledge.get('diseases', {}).items():
            if other_disease == disease_name:
                continue
            
            other_symptoms = set(other_data.get('symptoms', {}).keys())
            
            # Calculate Jaccard similarity
            intersection = len(target_symptoms.intersection(other_symptoms))
            union = len(target_symptoms.union(other_symptoms))
            
            if union > 0:
                similarity = intersection / union
                
                if similarity >= similarity_threshold:
                    related.append({
                        'disease': other_disease,
                        'similarity': similarity,
                        'common_symptoms': list(target_symptoms.intersection(other_symptoms)),
                        'severity': other_data.get('severity', 'unknown')
                    })
        
        # Sort by similarity
        related.sort(key=lambda x: x['similarity'], reverse=True)
        
        return related
    
    def get_symptom_hierarchy(self) -> Dict:
        """
        Get hierarchical organization of symptoms
        Groups symptoms by body system
        """
        hierarchy = {
            'respiratory': [],
            'digestive': [],
            'neurological': [],
            'systemic': [],
            'sensory': [],
            'dermatological': [],
            'musculoskeletal': []
        }
        
        # Categorize symptoms
        symptom_categories = {
            'respiratory': ['cough', 'shortness_of_breath', 'chest_pain', 'sore_throat', 'runny_nose'],
            'digestive': ['nausea', 'vomiting', 'diarrhea'],
            'neurological': ['headache', 'dizziness'],
            'systemic': ['fever', 'fatigue', 'chills', 'sweating'],
            'sensory': ['loss_of_taste', 'loss_of_smell'],
            'dermatological': ['rash'],
            'musculoskeletal': ['body_ache', 'joint_pain', 'muscle_pain']
        }
        
        for category, symptoms in symptom_categories.items():
            for symptom in symptoms:
                if symptom in self.knowledge.get('symptoms_list', []):
                    hierarchy[category].append(symptom)
        
        return hierarchy
    
    def add_disease(self, disease_name: str, disease_data: Dict) -> bool:
        """Add new disease to knowledge base"""
        try:
            if 'diseases' not in self.knowledge:
                self.knowledge['diseases'] = {}
            
            self.knowledge['diseases'][disease_name] = disease_data
            
            # Update semantic network
            self._build_semantic_network()
            
            # Log update
            self._log_update('add_disease', disease_name, disease_data)
            
            # Save to file
            return self._save_knowledge()
            
        except Exception as e:
            print(f"Error adding disease: {e}")
            return False
    
    def update_disease(self, disease_name: str, updates: Dict) -> bool:
        """Update existing disease information"""
        try:
            if disease_name not in self.knowledge.get('diseases', {}):
                print(f"Disease {disease_name} not found")
                return False
            
            # Update disease data
            self.knowledge['diseases'][disease_name].update(updates)
            
            # Rebuild semantic network
            self._build_semantic_network()
            
            # Log update
            self._log_update('update_disease', disease_name, updates)
            
            # Save to file
            return self._save_knowledge()
            
        except Exception as e:
            print(f"Error updating disease: {e}")
            return False
    
    def update_symptom_probability(self, disease_name: str, 
                                  symptom: str, 
                                  new_probability: float) -> bool:
        """
        Update probability of symptom for a disease
        Implements learning from new cases
        """
        try:
            if disease_name not in self.knowledge.get('diseases', {}):
                return False
            
            if 'symptoms' not in self.knowledge['diseases'][disease_name]:
                self.knowledge['diseases'][disease_name]['symptoms'] = {}
            
            # Update probability
            old_prob = self.knowledge['diseases'][disease_name]['symptoms'].get(symptom, 0)
            self.knowledge['diseases'][disease_name]['symptoms'][symptom] = new_probability
            
            # Rebuild semantic network
            self._build_semantic_network()
            
            # Log update
            self._log_update('update_probability', disease_name, {
                'symptom': symptom,
                'old_probability': old_prob,
                'new_probability': new_probability
            })
            
            # Save to file
            return self._save_knowledge()
            
        except Exception as e:
            print(f"Error updating symptom probability: {e}")
            return False
    
    def learn_from_case(self, symptoms: List[str], 
                       confirmed_disease: str,
                       learning_rate: float = 0.1) -> bool:
        """
        Learn from a confirmed case
        Updates symptom probabilities based on new evidence
        """
        if confirmed_disease not in self.knowledge.get('diseases', {}):
            print(f"Disease {confirmed_disease} not in knowledge base")
            return False
        
        disease_data = self.knowledge['diseases'][confirmed_disease]
        
        # Update probabilities for observed symptoms
        for symptom in symptoms:
            if symptom in self.knowledge.get('symptoms_list', []):
                current_prob = disease_data.get('symptoms', {}).get(symptom, 0.05)
                
                # Increase probability (Bayesian update)
                new_prob = current_prob + learning_rate * (1 - current_prob)
                new_prob = min(0.95, new_prob)  # Cap at 0.95
                
                self.update_symptom_probability(confirmed_disease, symptom, new_prob)
        
        # Slightly decrease probabilities for non-observed symptoms
        all_symptoms = set(self.knowledge.get('symptoms_list', []))
        non_observed = all_symptoms - set(symptoms)
        
        for symptom in non_observed:
            if symptom in disease_data.get('symptoms', {}):
                current_prob = disease_data['symptoms'][symptom]
                
                # Decrease probability slightly
                new_prob = current_prob - learning_rate * current_prob * 0.1
                new_prob = max(0.01, new_prob)  # Floor at 0.01
                
                self.update_symptom_probability(confirmed_disease, symptom, new_prob)
        
        print(f"✓ Knowledge base updated from confirmed case of {confirmed_disease}")
        return True
    
    def _log_update(self, update_type: str, entity: str, data: Dict) -> None:
        """Log knowledge base updates"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': update_type,
            'entity': entity,
            'data': data
        }
        
        self.update_history.append(log_entry)
        
        # Keep only last 100 updates in memory
        if len(self.update_history) > 100:
            self.update_history = self.update_history[-100:]
    
    def _save_knowledge(self) -> bool:
        """Save knowledge base to file"""
        try:
            with open(self.kb_path, 'w') as f:
                json.dump(self.knowledge, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving knowledge base: {e}")
            return False
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        diseases = self.knowledge.get('diseases', {})
        symptoms = self.knowledge.get('symptoms_list', [])
        
        stats = {
            'total_diseases': len(diseases),
            'total_symptoms': len(symptoms),
            'total_relationships': 0,
            'avg_symptoms_per_disease': 0,
            'most_common_symptoms': [],
            'severity_distribution': {}
        }
        
        # Count relationships
        symptom_counts = {}
        severity_counts = {}
        
        for disease_name, disease_data in diseases.items():
            disease_symptoms = disease_data.get('symptoms', {})
            stats['total_relationships'] += len(disease_symptoms)
            
            # Count symptom occurrences
            for symptom in disease_symptoms.keys():
                symptom_counts[symptom] = symptom_counts.get(symptom, 0) + 1
            
            # Count severity
            severity = disease_data.get('severity', 'unknown')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Calculate averages
        if len(diseases) > 0:
            stats['avg_symptoms_per_disease'] = stats['total_relationships'] / len(diseases)
        
        # Get most common symptoms
        sorted_symptoms = sorted(symptom_counts.items(), key=lambda x: x[1], reverse=True)
        stats['most_common_symptoms'] = [
            {'symptom': s, 'count': c} for s, c in sorted_symptoms[:10]
        ]
        
        stats['severity_distribution'] = severity_counts
        
        return stats
    
    def export_knowledge(self, format: str = 'json') -> str:
        """Export knowledge base in specified format"""
        if format == 'json':
            return json.dumps(self.knowledge, indent=2)
        elif format == 'summary':
            return self._generate_summary()
        else:
            return "Unsupported format"
    
    def _generate_summary(self) -> str:
        """Generate human-readable summary of knowledge base"""
        stats = self.get_statistics()
        
        summary = "="*60 + "\n"
        summary += "KNOWLEDGE BASE SUMMARY\n"
        summary += "="*60 + "\n\n"
        
        summary += f"Total Diseases: {stats['total_diseases']}\n"
        summary += f"Total Symptoms: {stats['total_symptoms']}\n"
        summary += f"Total Relationships: {stats['total_relationships']}\n"
        summary += f"Avg Symptoms per Disease: {stats['avg_symptoms_per_disease']:.1f}\n\n"
        
        summary += "Severity Distribution:\n"
        for severity, count in stats['severity_distribution'].items():
            summary += f"  {severity}: {count}\n"
        
        summary += "\nMost Common Symptoms:\n"
        for item in stats['most_common_symptoms'][:5]:
            summary += f"  {item['symptom']}: {item['count']} diseases\n"
        
        summary += "\n" + "="*60 + "\n"
        
        return summary


# Global knowledge base instance
kb = KnowledgeBase()
