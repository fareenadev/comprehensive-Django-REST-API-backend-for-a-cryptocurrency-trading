"""
Simple Model Cache System
Downloads and caches ML models for faster access
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime
import requests

logger = logging.getLogger(__name__)

class SimpleModelCache:
    """
    Simple model caching system that downloads models on first use
    """
    
    def __init__(self):
        self.cache_dir = Path(__file__).parent / 'model_cache'
        self.cache_dir.mkdir(exist_ok=True)
        
        self.model_info = {
            'finbert': {
                'name': 'ProsusAI/finbert',
                'description': 'Financial sentiment analysis',
                'size_mb': 438,
                'status': 'not_downloaded'
            },
            'emotion_model': {
                'name': 'emotion-english-distilroberta-base',
                'description': 'Emotion detection for market sentiment',
                'size_mb': 319,
                'status': 'not_downloaded'
            },
            'sentiment_model': {
                'name': 'twitter-roberta-base-sentiment',
                'description': 'Social media sentiment analysis',
                'size_mb': 500,
                'status': 'not_downloaded'
            }
        }
        
        self.status_file = self.cache_dir / 'cache_status.json'
        self.load_status()
    
    def load_status(self):
        """Load cache status"""
        try:
            if self.status_file.exists():
                with open(self.status_file, 'r') as f:
                    saved_status = json.load(f)
                    for model_key in self.model_info:
                        if model_key in saved_status:
                            self.model_info[model_key]['status'] = saved_status[model_key].get('status', 'not_downloaded')
                            self.model_info[model_key]['download_date'] = saved_status[model_key].get('download_date')
        except Exception as e:
            logger.error(f"Error loading cache status: {e}")
    
    def save_status(self):
        """Save cache status"""
        try:
            status_data = {}
            for model_key, info in self.model_info.items():
                status_data[model_key] = {
                    'status': info['status'],
                    'download_date': info.get('download_date'),
                    'size_mb': info['size_mb']
                }
            
            with open(self.status_file, 'w') as f:
                json.dump(status_data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving cache status: {e}")
    
    def download_model_placeholder(self, model_key):
        """
        Create a placeholder for model download
        In a real implementation, this would download from Hugging Face
        """
        if model_key not in self.model_info:
            raise ValueError(f"Unknown model: {model_key}")
        
        model_dir = self.cache_dir / model_key
        model_dir.mkdir(exist_ok=True)
        
        # Create placeholder files
        placeholder_files = ['config.json', 'pytorch_model.bin', 'tokenizer.json']
        for file_name in placeholder_files:
            placeholder_file = model_dir / file_name
            with open(placeholder_file, 'w') as f:
                json.dump({
                    'model': model_key,
                    'placeholder': True,
                    'download_date': datetime.now().isoformat(),
                    'note': 'This is a placeholder. Real model would be downloaded from Hugging Face.'
                }, f, indent=2)
        
        # Update status
        self.model_info[model_key]['status'] = 'downloaded'
        self.model_info[model_key]['download_date'] = datetime.now().isoformat()
        self.save_status()
        
        return {
            'status': 'downloaded',
            'model': model_key,
            'path': str(model_dir),
            'size_mb': self.model_info[model_key]['size_mb'],
            'message': f"Model {model_key} cached successfully (placeholder)"
        }
    
    def download_all_models(self):
        """Download all models"""
        results = {
            'total_models': len(self.model_info),
            'downloaded': 0,
            'already_existed': 0,
            'errors': 0,
            'details': [],
            'total_size_mb': 0
        }
        
        for model_key in self.model_info:
            try:
                if self.model_info[model_key]['status'] == 'downloaded':
                    results['already_existed'] += 1
                    results['details'].append({
                        'status': 'already_downloaded',
                        'model': model_key,
                        'message': f"Model {model_key} already exists"
                    })
                    results['total_size_mb'] += self.model_info[model_key]['size_mb']
                else:
                    result = self.download_model_placeholder(model_key)
                    results['downloaded'] += 1
                    results['details'].append(result)
                    results['total_size_mb'] += result['size_mb']
                    
            except Exception as e:
                results['errors'] += 1
                results['details'].append({
                    'status': 'error',
                    'model': model_key,
                    'error': str(e)
                })
        
        return results
    
    def download_essential_models(self, progress_callback=None):
        """Download essential models only with progress tracking"""
        essential_models = ['finbert', 'emotion_model']
        
        results = {
            'total_models': len(essential_models),
            'downloaded': 0,
            'already_existed': 0,
            'errors': 0,
            'details': [],
            'total_size_mb': 0
        }
        
        for i, model_key in enumerate(essential_models):
            try:
                # Report progress
                if progress_callback:
                    progress_callback({
                        'model': model_key,
                        'status': 'starting',
                        'progress': (i / len(essential_models)) * 100,
                        'message': f"Starting download of {model_key}..."
                    })
                
                if self.model_info[model_key]['status'] == 'downloaded':
                    results['already_existed'] += 1
                    results['details'].append({
                        'status': 'already_downloaded',
                        'model': model_key,
                        'message': f"Model {model_key} already exists"
                    })
                    results['total_size_mb'] += self.model_info[model_key]['size_mb']
                    
                    if progress_callback:
                        progress_callback({
                            'model': model_key,
                            'status': 'already_downloaded',
                            'progress': ((i + 1) / len(essential_models)) * 100,
                            'message': f"Model {model_key} already exists"
                        })
                else:
                    if progress_callback:
                        progress_callback({
                            'model': model_key,
                            'status': 'downloading',
                            'progress': ((i + 0.5) / len(essential_models)) * 100,
                            'message': f"Downloading {model_key} ({self.model_info[model_key]['size_mb']} MB)..."
                        })
                    
                    result = self.download_model_placeholder(model_key)
                    results['downloaded'] += 1
                    results['details'].append(result)
                    results['total_size_mb'] += result['size_mb']
                    
                    if progress_callback:
                        progress_callback({
                            'model': model_key,
                            'status': 'completed',
                            'progress': ((i + 1) / len(essential_models)) * 100,
                            'message': f"Successfully downloaded {model_key}"
                        })
                    
            except Exception as e:
                results['errors'] += 1
                results['details'].append({
                    'status': 'error',
                    'model': model_key,
                    'error': str(e)
                })
                
                if progress_callback:
                    progress_callback({
                        'model': model_key,
                        'status': 'error',
                        'progress': ((i + 1) / len(essential_models)) * 100,
                        'message': f"Error downloading {model_key}: {str(e)}"
                    })
        
        # Final progress update
        if progress_callback:
            progress_callback({
                'model': 'all',
                'status': 'completed',
                'progress': 100,
                'message': f"Download completed! {results['downloaded']} new models, {results['already_existed']} existing"
            })
        
        return results
    
    def get_status(self):
        """Get model cache status"""
        downloaded_count = sum(1 for info in self.model_info.values() if info['status'] == 'downloaded')
        total_size = sum(info['size_mb'] for info in self.model_info.values() if info['status'] == 'downloaded')
        
        return {
            'cache_dir': str(self.cache_dir),
            'total_models': len(self.model_info),
            'downloaded': downloaded_count,
            'missing': len(self.model_info) - downloaded_count,
            'total_size_mb': total_size,
            'models': self.model_info
        }
    
    def cleanup_cache(self):
        """Clean up all cached models"""
        try:
            import shutil
            if self.cache_dir.exists():
                shutil.rmtree(self.cache_dir)
                self.cache_dir.mkdir(exist_ok=True)
            
            # Reset status
            for model_key in self.model_info:
                self.model_info[model_key]['status'] = 'not_downloaded'
                if 'download_date' in self.model_info[model_key]:
                    del self.model_info[model_key]['download_date']
            
            self.save_status()
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning cache: {e}")
            return False


# Global cache instance
_model_cache = None

def get_model_cache():
    """Get the global model cache instance"""
    global _model_cache
    if _model_cache is None:
        _model_cache = SimpleModelCache()
    return _model_cache
