"""
Basic tests for Mumbai Roommate Finder
"""

import pytest
import pandas as pd
import numpy as np
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_preprocessing import MumbaiRoommateDataProcessor

class TestBasicFunctionality:
    """Test basic functionality of the system"""
    
    def test_data_processor_initialization(self):
        """Test that data processor can be initialized"""
        processor = MumbaiRoommateDataProcessor()
        assert processor is not None
        assert hasattr(processor, 'categorical_features')
        assert hasattr(processor, 'numerical_features')
    
    def test_dataset_exists(self):
        """Test that the Mumbai dataset exists"""
        assert os.path.exists('mumbai_roommate_dataset.csv'), "Dataset file not found"
    
    def test_dataset_structure(self):
        """Test basic structure of the dataset"""
        if os.path.exists('mumbai_roommate_dataset.csv'):
            df = pd.read_csv('mumbai_roommate_dataset.csv')
            
            # Check that dataset is not empty
            assert len(df) > 0, "Dataset is empty"
            
            # Check for key columns
            expected_columns = ['bedtime', 'sleep_type', 'cleaning_freq', 'tidiness']
            for col in expected_columns:
                assert col in df.columns, f"Column {col} not found in dataset"
    
    def test_rent_budget_encoding(self):
        """Test rent budget encoding functionality"""
        processor = MumbaiRoommateDataProcessor()
        
        # Test budget mapping
        test_budgets = ['< ₹5,000', '₹10,000–₹15,000', '> ₹30,000']
        for budget in test_budgets:
            encoded = processor._encode_rent_budget(pd.Series([budget]))
            assert isinstance(encoded.iloc[0], (int, float, np.integer, np.floating)), f"Budget encoding failed for {budget}"
    
    def test_required_files_exist(self):
        """Test that all required files exist"""
        required_files = [
            'main.py',
            'app.py',
            'data_preprocessing.py',
            'model_training.py',
            'requirements.txt',
            'Dockerfile',
            'docker-compose.yml'
        ]
        
        for file in required_files:
            assert os.path.exists(file), f"Required file {file} not found"
    
    def test_directories_creation(self):
        """Test that necessary directories can be created"""
        test_dirs = ['test_processed_data', 'test_models']
        
        for directory in test_dirs:
            os.makedirs(directory, exist_ok=True)
            assert os.path.exists(directory), f"Failed to create directory {directory}"
            
            # Clean up
            os.rmdir(directory)

class TestDataProcessing:
    """Test data processing functionality"""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing"""
        return pd.DataFrame({
            'bedtime': ['10 PM – 12 AM', 'After 12 AM'],
            'sleep_type': ['Early riser', 'Night owl'],
            'cleaning_freq': ['Daily', 'Weekly'],
            'tidiness': ['Very tidy', 'Somewhat tidy'],
            'rent_budget': ['₹10,000–₹15,000', '₹15,000–₹20,000'],
            'max_rent_budget': ['₹15,000–₹20,000', '₹20,000–₹30,000']
        })
    
    def test_data_cleaning(self, sample_data):
        """Test data cleaning functionality"""
        processor = MumbaiRoommateDataProcessor()
        processor.data = sample_data
        
        cleaned_data = processor.clean_data()
        assert cleaned_data is not None
        assert 'rent_budget_encoded' in cleaned_data.columns
        assert 'max_rent_budget_encoded' in cleaned_data.columns

if __name__ == "__main__":
    pytest.main([__file__])