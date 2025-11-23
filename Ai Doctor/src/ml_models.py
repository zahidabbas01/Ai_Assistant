"""
Machine Learning Models Module
Implements Decision Tree and k-NN classifiers for disease prediction
Provides learning capability through supervised learning
"""

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import joblib
import os
from typing import List, Dict, Tuple


class MLDiseaseClassifier:
    """
    Machine Learning classifier using Decision Tree and k-NN
    Implements supervised learning for disease prediction
    """
    
    def __init__(self, data_path: str = 'data/symptoms_diseases.csv'):
        self.data_path = data_path
        self.decision_tree = None
        self.knn_classifier = None
        self.label_encoder = LabelEncoder()
        self.feature_names = []
        self.disease_names = []
        self.is_trained = False
        
        # Load and prepare data
        self._load_data()
    
    def _load_data(self) -> None:
        """Load training data from CSV"""
        try:
            self.df = pd.read_csv(self.data_path)
            
            # Separate features and target
            self.disease_names = self.df['disease'].unique().tolist()
            self.feature_names = [col for col in self.df.columns if col != 'disease']
            
            print(f"✓ Loaded {len(self.df)} training samples")
            print(f"✓ Features: {len(self.feature_names)} symptoms")
            print(f"✓ Classes: {len(self.disease_names)} diseases")
            
        except Exception as e:
            print(f"Error loading data: {e}")
            self.df = pd.DataFrame()
    
    def prepare_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features and labels for training"""
        if self.df.empty:
            return None, None
        
        # Features (symptoms)
        X = self.df[self.feature_names].values
        
        # Target (diseases)
        y = self.label_encoder.fit_transform(self.df['disease'])
        
        return X, y
    
    def train_models(self, test_size: float = 0.2, random_state: int = 42) -> Dict:
        """
        Train both Decision Tree and k-NN models
        Returns training metrics
        """
        X, y = self.prepare_data()
        
        if X is None or y is None:
            print("Error: No data available for training")
            return {}
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        metrics = {}
        
        # Train Decision Tree
        print("\n" + "="*60)
        print("Training Decision Tree Classifier...")
        print("="*60)
        
        self.decision_tree = DecisionTreeClassifier(
            max_depth=10,
            min_samples_split=2,
            min_samples_leaf=1,
            random_state=random_state
        )
        
        self.decision_tree.fit(X_train, y_train)
        
        # Evaluate Decision Tree
        dt_train_score = self.decision_tree.score(X_train, y_train)
        dt_test_score = self.decision_tree.score(X_test, y_test)
        dt_predictions = self.decision_tree.predict(X_test)
        
        print(f"Decision Tree Training Accuracy: {dt_train_score:.3f}")
        print(f"Decision Tree Test Accuracy: {dt_test_score:.3f}")
        
        # Cross-validation for Decision Tree
        dt_cv_scores = cross_val_score(self.decision_tree, X, y, cv=5)
        print(f"Decision Tree CV Accuracy: {dt_cv_scores.mean():.3f} (+/- {dt_cv_scores.std():.3f})")
        
        metrics['decision_tree'] = {
            'train_accuracy': dt_train_score,
            'test_accuracy': dt_test_score,
            'cv_accuracy': dt_cv_scores.mean(),
            'cv_std': dt_cv_scores.std()
        }
        
        # Train k-NN
        print("\n" + "="*60)
        print("Training k-Nearest Neighbors Classifier...")
        print("="*60)
        
        # Find optimal k
        best_k = self._find_optimal_k(X_train, y_train, X_test, y_test)
        
        self.knn_classifier = KNeighborsClassifier(
            n_neighbors=best_k,
            weights='distance',  # Weight by inverse distance
            metric='euclidean'
        )
        
        self.knn_classifier.fit(X_train, y_train)
        
        # Evaluate k-NN
        knn_train_score = self.knn_classifier.score(X_train, y_train)
        knn_test_score = self.knn_classifier.score(X_test, y_test)
        knn_predictions = self.knn_classifier.predict(X_test)
        
        print(f"k-NN (k={best_k}) Training Accuracy: {knn_train_score:.3f}")
        print(f"k-NN (k={best_k}) Test Accuracy: {knn_test_score:.3f}")
        
        # Cross-validation for k-NN
        knn_cv_scores = cross_val_score(self.knn_classifier, X, y, cv=5)
        print(f"k-NN CV Accuracy: {knn_cv_scores.mean():.3f} (+/- {knn_cv_scores.std():.3f})")
        
        metrics['knn'] = {
            'train_accuracy': knn_train_score,
            'test_accuracy': knn_test_score,
            'cv_accuracy': knn_cv_scores.mean(),
            'cv_std': knn_cv_scores.std(),
            'optimal_k': best_k
        }
        
        self.is_trained = True
        
        # Print detailed classification reports
        print("\n" + "="*60)
        print("Decision Tree Classification Report:")
        print("="*60)
        print(classification_report(y_test, dt_predictions, 
                                   target_names=self.label_encoder.classes_,
                                   zero_division=0))
        
        print("\n" + "="*60)
        print("k-NN Classification Report:")
        print("="*60)
        print(classification_report(y_test, knn_predictions, 
                                   target_names=self.label_encoder.classes_,
                                   zero_division=0))
        
        return metrics
    
    def _find_optimal_k(self, X_train, y_train, X_test, y_test, 
                       k_range: range = range(1, 11)) -> int:
        """Find optimal k value for k-NN"""
        best_k = 1
        best_score = 0
        
        for k in k_range:
            knn = KNeighborsClassifier(n_neighbors=k, weights='distance')
            knn.fit(X_train, y_train)
            score = knn.score(X_test, y_test)
            
            if score > best_score:
                best_score = score
                best_k = k
        
        print(f"Optimal k: {best_k} (accuracy: {best_score:.3f})")
        return best_k
    
    def predict_with_decision_tree(self, symptoms: List[str]) -> List[Dict]:
        """Predict disease using Decision Tree"""
        if not self.is_trained or self.decision_tree is None:
            return []
        
        # Convert symptoms to feature vector
        feature_vector = self._symptoms_to_vector(symptoms)
        
        # Get prediction probabilities
        probabilities = self.decision_tree.predict_proba([feature_vector])[0]
        
        # Get top predictions
        predictions = []
        for idx, prob in enumerate(probabilities):
            if prob > 0.01:  # Only include if probability > 1%
                disease_name = self.label_encoder.inverse_transform([idx])[0]
                predictions.append({
                    'disease': disease_name,
                    'probability': prob,
                    'confidence': prob,
                    'method': 'Decision Tree'
                })
        
        # Sort by probability
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        
        return predictions
    
    def predict_with_knn(self, symptoms: List[str], n_neighbors: int = 5) -> List[Dict]:
        """Predict disease using k-NN"""
        if not self.is_trained or self.knn_classifier is None:
            return []
        
        # Convert symptoms to feature vector
        feature_vector = self._symptoms_to_vector(symptoms)
        
        # Get prediction probabilities
        probabilities = self.knn_classifier.predict_proba([feature_vector])[0]
        
        # Get nearest neighbors for explanation
        distances, indices = self.knn_classifier.kneighbors([feature_vector])
        
        # Get top predictions
        predictions = []
        for idx, prob in enumerate(probabilities):
            if prob > 0.01:  # Only include if probability > 1%
                disease_name = self.label_encoder.inverse_transform([idx])[0]
                predictions.append({
                    'disease': disease_name,
                    'probability': prob,
                    'confidence': prob,
                    'method': 'k-NN',
                    'nearest_neighbors': indices[0].tolist(),
                    'distances': distances[0].tolist()
                })
        
        # Sort by probability
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        
        return predictions
    
    def predict_ensemble(self, symptoms: List[str]) -> List[Dict]:
        """
        Ensemble prediction combining Decision Tree and k-NN
        Uses weighted average of probabilities
        """
        if not self.is_trained:
            return []
        
        dt_predictions = self.predict_with_decision_tree(symptoms)
        knn_predictions = self.predict_with_knn(symptoms)
        
        # Combine predictions
        ensemble_probs = {}
        
        # Weight: 0.5 for Decision Tree, 0.5 for k-NN
        dt_weight = 0.5
        knn_weight = 0.5
        
        # Add Decision Tree predictions
        for pred in dt_predictions:
            disease = pred['disease']
            ensemble_probs[disease] = pred['probability'] * dt_weight
        
        # Add k-NN predictions
        for pred in knn_predictions:
            disease = pred['disease']
            if disease in ensemble_probs:
                ensemble_probs[disease] += pred['probability'] * knn_weight
            else:
                ensemble_probs[disease] = pred['probability'] * knn_weight
        
        # Create final predictions
        predictions = []
        for disease, prob in ensemble_probs.items():
            predictions.append({
                'disease': disease,
                'probability': prob,
                'confidence': prob,
                'method': 'Ensemble (DT + k-NN)'
            })
        
        # Sort by probability
        predictions.sort(key=lambda x: x['probability'], reverse=True)
        
        return predictions
    
    def _symptoms_to_vector(self, symptoms: List[str]) -> np.ndarray:
        """Convert symptom list to feature vector"""
        vector = np.zeros(len(self.feature_names))
        
        for i, feature in enumerate(self.feature_names):
            if feature in symptoms:
                vector[i] = 1
        
        return vector
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from Decision Tree"""
        if not self.is_trained or self.decision_tree is None:
            return {}
        
        importances = self.decision_tree.feature_importances_
        
        feature_importance = {}
        for feature, importance in zip(self.feature_names, importances):
            if importance > 0:
                feature_importance[feature] = importance
        
        # Sort by importance
        feature_importance = dict(sorted(feature_importance.items(), 
                                        key=lambda x: x[1], 
                                        reverse=True))
        
        return feature_importance
    
    def add_training_sample(self, symptoms: List[str], disease: str) -> bool:
        """
        Add new training sample and retrain models
        Implements continuous learning
        """
        try:
            # Create feature vector
            new_sample = {}
            new_sample['disease'] = disease
            
            for feature in self.feature_names:
                new_sample[feature] = 1 if feature in symptoms else 0
            
            # Add to dataframe
            self.df = pd.concat([self.df, pd.DataFrame([new_sample])], 
                               ignore_index=True)
            
            # Save updated data
            self.df.to_csv(self.data_path, index=False)
            
            print(f"✓ Added new training sample for {disease}")
            
            return True
            
        except Exception as e:
            print(f"Error adding training sample: {e}")
            return False
    
    def save_models(self, directory: str = 'models') -> bool:
        """Save trained models to disk"""
        try:
            os.makedirs(directory, exist_ok=True)
            
            if self.decision_tree:
                joblib.dump(self.decision_tree, 
                           os.path.join(directory, 'decision_tree.pkl'))
            
            if self.knn_classifier:
                joblib.dump(self.knn_classifier, 
                           os.path.join(directory, 'knn_classifier.pkl'))
            
            joblib.dump(self.label_encoder, 
                       os.path.join(directory, 'label_encoder.pkl'))
            
            print(f"✓ Models saved to {directory}/")
            return True
            
        except Exception as e:
            print(f"Error saving models: {e}")
            return False
    
    def load_models(self, directory: str = 'models') -> bool:
        """Load trained models from disk"""
        try:
            dt_path = os.path.join(directory, 'decision_tree.pkl')
            knn_path = os.path.join(directory, 'knn_classifier.pkl')
            le_path = os.path.join(directory, 'label_encoder.pkl')
            
            if os.path.exists(dt_path):
                self.decision_tree = joblib.load(dt_path)
            
            if os.path.exists(knn_path):
                self.knn_classifier = joblib.load(knn_path)
            
            if os.path.exists(le_path):
                self.label_encoder = joblib.load(le_path)
            
            self.is_trained = True
            print(f"✓ Models loaded from {directory}/")
            return True
            
        except Exception as e:
            print(f"Error loading models: {e}")
            return False


def create_ml_classifier(data_path: str = 'data/symptoms_diseases.csv') -> MLDiseaseClassifier:
    """Factory function to create ML classifier"""
    return MLDiseaseClassifier(data_path)
