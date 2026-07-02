#!/usr/bin/env python3
"""
Mumbai Roommate Finder - Main Application
AI-powered roommate matching system for Mumbai residents

Author: Gayatri Kamdar
Institution: HSNC University
"""

import os
import sys
import argparse
import logging
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_preprocessing import MumbaiRoommateDataProcessor
from model_training import RoommateCompatibilityModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mumbai_roommate_finder.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class MumbaiRoommateFinder:
    """
    Main class for the Mumbai Roommate Finder application
    """
    
    def __init__(self):
        self.data_processor = None
        self.model_trainer = None
        self.setup_directories()
    
    def setup_directories(self):
        """Create necessary directories for the application"""
        directories = [
            'processed_data',
            'models',
            'logs',
            'static',
            'templates'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
        
        logger.info("Application directories created successfully")
    
    def run_data_preprocessing(self, data_path='mumbai_roommate_dataset.csv'):
        """
        Run the data preprocessing pipeline
        
        Args:
            data_path: Path to the raw dataset
        """
        logger.info("Starting data preprocessing pipeline...")
        
        try:
            # Initialize data processor
            self.data_processor = MumbaiRoommateDataProcessor(data_path)
            
            # Load and process data
            if self.data_processor.load_data() is None:
                logger.error("Failed to load data")
                return False
            
            # Clean data
            self.data_processor.clean_data()
            
            # Encode categorical features
            self.data_processor.encode_categorical_features()
            
            # Create compatibility features
            self.data_processor.create_compatibility_features()
            
            # Save processed data
            self.data_processor.save_preprocessed_data()
            
            # Print summary
            summary = self.data_processor.get_data_summary()
            logger.info(f"Data preprocessing completed: {summary}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error in data preprocessing: {str(e)}")
            return False
    
    def run_model_training(self):
        """
        Run the model training pipeline
        """
        logger.info("Starting model training pipeline...")
        
        try:
            # Initialize model trainer
            self.model_trainer = RoommateCompatibilityModel()
            
            # Load processed data
            if not self.model_trainer.load_processed_data(self.data_processor):
                logger.error("Failed to load processed data for training")
                return False
            
            # Initialize models
            self.model_trainer.initialize_models()
            
            # Train models
            results = self.model_trainer.train_models()
            logger.info(f"Model training completed. Best model: {self.model_trainer.best_model_name}")
            
            # Hyperparameter tuning
            self.model_trainer.hyperparameter_tuning()
            
            # Evaluate model
            evaluation_metrics = self.model_trainer.evaluate_model()
            logger.info(f"Model evaluation: {evaluation_metrics}")
            
            # Analyze feature importance
            self.model_trainer.analyze_feature_importance()
            
            # Save model
            self.model_trainer.save_model()
            
            return True
            
        except Exception as e:
            logger.error(f"Error in model training: {str(e)}")
            return False
    
    def run_full_pipeline(self, data_path='mumbai_roommate_dataset.csv'):
        """
        Run the complete pipeline from data preprocessing to model training
        
        Args:
            data_path: Path to the raw dataset
        """
        logger.info("Starting full Mumbai Roommate Finder pipeline...")
        
        start_time = datetime.now()
        
        # Step 1: Data Preprocessing
        if not self.run_data_preprocessing(data_path):
            logger.error("Pipeline failed at data preprocessing stage")
            return False
        
        # Step 2: Model Training
        if not self.run_model_training():
            logger.error("Pipeline failed at model training stage")
            return False
        
        end_time = datetime.now()
        duration = end_time - start_time
        
        logger.info(f"Full pipeline completed successfully in {duration}")
        return True
    
    def run_web_application(self, host='0.0.0.0', port=5000, debug=False):
        """
        Run the Flask web application
        
        Args:
            host: Host address
            port: Port number
            debug: Debug mode
        """
        logger.info(f"Starting web application on {host}:{port}")
        
        try:
            from app import app
            app.run(host=host, port=port, debug=debug)
        except ImportError:
            logger.error("Flask app not found. Please ensure app.py exists.")
        except Exception as e:
            logger.error(f"Error starting web application: {str(e)}")
    
    def generate_report(self):
        """
        Generate a comprehensive report of the system performance
        """
        logger.info("Generating system report...")
        
        report = {
            'timestamp': datetime.now(tz=datetime.now().astimezone().tzinfo).isoformat(),
            'data_summary': None,
            'model_performance': None,
            'system_status': 'operational'
        }
        
        try:
            # Get data summary
            if self.data_processor:
                report['data_summary'] = self.data_processor.get_data_summary()
            
            # Check if model exists
            if os.path.exists('models/best_model.pkl'):
                report['model_status'] = 'trained'
            else:
                report['model_status'] = 'not_trained'
            
            # Save report
            import json
            with open('logs/system_report.json', 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info("System report generated successfully")
            return report
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return None

def main():
    """
    Main function with command-line interface
    """
    parser = argparse.ArgumentParser(description='Mumbai Roommate Finder - AI-powered roommate matching')
    parser.add_argument('--mode', choices=['preprocess', 'train', 'full', 'web', 'report'], 
                       default='full', help='Operation mode')
    parser.add_argument('--data', default='mumbai_roommate_dataset.csv', 
                       help='Path to dataset file')
    parser.add_argument('--host', default='127.0.0.1', help='Web app host')
    parser.add_argument('--port', type=int, default=5000, help='Web app port')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Initialize the application
    app = MumbaiRoommateFinder()
    
    # Execute based on mode
    if args.mode == 'preprocess':
        success = app.run_data_preprocessing(args.data)
    elif args.mode == 'train':
        success = app.run_model_training()
    elif args.mode == 'full':
        success = app.run_full_pipeline(args.data)
    elif args.mode == 'web':
        app.run_web_application(args.host, args.port, args.debug)
        return
    elif args.mode == 'report':
        report = app.generate_report()
        if report:
            print("\nSystem Report:")
            print(f"Timestamp: {report['timestamp']}")
            print(f"System Status: {report['system_status']}")
            if report['data_summary']:
                print(f"Data Summary: {report['data_summary']}")
        return
    
    if args.mode in ['preprocess', 'train', 'full']:
        if success:
            logger.info(f"Operation '{args.mode}' completed successfully")
            sys.exit(0)
        else:
            logger.error(f"Operation '{args.mode}' failed")
            sys.exit(1)

if __name__ == "__main__":
    main()