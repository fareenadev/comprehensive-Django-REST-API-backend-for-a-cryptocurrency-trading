"""
Advanced Sentiment Analysis Module
Implements multiple sentiment analysis models for comprehensive market sentiment analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
import asyncio
import aiohttp
import json

logger = logging.getLogger(__name__)

# Check for optional dependencies
try:
    from transformers import pipeline, AutoTokenizer, AutoModel
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    logger.warning("Transformers library not available")
    TRANSFORMERS_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    logger.warning("Sentence-transformers not available")
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class AdvancedSentimentAnalyzer:
    """
    Advanced sentiment analysis using multiple specialized models
    """
    
    def __init__(self):
        self.models = {}
        self.embeddings_model = None
        self._load_models()
        
        # Sentiment aggregation parameters
        self.ema_alpha = 0.1  # EMA smoothing factor
        self.min_relevance_threshold = 0.6
        self.toxicity_threshold = 0.5
        self.spam_threshold = 0.5
        
    def _load_models(self):
        """Load all sentiment analysis models"""
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available, using fallback sentiment analysis")
            return
            
        try:
            # Finance sentiment models
            self.models['finbert'] = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                tokenizer="ProsusAI/finbert",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("FinBERT model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load FinBERT: {e}")
            
        try:
            # General sentiment model
            self.models['sst2'] = pipeline(
                "sentiment-analysis",
                model="textattack/bert-base-uncased-SST-2",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("SST-2 model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load SST-2: {e}")
            
        try:
            # Emotion detection model
            self.models['emotion'] = pipeline(
                "text-classification",
                model="bhadresh-savani/bert-base-uncased-emotion",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("Emotion model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load emotion model: {e}")
            
        try:
            # NLI model for stance detection
            self.models['nli'] = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("NLI model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load NLI model: {e}")
            
        try:
            # Toxicity detection
            self.models['toxic'] = pipeline(
                "text-classification",
                model="unitary/toxic-bert",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("Toxic-BERT model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load Toxic-BERT: {e}")
            
        try:
            # Spam detection
            self.models['spam'] = pipeline(
                "text-classification",
                model="mrm8488/bert-tiny-finetuned-sms-spam-detection",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("Spam detection model loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load spam model: {e}")
            
        # Load sentence transformer for embeddings
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.embeddings_model = SentenceTransformer('sentence-transformers/bert-base-nli-mean-tokens')
                logger.info("Sentence transformer loaded successfully")
            except Exception as e:
                logger.warning(f"Could not load sentence transformer: {e}")
    
    def analyze_message_sentiment(self, message: str, symbol: str = None) -> Dict[str, Any]:
        """
        Analyze sentiment of a single message using multiple models
        """
        try:
            # Clean message
            cleaned_message = self._clean_message(message)
            
            # Check for toxicity and spam first
            toxicity_score = self._get_toxicity_score(cleaned_message)
            spam_score = self._get_spam_score(cleaned_message)
            
            if toxicity_score > self.toxicity_threshold or spam_score > self.spam_threshold:
                return {
                    'filtered': True,
                    'reason': 'toxic' if toxicity_score > self.toxicity_threshold else 'spam',
                    'toxicity_score': toxicity_score,
                    'spam_score': spam_score
                }
            
            # Get sentiment scores
            sentiment_scores = {}
            
            # Finance sentiment
            if 'finbert' in self.models:
                finbert_result = self.models['finbert'](cleaned_message)[0]
                sentiment_scores['finbert'] = {
                    'label': finbert_result['label'],
                    'score': finbert_result['score']
                }
            
            # General sentiment
            if 'sst2' in self.models:
                sst2_result = self.models['sst2'](cleaned_message)[0]
                sentiment_scores['sst2'] = {
                    'label': sst2_result['label'],
                    'score': sst2_result['score']
                }
            
            # Emotion analysis
            if 'emotion' in self.models:
                emotion_result = self.models['emotion'](cleaned_message)[0]
                sentiment_scores['emotion'] = {
                    'label': emotion_result['label'],
                    'score': emotion_result['score']
                }
            
            # Stance detection (if symbol provided)
            stance_scores = {}
            if symbol and 'nli' in self.models:
                stance_scores = self._get_stance_scores(cleaned_message, symbol)
            
            # Relevance check
            relevance_score = 0.5  # Default
            if symbol and 'nli' in self.models:
                relevance_score = self._get_relevance_score(cleaned_message, symbol)
            
            return {
                'filtered': False,
                'sentiment_scores': sentiment_scores,
                'stance_scores': stance_scores,
                'relevance_score': relevance_score,
                'toxicity_score': toxicity_score,
                'spam_score': spam_score,
                'cleaned_message': cleaned_message
            }
            
        except Exception as e:
            logger.error(f"Error analyzing message sentiment: {e}")
            return {
                'filtered': True,
                'reason': 'error',
                'error': str(e)
            }
    
    def _clean_message(self, message: str) -> str:
        """Clean message for analysis"""
        import re
        
        # Remove URLs
        message = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', message)
        
        # Remove code blocks
        message = re.sub(r'```.*?```', '', message, flags=re.DOTALL)
        
        # Remove quotes
        message = re.sub(r'^>.*$', '', message, flags=re.MULTILINE)
        
        # Convert to lowercase
        message = message.lower().strip()
        
        return message
    
    def _get_toxicity_score(self, message: str) -> float:
        """Get toxicity score"""
        if 'toxic' not in self.models:
            return 0.0
            
        try:
            result = self.models['toxic'](message)
            # Sum all toxic labels
            toxic_score = sum([r['score'] for r in result if r['label'] != 'NOT_TOXIC'])
            return toxic_score
        except:
            return 0.0
    
    def _get_spam_score(self, message: str) -> float:
        """Get spam score"""
        if 'spam' not in self.models:
            return 0.0
            
        try:
            result = self.models['spam'](message)[0]
            return result['score'] if result['label'] == 'LABEL_1' else 1 - result['score']
        except:
            return 0.0
    
    def _get_stance_scores(self, message: str, symbol: str) -> Dict[str, float]:
        """Get stance scores for bullish/bearish sentiment"""
        if 'nli' not in self.models:
            return {}
            
        try:
            # Test bullish hypothesis
            bullish_result = self.models['nli'](
                message,
                candidate_labels=[f"{symbol} will go up", f"{symbol} will go down", f"{symbol} will stay the same"]
            )
            
            stance_scores = {}
            for i, label in enumerate(bullish_result['labels']):
                if 'up' in label.lower():
                    stance_scores['bullish'] = bullish_result['scores'][i]
                elif 'down' in label.lower():
                    stance_scores['bearish'] = bullish_result['scores'][i]
                else:
                    stance_scores['neutral'] = bullish_result['scores'][i]
            
            return stance_scores
        except:
            return {}
    
    def _get_relevance_score(self, message: str, symbol: str) -> float:
        """Get relevance score for the symbol"""
        if 'nli' not in self.models:
            return 0.5
            
        try:
            result = self.models['nli'](
                message,
                candidate_labels=[f"This message is about {symbol}", f"This message is not about {symbol}"]
            )
            
            # Return probability that message is about the symbol
            for i, label in enumerate(result['labels']):
                if 'about' in label.lower() and 'not' not in label.lower():
                    return result['scores'][i]
            
            return 0.5
        except:
            return 0.5
    
    def aggregate_sentiment_features(self, messages: List[Dict[str, Any]], 
                                   symbol: str, window_hours: int = 24) -> Dict[str, float]:
        """
        Aggregate sentiment features from multiple messages
        """
        try:
            if not messages:
                return self._get_default_sentiment_features()
            
            # Filter messages by time window
            cutoff_time = datetime.now() - timedelta(hours=window_hours)
            recent_messages = [
                msg for msg in messages 
                if datetime.fromisoformat(msg.get('timestamp', '').replace('Z', '+00:00')) > cutoff_time
            ]
            
            if not recent_messages:
                return self._get_default_sentiment_features()
            
            # Analyze each message
            sentiment_data = []
            for msg in recent_messages:
                analysis = self.analyze_message_sentiment(msg.get('content', ''), symbol)
                if not analysis.get('filtered', False):
                    sentiment_data.append(analysis)
            
            if not sentiment_data:
                return self._get_default_sentiment_features()
            
            # Aggregate features
            features = {}
            
            # Sentiment EMA (weighted by relevance)
            finbert_scores = []
            sst2_scores = []
            relevance_scores = []
            
            for data in sentiment_data:
                relevance = data.get('relevance_score', 0.5)
                relevance_scores.append(relevance)
                
                # FinBERT scores
                if 'finbert' in data.get('sentiment_scores', {}):
                    finbert = data['sentiment_scores']['finbert']
                    if finbert['label'] == 'POSITIVE':
                        finbert_scores.append(finbert['score'] * relevance)
                    elif finbert['label'] == 'NEGATIVE':
                        finbert_scores.append(-finbert['score'] * relevance)
                    else:
                        finbert_scores.append(0)
                
                # SST-2 scores
                if 'sst2' in data.get('sentiment_scores', {}):
                    sst2 = data['sentiment_scores']['sst2']
                    if sst2['label'] == 'POSITIVE':
                        sst2_scores.append(sst2['score'] * relevance)
                    elif sst2['label'] == 'NEGATIVE':
                        sst2_scores.append(-sst2['score'] * relevance)
                    else:
                        sst2_scores.append(0)
            
            # Calculate EMA of sentiment
            if finbert_scores:
                features['sentiment_ema_finbert'] = self._calculate_ema(finbert_scores)
            else:
                features['sentiment_ema_finbert'] = 0.0
                
            if sst2_scores:
                features['sentiment_ema_sst2'] = self._calculate_ema(sst2_scores)
            else:
                features['sentiment_ema_sst2'] = 0.0
            
            # Hype index (emotion-based)
            emotion_scores = {'joy': 0, 'surprise': 0, 'fear': 0, 'sadness': 0}
            for data in sentiment_data:
                if 'emotion' in data.get('sentiment_scores', {}):
                    emotion = data['sentiment_scores']['emotion']
                    emotion_label = emotion['label'].lower()
                    if emotion_label in emotion_scores:
                        emotion_scores[emotion_label] += emotion['score']
            
            features['hype_index'] = (emotion_scores['joy'] + emotion_scores['surprise']) - \
                                   (emotion_scores['fear'] + emotion_scores['sadness'])
            
            # Stance bullish percentage
            bullish_count = 0
            total_stance_messages = 0
            
            for data in sentiment_data:
                stance = data.get('stance_scores', {})
                if stance:
                    total_stance_messages += 1
                    if stance.get('bullish', 0) > 0.6:
                        bullish_count += 1
            
            features['stance_bullish_pct'] = bullish_count / max(total_stance_messages, 1)
            
            # Message velocity and user metrics
            features['msg_velocity'] = len(recent_messages) / window_hours  # messages per hour
            features['unique_users'] = len(set(msg.get('user_id', '') for msg in recent_messages))
            features['avg_relevance'] = np.mean(relevance_scores) if relevance_scores else 0.5
            
            return features
            
        except Exception as e:
            logger.error(f"Error aggregating sentiment features: {e}")
            return self._get_default_sentiment_features()
    
    def _calculate_ema(self, values: List[float], alpha: float = None) -> float:
        """Calculate exponential moving average"""
        if not values:
            return 0.0
            
        alpha = alpha or self.ema_alpha
        ema = values[0]
        for value in values[1:]:
            ema = alpha * value + (1 - alpha) * ema
        return ema
    
    def _get_default_sentiment_features(self) -> Dict[str, float]:
        """Get default sentiment features when no data is available"""
        return {
            'sentiment_ema_finbert': 0.0,
            'sentiment_ema_sst2': 0.0,
            'hype_index': 0.0,
            'stance_bullish_pct': 0.5,
            'msg_velocity': 0.0,
            'unique_users': 0,
            'avg_relevance': 0.5
        }
    
    def get_sentiment_summary(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Get human-readable sentiment summary"""
        try:
            finbert_sentiment = features.get('sentiment_ema_finbert', 0)
            sst2_sentiment = features.get('sentiment_ema_sst2', 0)
            hype_index = features.get('hype_index', 0)
            bullish_pct = features.get('stance_bullish_pct', 0.5)
            
            # Determine overall sentiment
            overall_sentiment = 'neutral'
            if finbert_sentiment > 0.2 and sst2_sentiment > 0.2:
                overall_sentiment = 'positive'
            elif finbert_sentiment < -0.2 and sst2_sentiment < -0.2:
                overall_sentiment = 'negative'
            
            # Determine market mood
            market_mood = 'neutral'
            if hype_index > 0.3 and bullish_pct > 0.6:
                market_mood = 'bullish'
            elif hype_index < -0.3 and bullish_pct < 0.4:
                market_mood = 'bearish'
            
            return {
                'overall_sentiment': overall_sentiment,
                'market_mood': market_mood,
                'sentiment_strength': abs(finbert_sentiment),
                'hype_level': hype_index,
                'bullish_percentage': bullish_pct * 100,
                'confidence': min(abs(finbert_sentiment) + abs(sst2_sentiment), 1.0)
            }
            
        except Exception as e:
            logger.error(f"Error generating sentiment summary: {e}")
            return {
                'overall_sentiment': 'neutral',
                'market_mood': 'neutral',
                'sentiment_strength': 0.0,
                'hype_level': 0.0,
                'bullish_percentage': 50.0,
                'confidence': 0.0
            }
