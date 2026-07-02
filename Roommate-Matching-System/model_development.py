
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
from transformers import BertModel, BertTokenizer
import torch
from sklearn.metrics.pairwise import cosine_similarity
from scipy.spatial.distance import cosine
from typing import NamedTuple

class CompatibilityResult(NamedTuple):
    structured_score: float
    text_score: float
    final_compatibility_score: float

class ModelDevelopment:
    def __init__(self):
        self.data = None
        self.model = None
        self.bert_model = None
        self.bert_tokenizer = None
        self.feature_importance = None
        self.categorical_features = ['gender', 'occupation', 'smoking', 'pets', 'noise_level', 
                                    'location', 'sleep_schedule', 'working_status']
        self.numerical_features = ['age', 'cleanliness', 'socializing', 'sentiment_score', 
                                  'extroversion_score', 'agreeableness_score', 'rent_budget']
        self.text_features = ['description', 'hobby']
        
    def load_bert_model(self):
        """
        Load pre-trained BERT model for text similarity
        """
        print("Loading BERT model...")
        self.bert_tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
        self.bert_model = BertModel.from_pretrained('bert-base-uncased')
        return self.bert_model
        
    def fine_tune_bert(self, texts, labels, epochs=3, learning_rate=2e-5):
        """
        Fine-tune BERT model on roommate compatibility text data
        
        Args:
            texts: List of text samples
            labels: Corresponding compatibility labels
            epochs: Number of training epochs
            learning_rate: Learning rate for fine-tuning
        """
        if self.bert_model is None:
            self.load_bert_model()
            
        print("Fine-tuning BERT model...")
        
        # Freeze most of the layers to prevent overfitting
        for param in self.bert_model.parameters():
            param.requires_grad = False
            
        # Only fine-tune the last 2 transformer layers
        for param in self.bert_model.encoder.layer[-2:].parameters():
            param.requires_grad = True
            
        # Set up optimizer with low learning rate
        optimizer = torch.optim.AdamW(
            [p for p in self.bert_model.parameters() if p.requires_grad],
            lr=learning_rate
        )
        
        # Simple training loop
        self.bert_model.train()
        for epoch in range(epochs):
            total_loss = 0
            for text, label in zip(texts, labels):
                # Tokenize
                inputs = self.bert_tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=128)
                
                # Forward pass
                outputs = self.bert_model(**inputs)
                
                # Simple loss calculation with matching tensor shapes
                # Get the CLS token embedding and reduce to a scalar
                cls_embedding = outputs.last_hidden_state[:, 0, :].mean()
                
                # Convert label to a scalar tensor (without brackets to avoid shape mismatch)
                label_tensor = torch.tensor(float(label))
                
                # Calculate loss with matching shapes
                loss = torch.nn.functional.mse_loss(cls_embedding, label_tensor)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
                
            print(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(texts):.4f}")
            
        self.bert_model.eval()
        return self.bert_model
        
    def load_data(self, data_path):
        """
        Load the preprocessed dataset
        
        Args:
            data_path: Path to the cleaned dataset
        """
        print(f"Loading data from {data_path}...")
        self.data = pd.read_csv(data_path)
        return self.data
    
    def get_bert_embeddings(self, text):
        """
        Get BERT embeddings for a given text
        
        Args:
            text: Input text to encode
        """
        if self.bert_model is None:
            self.load_bert_model()
            
        # Tokenize and encode the text
        inputs = self.bert_tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=128)
        
        # Get BERT embeddings
        with torch.inference_mode():
            outputs = self.bert_model(**inputs)
            embeddings = outputs.last_hidden_state[:, 0, :].numpy()  # Use [CLS] token embedding
            
        return embeddings[0]
    
    def calculate_text_similarity(self, text1, text2):
        """
        Calculate cosine similarity between two text embeddings
        
        Args:
            text1: First text
            text2: Second text
        """
        embedding1 = self.get_bert_embeddings(text1)
        embedding2 = self.get_bert_embeddings(text2)
        
        # Calculate cosine similarity
        similarity = 1 - cosine(embedding1, embedding2)
        return similarity
        
    def prepare_training_data(self):
        """
        Prepare the data for model training by creating features and target variables
        """
        if self.data is None:
            raise ValueError("No data loaded. Please load data first.")
        
        print("Preparing training data...")
        
        # For demonstration, we'll create a synthetic target variable
        # In a real scenario, this would be based on historical successful matches
        self.data['compatibility_score'] = np.random.uniform(0, 1, len(self.data))
        self.data['is_compatible'] = (self.data['compatibility_score'] > 0.7).astype(int)
        
        # Define features and target
        X = self.data[self.categorical_features + self.numerical_features]
        y = self.data['is_compatible']
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        return X_train, X_test, y_train, y_test
    
    def build_model(self, X_train, y_train):
        """
        Build and train the compatibility prediction model
        
        Args:
            X_train: Training features
            y_train: Training target
        """
        print("Building and training model...")
        
        # Create preprocessing steps for categorical and numerical features
        categorical_transformer = Pipeline(steps=[
            ('onehot', OneHotEncoder(handle_unknown='ignore'))
        ])
        
        numerical_transformer = Pipeline(steps=[
            ('scaler', StandardScaler())
        ])
        
        # Combine preprocessing steps
        preprocessor = ColumnTransformer(
            transformers=[
                ('cat', categorical_transformer, self.categorical_features),
                ('num', numerical_transformer, self.numerical_features)
            ])
        
        # Create the model pipeline
        self.model = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', RandomForestClassifier(random_state=42))
        ])
        
        # Define hyperparameters for tuning
        param_grid = {
            'classifier__n_estimators': [50, 100],
            'classifier__max_depth': [None, 10, 20]
        }
        
        # Perform grid search
        grid_search = GridSearchCV(self.model, param_grid, cv=3, scoring='f1')
        grid_search.fit(X_train, y_train)
        
        # Get the best model
        self.model = grid_search.best_estimator_
        print(f"Best parameters: {grid_search.best_params_}")
        
        return self.model
    
    def predict_compatibility(self, user1_data, user2_data):
        """
        Predict compatibility between two users using both structured data and text similarity
        
        Args:
            user1_data: Data for first user
            user2_data: Data for second user
        """
        if self.model is None:
            raise ValueError("No model trained. Please build model first.")
            
        # 1. Use Random Forest for structured data
        # Extract structured features
        structured_features = self.categorical_features + self.numerical_features
        user1_df = pd.DataFrame([user1_data[structured_features]])
        user2_df = pd.DataFrame([user2_data[structured_features]])
        
        # Predict probability of compatibility for each user
        prob1 = self.model.predict_proba(user1_df)[0, 1]
        prob2 = self.model.predict_proba(user2_df)[0, 1]
        
        # The compatibility score is the average of their predicted compatibilities
        structured_score = (prob1 + prob2) / 2
        
        # 2. Use BERT + Cosine Similarity for text data
        text_scores = []
        for feature in self.text_features:
            if feature in user1_data and feature in user2_data:
                similarity = self.calculate_text_similarity(user1_data[feature], user2_data[feature])
                text_scores.append(similarity)
        
        # Average text similarity scores
        text_score = np.mean(text_scores) if text_scores else 0.5
        
        # 3. Combine scores (simple weighted average - could be more sophisticated)
        final_score = 0.7 * structured_score + 0.3 * text_score
        
        return CompatibilityResult(
            structured_score=structured_score,
            text_score=text_score,
            final_compatibility_score=final_score
        )
        
    def evaluate_model(self, X_test, y_test):
        """
        Evaluate the trained model
        
        Args:
            X_test: Test features
            y_test: Test target
        """
        if self.model is None:
            raise ValueError("No model trained. Please build model first.")
        
        print("Evaluating model...")
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        y_prob = self.model.predict_proba(X_test)
        
        # Calculate overall metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        print(f"Overall Metrics:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1 Score: {f1:.4f}")
        
        # Calculate per-class metrics
        from sklearn.metrics import classification_report, confusion_matrix
        
        # Print detailed classification report
        print("\nDetailed Classification Report:")
        class_report = classification_report(y_test, y_pred, output_dict=True)
        print(classification_report(y_test, y_pred))
        
        # Create confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=['Not Compatible', 'Compatible'],
                    yticklabels=['Not Compatible', 'Compatible'])
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.title('Confusion Matrix')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png')
        
        # Extract feature importance
        if hasattr(self.model[-1], 'feature_importances_'):
            # Get feature names after one-hot encoding
            preprocessor = self.model.named_steps['preprocessor']
            cat_features = preprocessor.transformers_[0][1].named_steps['onehot'].get_feature_names_out(self.categorical_features)
            feature_names = list(cat_features) + self.numerical_features
            
            # Get feature importances
            importances = self.model[-1].feature_importances_
            self.feature_importance = pd.DataFrame({
                'feature': feature_names,
                'importance': importances
            }).sort_values('importance', ascending=False)
            
            # Plot feature importance
            plt.figure(figsize=(10, 6))
            sns.barplot(x='importance', y='feature', data=self.feature_importance.head(10))
            plt.title('Top 10 Feature Importance')
            plt.tight_layout()
            plt.savefig('feature_importance.png')
            
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'per_class_metrics': class_report,
            'feature_importance': self.feature_importance
        }
    
    def save_model(self, output_path="trained_model.joblib"):
        """
        Save the trained model to a file
        
        Args:
            output_path: Path to save the model
        """
        if self.model is None:
            raise ValueError("No model trained. Please build model first.")
        
        joblib.dump(self.model, output_path)
        print(f"Model saved to {output_path}")
        
        # Save feature weights if available
        if self.feature_importance is not None:
            self.feature_importance.to_csv('feature_weights.csv', index=False)
            print("Feature weights saved to feature_weights.csv")
        
        return output_path

if __name__ == "__main__":
    # Example usage
    model_dev = ModelDevelopment()
    
    # Load data
    model_dev.load_data("cleaned_dataset.csv")
    
    # Load BERT model for text similarity
    model_dev.load_bert_model()
    
    # Fine-tune BERT on roommate descriptions
    print("Fine-tuning BERT model on roommate descriptions...")
    # Extract text samples and compatibility labels
    text_samples = model_dev.data['description'].tolist()
    # For demonstration, we'll use a synthetic target
    compatibility_labels = (model_dev.data['age'] > 30).astype(int).tolist()
    
    # Fine-tune with lower learning rate and more epochs
    model_dev.fine_tune_bert(
        texts=text_samples[:50],  # Use subset for faster demonstration
        labels=compatibility_labels[:50],
        epochs=5,                 # Increased from default 3
        learning_rate=5e-6        # Lower learning rate (default was 2e-5)
    )
    
    # Prepare training data
    X_train, X_test, y_train, y_test = model_dev.prepare_training_data()
    
    # Build and train model
    model_dev.build_model(X_train, y_train)
    
    # Evaluate model with per-class metrics
    evaluation = model_dev.evaluate_model(X_test, y_test)

    


    
    # Example of compatibility prediction between two users
    print("Testing compatibility prediction with sample users...")
    user1 = model_dev.data.iloc[0]
    user2 = model_dev.data.iloc[1]
    compatibility = model_dev.predict_compatibility(user1, user2)
    print(f"Compatibility score: {compatibility.final_compatibility_score:.4f}")
    print(f"Structured data score: {compatibility.structured_score:.4f}")
    print(f"Text similarity score: {compatibility.text_score:.4f}")
    
    # Save model
    model_path = model_dev.save_model()
    
    print(f"Model development completed. Model saved to {model_path}")