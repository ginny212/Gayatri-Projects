import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os

class MumbaiRoommateDataProcessor:
    def __init__(self, data_path='mumbai_roommate_dataset.csv'):
        self.data_path = data_path
        self.data = None
        self.processed_data = None
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
        # Define feature categories
        self.categorical_features = [
            'bedtime', 'sleep_type', 'cleaning_freq', 'tidiness', 'living_env',
            'guests', 'intro_extro', 'social_activity', 'routine_pref', 'conflict_response',
            'sharing', 'study_room', 'study_noise', 'working_status', 'study_pref',
            'tv_movie', 'hobby', 'campus_activity', 'quality_1', 'quality_2', 'quality_3',
            'deal_breaker', 'stress_response', 'stress_preference', 'family_type',
            'past_roommate', 'past_exp', 'roommate_support', 'group_bonding',
            'support_response', 'empathy', 'disagreement_response', 'utility_split',
            'expense_attitude', 'food_freq', 'finance_pref', 'financial_status',
            'preferred_location', 'flexible_commute'
        ]
        
        self.numerical_features = [
            'rent_budget_encoded', 'max_rent_budget_encoded'
        ]
        
    def load_data(self):
        """Load the Mumbai roommate dataset"""
        try:
            self.data = pd.read_csv(self.data_path)
            print(f"Data loaded successfully. Shape: {self.data.shape}")
            return self.data
        except FileNotFoundError:
            print(f"Error: File {self.data_path} not found.")
            return None
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            return None
    
    def clean_data(self):
        """Clean and preprocess the data"""
        if self.data is None:
            print("No data loaded. Please load data first.")
            return None
        
        # Create a copy for processing
        df = self.data.copy()
        
        # Handle rent budget columns - convert to numerical values
        df['rent_budget_encoded'] = self._encode_rent_budget(df['rent_budget'])
        df['max_rent_budget_encoded'] = self._encode_rent_budget(df['max_rent_budget'])
        
        # Handle missing values
        for col in self.categorical_features:
            if col in df.columns:
                df[col] = df[col].fillna('Unknown')
        
        # Remove rows with too many missing values
        df = df.dropna(thresh=len(df.columns) * 0.7)
        
        self.processed_data = df
        print(f"Data cleaned. New shape: {df.shape}")
        return df
    
    def _encode_rent_budget(self, budget_series):
        """Convert rent budget strings to numerical values"""
        budget_mapping = {
            '< ₹5,000': 2500,
            '₹5,000–₹10,000': 7500,
            '₹10,000–₹15,000': 12500,
            '₹15,000–₹20,000': 17500,
            '₹20,000–₹30,000': 25000,
            '₹20,000+': 25000,
            '> ₹30,000': 35000
        }
        
        return budget_series.map(budget_mapping).fillna(15000)  # Default to median value
    
    def encode_categorical_features(self):
        """Encode categorical features using Label Encoding"""
        if self.processed_data is None:
            print("No processed data available. Please clean data first.")
            return None
        
        df = self.processed_data.copy()
        
        # Encode categorical features
        for feature in self.categorical_features:
            if feature in df.columns:
                le = LabelEncoder()
                df[feature + '_encoded'] = le.fit_transform(df[feature].astype(str))
                self.label_encoders[feature] = le
        
        self.processed_data = df
        print("Categorical features encoded successfully.")
        return df
    
    def create_compatibility_features(self):
        """Create features for compatibility scoring"""
        if self.processed_data is None:
            print("No processed data available.")
            return None
        
        df = self.processed_data.copy()
        
        # Create lifestyle compatibility score
        lifestyle_features = ['bedtime_encoded', 'sleep_type_encoded', 'cleaning_freq_encoded', 
                            'tidiness_encoded', 'living_env_encoded', 'guests_encoded']
        
        # Create personality compatibility score
        personality_features = ['intro_extro_encoded', 'social_activity_encoded', 'routine_pref_encoded',
                              'conflict_response_encoded', 'stress_response_encoded']
        
        # Create financial compatibility score
        financial_features = ['rent_budget_encoded', 'max_rent_budget_encoded', 'utility_split_encoded',
                            'expense_attitude_encoded', 'finance_pref_encoded']
        
        # Calculate composite scores
        for feature_group, group_name in [(lifestyle_features, 'lifestyle'),
                                        (personality_features, 'personality'),
                                        (financial_features, 'financial')]:
            available_features = [f for f in feature_group if f in df.columns]
            if available_features:
                df[f'{group_name}_score'] = df[available_features].mean(axis=1)
        
        # Create overall compatibility score
        score_features = [col for col in df.columns if col.endswith('_score')]
        if score_features:
            df['overall_compatibility'] = df[score_features].mean(axis=1)
        
        self.processed_data = df
        print("Compatibility features created successfully.")
        return df
    
    def prepare_features_for_modeling(self):
        """Prepare final feature set for machine learning"""
        if self.processed_data is None:
            print("No processed data available.")
            return None, None
        
        df = self.processed_data.copy()
        
        # Select features for modeling
        feature_columns = []
        
        # Add encoded categorical features
        for feature in self.categorical_features:
            encoded_feature = feature + '_encoded'
            if encoded_feature in df.columns:
                feature_columns.append(encoded_feature)
        
        # Add numerical features
        for feature in self.numerical_features:
            if feature in df.columns:
                feature_columns.append(feature)
        
        # Add compatibility scores
        score_features = [col for col in df.columns if col.endswith('_score')]
        feature_columns.extend(score_features)
        
        # Create feature matrix
        X = df[feature_columns].fillna(0)
        
        # Create target variable (for demonstration - in real scenario this would be based on successful matches)
        # Using overall compatibility as target for now
        if 'overall_compatibility' in df.columns:
            y = (df['overall_compatibility'] > df['overall_compatibility'].median()).astype(int)
        else:
            # Create synthetic target based on feature similarity
            y = np.random.choice([0, 1], size=len(df), p=[0.3, 0.7])
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        X_scaled = pd.DataFrame(X_scaled, columns=feature_columns, index=X.index)
        
        print(f"Features prepared. Shape: {X_scaled.shape}")
        return X_scaled, y
    
    def save_preprocessed_data(self, output_dir='processed_data'):
        """Save preprocessed data and encoders"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        if self.processed_data is not None:
            # Save processed data
            self.processed_data.to_csv(f'{output_dir}/processed_mumbai_data.csv', index=False)
            
            # Save encoders
            joblib.dump(self.label_encoders, f'{output_dir}/label_encoders.pkl')
            joblib.dump(self.scaler, f'{output_dir}/scaler.pkl')
            
            print(f"Preprocessed data saved to {output_dir}/")
        else:
            print("No processed data to save.")
    
    def get_data_summary(self):
        """Get summary statistics of the processed data"""
        if self.processed_data is None:
            print("No processed data available.")
            return None
        
        summary = {
            'total_records': len(self.processed_data),
            'total_features': len(self.processed_data.columns),
            'categorical_features': len(self.categorical_features),
            'numerical_features': len(self.numerical_features),
            'missing_values': self.processed_data.isnull().sum().sum()
        }
        
        return summary

def main():
    """Main function to run the data preprocessing pipeline"""
    processor = MumbaiRoommateDataProcessor()
    
    # Load data
    data = processor.load_data()
    if data is None:
        return
    
    # Clean data
    processor.clean_data()
    
    # Encode categorical features
    processor.encode_categorical_features()
    
    # Create compatibility features
    processor.create_compatibility_features()
    
    # Prepare features for modeling
    X, y = processor.prepare_features_for_modeling()
    
    # Save preprocessed data
    processor.save_preprocessed_data()
    
    # Print summary
    summary = processor.get_data_summary()
    print("\nData Processing Summary:")
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    print("\nData preprocessing completed successfully!")

if __name__ == "__main__":
    main()