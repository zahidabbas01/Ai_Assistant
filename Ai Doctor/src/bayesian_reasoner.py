"""
Bayesian Reasoning Module - Probabilistic inference for disease prediction
Implements Bayesian Networks for reasoning under uncertainty
"""

import numpy as np
from typing import Dict, List, Tuple
from collections import defaultdict
import json


class BayesianReasoner:
    """
    Bayesian Network for disease diagnosis
    Uses conditional probabilities to reason under uncertainty
    """
    
    def __init__(self, knowledge_base: Dict):
        self.knowledge_base = knowledge_base
        self.diseases = knowledge_base.get('diseases', {})
        self.symptoms_list = knowledge_base.get('symptoms_list', [])
        
        # Prior probabilities (base rates of diseases)
        self.prior_probabilities = self._calculate_priors()
        
        # Conditional probabilities P(Symptom|Disease)
        self.conditional_probs = self._extract_conditional_probabilities()
    
    def _calculate_priors(self) -> Dict[str, float]:
        """
        Calculate prior probabilities for each disease
        In real system, this would be based on epidemiological data
        For now, using uniform distribution with slight adjustments
        """
        priors = {}
        num_diseases = len(self.diseases)
        
        # Base prior (uniform distribution)
        base_prior = 1.0 / num_diseases
        
        # Adjust based on severity (more severe = less common)
        severity_weights = {
            'mild': 1.5,
            'moderate': 1.0,
            'moderate to severe': 0.7,
            'severe': 0.5
        }
        
        total_weight = 0
        disease_weights = {}
        
        for disease_name, disease_data in self.diseases.items():
            severity = disease_data.get('severity', 'moderate')
            weight = severity_weights.get(severity, 1.0)
            disease_weights[disease_name] = weight
            total_weight += weight
        
        # Normalize to sum to 1
        for disease_name, weight in disease_weights.items():
            priors[disease_name] = weight / total_weight
        
        return priors
    
    def _extract_conditional_probabilities(self) -> Dict[str, Dict[str, float]]:
        """
        Extract P(Symptom|Disease) from knowledge base
        """
        conditional_probs = {}
        
        for disease_name, disease_data in self.diseases.items():
            conditional_probs[disease_name] = {}
            symptoms = disease_data.get('symptoms', {})
            
            for symptom in self.symptoms_list:
                # If symptom is listed for disease, use that probability
                # Otherwise, use a small baseline probability (false positive rate)
                conditional_probs[disease_name][symptom] = symptoms.get(symptom, 0.05)
        
        return conditional_probs
    
    def calculate_posterior(self, observed_symptoms: List[str]) -> Dict[str, float]:
        """
        Calculate posterior probabilities P(Disease|Symptoms) using Bayes' Theorem
        
        Bayes' Theorem: P(D|S) = P(S|D) * P(D) / P(S)
        
        Where:
        - P(D|S) = Probability of disease given symptoms (posterior)
        - P(S|D) = Probability of symptoms given disease (likelihood)
        - P(D) = Prior probability of disease
        - P(S) = Probability of symptoms (evidence)
        """
        posteriors = {}
        
        # Calculate likelihood * prior for each disease
        for disease_name in self.diseases.keys():
            # Start with prior probability
            posterior = self.prior_probabilities[disease_name]
            
            # Multiply by likelihood of each observed symptom
            for symptom in observed_symptoms:
                if symptom in self.symptoms_list:
                    # P(Symptom|Disease)
                    likelihood = self.conditional_probs[disease_name][symptom]
                    posterior *= likelihood
            
            # Also consider symptoms NOT observed (absence of evidence)
            for symptom in self.symptoms_list:
                if symptom not in observed_symptoms:
                    # P(NOT Symptom|Disease) = 1 - P(Symptom|Disease)
                    prob_not_symptom = 1 - self.conditional_probs[disease_name][symptom]
                    posterior *= prob_not_symptom
            
            posteriors[disease_name] = posterior
        
        # Normalize posteriors to sum to 1
        total_prob = sum(posteriors.values())
        
        if total_prob > 0:
            posteriors = {disease: prob / total_prob 
                         for disease, prob in posteriors.items()}
        
        return posteriors
    
    def predict_diseases(self, symptoms: List[str], top_n: int = 5) -> List[Dict]:
        """
        Predict most likely diseases given symptoms
        Returns top N diseases with their probabilities
        """
        # Calculate posterior probabilities
        posteriors = self.calculate_posterior(symptoms)
        
        # Sort by probability (descending)
        sorted_diseases = sorted(posteriors.items(), 
                                key=lambda x: x[1], 
                                reverse=True)
        
        # Get top N predictions
        predictions = []
        for disease_name, probability in sorted_diseases[:top_n]:
            disease_data = self.diseases[disease_name]
            
            predictions.append({
                'disease': disease_name,
                'probability': probability,
                'confidence': probability,
                'severity': disease_data.get('severity', 'unknown'),
                'description': disease_data.get('description', ''),
                'duration': disease_data.get('duration', ''),
                'common_causes': disease_data.get('common_causes', [])
            })
        
        return predictions
    
    def calculate_symptom_importance(self, symptom: str, 
                                    observed_symptoms: List[str]) -> float:
        """
        Calculate how important a symptom is for the current diagnosis
        Uses information gain concept
        """
        # Calculate posteriors with and without the symptom
        with_symptom = self.calculate_posterior(observed_symptoms)
        without_symptom = self.calculate_posterior(
            [s for s in observed_symptoms if s != symptom]
        )
        
        # Calculate KL divergence (information gain)
        importance = 0
        for disease in self.diseases.keys():
            p1 = with_symptom.get(disease, 0)
            p2 = without_symptom.get(disease, 0)
            
            if p1 > 0 and p2 > 0:
                importance += p1 * np.log(p1 / p2)
        
        return importance
    
    def explain_reasoning(self, disease_name: str, 
                         observed_symptoms: List[str]) -> Dict:
        """
        Explain why a particular disease was predicted
        Provides transparency in AI decision-making
        """
        if disease_name not in self.diseases:
            return {}
        
        disease_data = self.diseases[disease_name]
        disease_symptoms = disease_data.get('symptoms', {})
        
        # Matching symptoms
        matching_symptoms = []
        for symptom in observed_symptoms:
            if symptom in disease_symptoms:
                prob = disease_symptoms[symptom]
                matching_symptoms.append({
                    'symptom': symptom,
                    'probability': prob,
                    'match': 'strong' if prob > 0.7 else 'moderate' if prob > 0.4 else 'weak'
                })
        
        # Missing key symptoms
        missing_symptoms = []
        for symptom, prob in disease_symptoms.items():
            if symptom not in observed_symptoms and prob > 0.6:
                missing_symptoms.append({
                    'symptom': symptom,
                    'probability': prob
                })
        
        # Calculate confidence factors
        prior = self.prior_probabilities[disease_name]
        posterior = self.calculate_posterior(observed_symptoms)[disease_name]
        
        explanation = {
            'disease': disease_name,
            'prior_probability': prior,
            'posterior_probability': posterior,
            'confidence_increase': posterior / prior if prior > 0 else 0,
            'matching_symptoms': matching_symptoms,
            'missing_key_symptoms': missing_symptoms,
            'reasoning': self._generate_reasoning_text(
                disease_name, matching_symptoms, missing_symptoms, posterior
            )
        }
        
        return explanation
    
    def _generate_reasoning_text(self, disease_name: str, 
                                matching_symptoms: List[Dict],
                                missing_symptoms: List[Dict],
                                probability: float) -> str:
        """Generate human-readable reasoning explanation"""
        text = f"Reasoning for {disease_name}:\n\n"
        
        # Confidence level
        if probability > 0.7:
            text += "HIGH CONFIDENCE: "
        elif probability > 0.4:
            text += "MODERATE CONFIDENCE: "
        else:
            text += "LOW CONFIDENCE: "
        
        # Matching symptoms
        if matching_symptoms:
            text += f"Your symptoms match {len(matching_symptoms)} key indicators:\n"
            for item in matching_symptoms[:3]:  # Top 3
                symptom = item['symptom'].replace('_', ' ')
                match = item['match']
                text += f"  • {symptom} ({match} match)\n"
        
        # Missing symptoms
        if missing_symptoms:
            text += f"\nHowever, you don't report these common symptoms:\n"
            for item in missing_symptoms[:2]:  # Top 2
                symptom = item['symptom'].replace('_', ' ')
                text += f"  • {symptom}\n"
        
        text += f"\nOverall probability: {probability*100:.1f}%"
        
        return text
    
    def update_probabilities(self, disease: str, symptoms: List[str], 
                           outcome: bool) -> None:
        """
        Update conditional probabilities based on new evidence
        Implements learning capability
        """
        if disease not in self.diseases:
            return
        
        # Learning rate
        alpha = 0.1
        
        # Update conditional probabilities
        for symptom in symptoms:
            if symptom in self.symptoms_list:
                current_prob = self.conditional_probs[disease][symptom]
                
                if outcome:  # Correct diagnosis
                    # Increase probability slightly
                    new_prob = current_prob + alpha * (1 - current_prob)
                else:  # Incorrect diagnosis
                    # Decrease probability slightly
                    new_prob = current_prob - alpha * current_prob
                
                # Ensure probability stays in valid range
                self.conditional_probs[disease][symptom] = max(0.01, min(0.99, new_prob))
    
    def get_differential_diagnosis(self, symptoms: List[str], 
                                   threshold: float = 0.05) -> List[Dict]:
        """
        Get differential diagnosis - all diseases above probability threshold
        Important for medical decision-making
        """
        posteriors = self.calculate_posterior(symptoms)
        
        differential = []
        for disease_name, probability in posteriors.items():
            if probability >= threshold:
                disease_data = self.diseases[disease_name]
                differential.append({
                    'disease': disease_name,
                    'probability': probability,
                    'severity': disease_data.get('severity', 'unknown'),
                    'description': disease_data.get('description', '')
                })
        
        # Sort by probability
        differential.sort(key=lambda x: x['probability'], reverse=True)
        
        return differential
    
    def calculate_uncertainty(self, symptoms: List[str]) -> float:
        """
        Calculate uncertainty in diagnosis using entropy
        High entropy = high uncertainty
        """
        posteriors = self.calculate_posterior(symptoms)
        
        # Calculate Shannon entropy
        entropy = 0
        for prob in posteriors.values():
            if prob > 0:
                entropy -= prob * np.log2(prob)
        
        # Normalize to 0-1 range
        max_entropy = np.log2(len(self.diseases))
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
        
        return normalized_entropy


def create_bayesian_reasoner(knowledge_base_path: str = None) -> BayesianReasoner:
    """Factory function to create Bayesian reasoner"""
    if knowledge_base_path is None:
        knowledge_base_path = 'data/knowledge_base.json'
    
    try:
        with open(knowledge_base_path, 'r') as f:
            knowledge_base = json.load(f)
        return BayesianReasoner(knowledge_base)
    except Exception as e:
        print(f"Error loading knowledge base: {e}")
        return None
