"""
Model Manager for downloading and caching ML models locally
Handles BERT, sentiment analysis, and other AI models used in financial analysis
"""

import os
import json
import hashlib
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import requests
from pathlib import Path

# Hugging Face and ML model imports
try:
    from transformers import (
        AutoTokenizer, AutoModelForSequenceClassification,
        pipeline, AutoModel
    )
    from sentence_transformers import SentenceTransformer
    import torch
    MODELS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"ML model libraries not available: {e}")
    MODELS_AVAILABLE = False

logger = logging.getLogger(__name__)

class ModelManager:
    """
    Manages downloading, caching, and loading of ML models
    """
    
    def __init__(self, cache_dir: str = None):
        # Set up cache directory
        if cache_dir is None:
            cache_dir = os.path.join(os.path.dirname(__file__), '..', 'model_cache')
        
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Model registry with download information
        self.model_registry = {
            # Financial Sentiment Models
            'finbert': {
                'name': 'ProsusAI/finbert',
                'type': 'sentiment',
                'description': 'Financial sentiment analysis (3-class)',
                'size_mb': 438,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json', 'vocab.txt'],
            },
            'finbert_tone': {
                'name': 'yiyanghkust/finbert-tone',
                'type': 'sentiment',
                'description': 'Financial tone analysis (continuous)',
                'size_mb': 438,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # Multilingual Sentiment Models
            'twitter_xlm_sentiment': {
                'name': 'cardiffnlp/twitter-xlm-roberta-base-sentiment',
                'type': 'sentiment',
                'description': 'Multilingual social sentiment',
                'size_mb': 1100,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            'bert_multilingual_sentiment': {
                'name': 'nlptown/bert-base-multilingual-uncased-sentiment',
                'type': 'sentiment',
                'description': 'Multilingual sentiment (1-5 stars)',
                'size_mb': 681,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # Emotion Analysis Models
            'emotion_english': {
                'name': 'j-hartmann/emotion-english-distilroberta-base',
                'type': 'emotion',
                'description': 'English emotion detection (6 classes)',
                'size_mb': 319,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            'bert_emotion': {
                'name': 'bhadresh-savani/bert-base-uncased-emotion',
                'type': 'emotion',
                'description': 'BERT emotion classification',
                'size_mb': 438,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # NLI and Stance Detection
            'deberta_mnli': {
                'name': 'microsoft/deberta-v3-large-mnli',
                'type': 'nli',
                'description': 'Natural Language Inference for stance detection',
                'size_mb': 1400,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # Spam/Toxic Detection
            'toxic_bert': {
                'name': 'unitary/toxic-bert',
                'type': 'classification',
                'description': 'Toxicity detection',
                'size_mb': 438,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # Embeddings Models
            'sentence_transformer_mini': {
                'name': 'sentence-transformers/all-MiniLM-L6-v2',
                'type': 'embeddings',
                'description': 'Fast English embeddings',
                'size_mb': 91,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            'sentence_transformer_multilingual': {
                'name': 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2',
                'type': 'embeddings',
                'description': 'Multilingual embeddings',
                'size_mb': 471,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
            
            # NER Models
            'bert_ner': {
                'name': 'dslim/bert-base-NER',
                'type': 'ner',
                'description': 'Named Entity Recognition',
                'size_mb': 438,
                'files': ['config.json', 'pytorch_model.bin', 'tokenizer.json'],
            },
        }
        
        # Model status tracking
        self.model_status_file = self.cache_dir / 'model_status.json'
        self.load_model_status()
    
    def load_model_status(self):
        """Load model download status from cache"""
        try:
            if self.model_status_file.exists():
                with open(self.model_status_file, 'r') as f:
                    self.model_status = json.load(f)
            else:
                self.model_status = {}
        except Exception as e:
            logger.error(f"Error loading model status: {e}")
            self.model_status = {}
    
    def save_model_status(self):
        """Save model download status to cache"""
        try:
            with open(self.model_status_file, 'w') as f:
                json.dump(self.model_status, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving model status: {e}")
    
    def get_model_path(self, model_key: str) -> Path:
        """Get the local path for a model"""
        return self.cache_dir / model_key
    
    def is_model_downloaded(self, model_key: str) -> bool:
        """Check if a model is already downloaded and valid"""
        if model_key not in self.model_registry:
            return False
        
        model_path = self.get_model_path(model_key)
        if not model_path.exists():
            return False
        
        # Check if all required files exist
        model_info = self.model_registry[model_key]
        for file_name in model_info.get('files', []):
            if not (model_path / file_name).exists():
                return False
        
        # Check status
        status = self.model_status.get(model_key, {})
        return status.get('downloaded', False) and status.get('verified', False)
    
    def download_model(self, model_key: str, force_redownload: bool = False) -> Dict[str, Any]:
        """
        Download a specific model from Hugging Face
        """
        if not MODELS_AVAILABLE:
            raise Exception("ML model libraries not installed")
        
        if model_key not in self.model_registry:
            raise ValueError(f"Unknown model: {model_key}")
        
        model_info = self.model_registry[model_key]
        model_path = self.get_model_path(model_key)
        
        # Check if already downloaded
        if not force_redownload and self.is_model_downloaded(model_key):
            return {
                'status': 'already_downloaded',
                'model': model_key,
                'path': str(model_path),
                'message': f"Model {model_key} already exists locally"
            }
        
        try:
            logger.info(f"Downloading model: {model_info['name']}")
            
            # Create model directory
            model_path.mkdir(parents=True, exist_ok=True)
            
            # Download based on model type
            if model_info['type'] in ['sentiment', 'emotion', 'classification', 'nli']:
                # Download transformer model
                tokenizer = AutoTokenizer.from_pretrained(
                    model_info['name'], 
                    cache_dir=str(model_path)
                )
                model = AutoModelForSequenceClassification.from_pretrained(
                    model_info['name'],
                    cache_dir=str(model_path)
                )
                
                # Save locally
                tokenizer.save_pretrained(str(model_path))
                model.save_pretrained(str(model_path))
                
            elif model_info['type'] == 'embeddings':
                # Download sentence transformer
                model = SentenceTransformer(model_info['name'])
                model.save(str(model_path))
                
            elif model_info['type'] == 'ner':
                # Download NER model
                tokenizer = AutoTokenizer.from_pretrained(
                    model_info['name'],
                    cache_dir=str(model_path)
                )
                model = AutoModel.from_pretrained(
                    model_info['name'],
                    cache_dir=str(model_path)
                )
                
                tokenizer.save_pretrained(str(model_path))
                model.save_pretrained(str(model_path))
            
            # Update status
            self.model_status[model_key] = {
                'downloaded': True,
                'verified': True,
                'download_date': datetime.now().isoformat(),
                'model_name': model_info['name'],
                'size_mb': model_info['size_mb'],
                'path': str(model_path),
            }
            self.save_model_status()
            
            logger.info(f"Successfully downloaded model: {model_key}")
            
            return {
                'status': 'downloaded',
                'model': model_key,
                'path': str(model_path),
                'size_mb': model_info['size_mb'],
                'message': f"Successfully downloaded {model_info['name']}"
            }
            
        except Exception as e:
            logger.error(f"Error downloading model {model_key}: {e}")
            
            # Clean up partial download
            if model_path.exists():
                import shutil
                shutil.rmtree(model_path, ignore_errors=True)
            
            return {
                'status': 'error',
                'model': model_key,
                'error': str(e),
                'message': f"Failed to download {model_key}: {str(e)}"
            }
    
    def download_all_models(self, force_redownload: bool = False) -> Dict[str, Any]:
        """
        Download all models in the registry
        """
        results = {
            'total_models': len(self.model_registry),
            'downloaded': 0,
            'already_existed': 0,
            'errors': 0,
            'details': [],
            'total_size_mb': 0,
        }
        
        for model_key in self.model_registry:
            try:
                result = self.download_model(model_key, force_redownload)
                results['details'].append(result)
                
                if result['status'] == 'downloaded':
                    results['downloaded'] += 1
                    results['total_size_mb'] += result.get('size_mb', 0)
                elif result['status'] == 'already_downloaded':
                    results['already_existed'] += 1
                    results['total_size_mb'] += self.model_registry[model_key]['size_mb']
                else:
                    results['errors'] += 1
                    
            except Exception as e:
                logger.error(f"Error processing model {model_key}: {e}")
                results['errors'] += 1
                results['details'].append({
                    'status': 'error',
                    'model': model_key,
                    'error': str(e)
                })
        
        return results
    
    def get_model_status(self) -> Dict[str, Any]:
        """
        Get status of all models
        """
        status = {
            'cache_dir': str(self.cache_dir),
            'total_models': len(self.model_registry),
            'models': {},
            'summary': {
                'downloaded': 0,
                'missing': 0,
                'total_size_mb': 0,
            }
        }
        
        for model_key, model_info in self.model_registry.items():
            is_downloaded = self.is_model_downloaded(model_key)
            model_path = self.get_model_path(model_key)
            
            model_status = {
                'name': model_info['name'],
                'type': model_info['type'],
                'description': model_info['description'],
                'size_mb': model_info['size_mb'],
                'downloaded': is_downloaded,
                'path': str(model_path),
                'exists': model_path.exists(),
            }
            
            # Add download info if available
            if model_key in self.model_status:
                model_status.update(self.model_status[model_key])
            
            status['models'][model_key] = model_status
            
            if is_downloaded:
                status['summary']['downloaded'] += 1
                status['summary']['total_size_mb'] += model_info['size_mb']
            else:
                status['summary']['missing'] += 1
        
        return status
    
    def load_model(self, model_key: str) -> Any:
        """
        Load a model from local cache
        """
        if not MODELS_AVAILABLE:
            raise Exception("ML model libraries not installed")
        
        if not self.is_model_downloaded(model_key):
            raise Exception(f"Model {model_key} not downloaded. Call download_model() first.")
        
        model_info = self.model_registry[model_key]
        model_path = self.get_model_path(model_key)
        
        try:
            if model_info['type'] in ['sentiment', 'emotion', 'classification', 'nli']:
                # Load transformer model
                tokenizer = AutoTokenizer.from_pretrained(str(model_path))
                model = AutoModelForSequenceClassification.from_pretrained(str(model_path))
                return {
                    'tokenizer': tokenizer,
                    'model': model,
                    'pipeline': pipeline(
                        'sentiment-analysis' if model_info['type'] == 'sentiment' else 'text-classification',
                        model=model,
                        tokenizer=tokenizer,
                        device=0 if torch.cuda.is_available() else -1
                    )
                }
                
            elif model_info['type'] == 'embeddings':
                # Load sentence transformer
                model = SentenceTransformer(str(model_path))
                return {
                    'model': model,
                    'encode': model.encode
                }
                
            elif model_info['type'] == 'ner':
                # Load NER model
                tokenizer = AutoTokenizer.from_pretrained(str(model_path))
                model = AutoModel.from_pretrained(str(model_path))
                return {
                    'tokenizer': tokenizer,
                    'model': model,
                    'pipeline': pipeline('ner', model=model, tokenizer=tokenizer)
                }
            
        except Exception as e:
            logger.error(f"Error loading model {model_key}: {e}")
            raise Exception(f"Failed to load model {model_key}: {str(e)}")
    
    def verify_model(self, model_key: str) -> bool:
        """
        Verify a model is correctly downloaded and functional
        """
        try:
            model_data = self.load_model(model_key)
            
            # Test the model with a simple input
            if 'pipeline' in model_data:
                test_result = model_data['pipeline']("This is a test message")
                logger.info(f"Model {model_key} verification successful: {test_result}")
                return True
            else:
                logger.info(f"Model {model_key} loaded successfully")
                return True
                
        except Exception as e:
            logger.error(f"Model {model_key} verification failed: {e}")
            return False
    
    def cleanup_model(self, model_key: str) -> bool:
        """
        Remove a model from local cache
        """
        try:
            model_path = self.get_model_path(model_key)
            if model_path.exists():
                import shutil
                shutil.rmtree(model_path)
                
            # Update status
            if model_key in self.model_status:
                del self.model_status[model_key]
                self.save_model_status()
            
            logger.info(f"Cleaned up model: {model_key}")
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up model {model_key}: {e}")
            return False
    
    def get_cache_size(self) -> Dict[str, Any]:
        """
        Get total cache size and disk usage
        """
        total_size = 0
        file_count = 0
        
        try:
            for root, dirs, files in os.walk(self.cache_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    if os.path.exists(file_path):
                        total_size += os.path.getsize(file_path)
                        file_count += 1
        except Exception as e:
            logger.error(f"Error calculating cache size: {e}")
        
        return {
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'total_size_gb': round(total_size / (1024 * 1024 * 1024), 2),
            'file_count': file_count,
            'cache_dir': str(self.cache_dir),
        }
    
    def get_model_recommendations(self) -> List[str]:
        """
        Get recommended models for financial analysis
        """
        # Essential models for financial analysis
        essential_models = [
            'finbert',  # Core financial sentiment
            'emotion_english',  # Emotion detection for hype/fear
            'sentence_transformer_mini',  # Fast embeddings
            'twitter_xlm_sentiment',  # Social media sentiment
        ]
        
        # Optional but recommended
        recommended_models = [
            'finbert_tone',  # Enhanced financial tone
            'deberta_mnli',  # Stance detection
            'bert_ner',  # Entity recognition
            'toxic_bert',  # Spam filtering
        ]
        
        return {
            'essential': essential_models,
            'recommended': recommended_models,
            'total_essential_size_mb': sum(
                self.model_registry[key]['size_mb'] for key in essential_models
            ),
            'total_recommended_size_mb': sum(
                self.model_registry[key]['size_mb'] for key in recommended_models
            ),
        }


# Global model manager instance
model_manager = ModelManager()

def get_model_manager() -> ModelManager:
    """Get the global model manager instance"""
    return model_manager
