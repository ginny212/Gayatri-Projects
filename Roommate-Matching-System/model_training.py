import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
from data_preprocessing import MumbaiRoommateDataProcessor

class RoommateCompatibilityModel:
    def __init__(self):
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.feature_importance = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def load_processed_data(self, data_processor=None):
        """Load processed data from the data processor"""
        if data_processor is None:
            # Initialize processor and load data
            processor = MumbaiRoommateDataProcessor()
            processor.load_data()
            processor.clean_data()
            processor.encode_categorical_features()
            processor.create_compatibility_features()
            X, y = processor.prepare_features_for_modeling()
        else:
            X, y = data_processor.prepare_features_for_modeling()
        
        if X is None or y is None:
            print("Error: Could not load processed data")
            return False
        
        # Split the data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"Training set size: {self.X_train.shape}")
        print(f"Test set size: {self.X_test.shape}")
        return True
    
    def initialize_models(self):
        """Initialize different machine learning models"""
        self.models = {
            'Random Forest': RandomForestClassifier(random_state=42),
            'Gradient Boosting': GradientBoostingClassifier(random_state=42),
            'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
            'SVM': SVC(random_state=42, probability=True)
        }
        print("Models initialized successfully.")
    
    def train_models(self):
        """Train all models and compare performance"""
        if self.X_train is None:
            print("Error: No training data available. Please load data first.")
            return
        
        results = {}
        
        for name, model in self.models.items():
            print(f"\nTraining {name}...")
            
            # Train the model
            model.fit(self.X_train, self.y_train)
            
            # Make predictions
            y_pred = model.predict(self.X_test)
            y_pred_proba = model.predict_proba(self.X_test)[:, 1] if hasattr(model, 'predict_proba') else None
            
            # Calculate metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            precision = precision_score(self.y_test, y_pred)
            recall = recall_score(self.y_test, y_pred)
            f1 = f1_score(self.y_test, y_pred)
            
            # Cross-validation score
            cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=5)
            
            results[name] = {
                'model': model,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'cv_mean': cv_scores.mean(),
                'cv_std': cv_scores.std(),
                'predictions': y_pred,
                'probabilities': y_pred_proba
            }
            
            print(f"{name} - Accuracy: {accuracy:.4f}, F1: {f1:.4f}, CV: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Find best model based on F1 score
        best_model_name = max(results.keys(), key=lambda x: results[x]['f1_score'])
        self.best_model = results[best_model_name]['model']
        self.best_model_name = best_model_name
        
        print(f"\nBest model: {best_model_name}")
        return results
    
    def hyperparameter_tuning(self):
        """Perform hyperparameter tuning for the best model"""
        if self.best_model is None:
            print("Error: No best model found. Please train models first.")
            return
        
        print(f"\nPerforming hyperparameter tuning for {self.best_model_name}...")
        
        # Define parameter grids for different models
        param_grids = {
            'Random Forest': {
                'n_estimators': [50, 100, 200],
                'max_depth': [None, 10, 20, 30],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            },
            'Gradient Boosting': {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.1, 0.2],
                'max_depth': [3, 5, 7],
                'min_samples_split': [2, 5, 10]
            },
            'Logistic Regression': {
                'C': [0.1, 1, 10, 100],
                'penalty': ['l1', 'l2'],
                'solver': ['liblinear', 'saga']
            },
            'SVM': {
                'C': [0.1, 1, 10],
                'kernel': ['rbf', 'linear'],
                'gamma': ['scale', 'auto']
            }
        }
        
        if self.best_model_name in param_grids:
            param_grid = param_grids[self.best_model_name]
            
            # Perform grid search
            grid_search = GridSearchCV(
                self.best_model, param_grid, cv=5, scoring='f1', n_jobs=-1, verbose=1
            )
            grid_search.fit(self.X_train, self.y_train)
            
            # Update best model
            self.best_model = grid_search.best_estimator_
            
            print(f"Best parameters: {grid_search.best_params_}")
            print(f"Best cross-validation score: {grid_search.best_score_:.4f}")
            
            return grid_search.best_params_
        else:
            print(f"No parameter grid defined for {self.best_model_name}")
            return None
    
    def evaluate_model(self):
        """Evaluate the best model with detailed metrics"""
        if self.best_model is None:
            print("Error: No best model found. Please train models first.")
            return
        
        # Make predictions
        y_pred = self.best_model.predict(self.X_test)
        y_pred_proba = self.best_model.predict_proba(self.X_test)[:, 1]
        
        # Calculate metrics
        accuracy = accuracy_score(self.y_test, y_pred)
        precision = precision_score(self.y_test, y_pred)
        recall = recall_score(self.y_test, y_pred)
        f1 = f1_score(self.y_test, y_pred)
        auc = roc_auc_score(self.y_test, y_pred_proba)
        
        print(f"\n{self.best_model_name} Model Evaluation:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1-Score: {f1:.4f}")
        print(f"AUC-ROC: {auc:.4f}")
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(self.y_test, y_pred))
        
        # Confusion matrix
        cm = confusion_matrix(self.y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title(f'Confusion Matrix - {self.best_model_name}')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # ROC curve
        fpr, tpr, _ = roc_curve(self.y_test, y_pred_proba)
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {auc:.2f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title(f'ROC Curve - {self.best_model_name}')
        plt.legend(loc="lower right")
        plt.savefig('roc_curve.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'auc_roc': auc
        }
    
    def analyze_feature_importance(self):
        """Analyze feature importance for the best model"""
        if self.best_model is None:
            print("Error: No best model found. Please train models first.")
            return
        
        # Get feature importance (if available)
        if hasattr(self.best_model, 'feature_importances_'):
            importance = self.best_model.feature_importances_
            feature_names = self.X_train.columns
            
            # Create feature importance dataframe
            feature_importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': importance
            }).sort_values('importance', ascending=False)
            
            self.feature_importance = feature_importance_df
            
            # Plot feature importance
            plt.figure(figsize=(10, 8))
            top_features = feature_importance_df.head(20)
            sns.barplot(data=top_features, y='feature', x='importance')
            plt.title(f'Top 20 Feature Importance - {self.best_model_name}')
            plt.xlabel('Importance')
            plt.tight_layout()
            plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
            plt.show()
            
            print("Top 10 Most Important Features:")
            print(feature_importance_df.head(10))
            
            return feature_importance_df
        else:
            print(f"Feature importance not available for {self.best_model_name}")
            return None
    
    def predict_compatibility(self, user_features):
        """Predict compatibility for new user data"""
        if self.best_model is None:
            print("Error: No trained model available.")
            return None
        
        # Make prediction
        compatibility_score = self.best_model.predict_proba(user_features.reshape(1, -1))[0, 1]
        prediction = self.best_model.predict(user_features.reshape(1, -1))[0]
        
        return {
            'compatibility_score': compatibility_score,
            'is_compatible': bool(prediction),
            'confidence': max(self.best_model.predict_proba(user_features.reshape(1, -1))[0])
        }
    
    def save_model(self, model_dir='models'):
        """Save the trained model and related objects"""
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
        
        if self.best_model is not None:
            # Save the best model
            joblib.dump(self.best_model, f'{model_dir}/best_model.pkl')
            
            # Save feature importance
            if self.feature_importance is not None:
                self.feature_importance.to_csv(f'{model_dir}/feature_importance.csv', index=False)
            
            # Save model metadata
            metadata = {
                'model_name': self.best_model_name,
                'feature_count': len(self.X_train.columns),
                'training_samples': len(self.X_train)
            }
            
            pd.DataFrame([metadata]).to_csv(f'{model_dir}/model_metadata.csv', index=False)
            
            # Save feature columns in their exact training order
            import json
            with open(f'{model_dir}/feature_columns.json', 'w') as f:
                json.dump(list(self.X_train.columns), f)
            
            print(f"Model saved to {model_dir}/")
        else:
            print("No trained model to save.")



def main():
    """Main function to run the model training pipeline"""
    # Initialize model trainer
    trainer = RoommateCompatibilityModel()
    
    # Load processed data
    if not trainer.load_processed_data():
        return
    
    # Initialize models
    trainer.initialize_models()
    
    # Train models
    results = trainer.train_models()
    
    # Perform hyperparameter tuning
    trainer.hyperparameter_tuning()
    
    # Evaluate the best model
    evaluation_metrics = trainer.evaluate_model()
    
    # Analyze feature importance
    trainer.analyze_feature_importance()
    
    # Save the model
    trainer.save_model()
    
    print("\nModel training completed successfully!")

if __name__ == "__main__":
    main()