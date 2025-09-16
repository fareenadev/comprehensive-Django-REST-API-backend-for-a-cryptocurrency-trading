"""
Sentiment Analysis Module for Trading Analysis
Uses FinBERT and Twitter RoBERTa for sentiment analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from datetime import datetime, timedelta
import requests
import json
import re
from collections import defaultdict

logger = logging.getLogger(__name__)

# Try to import transformers
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("Transformers library not available")

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False
    logger.warning("Feedparser not available")


class SentimentAnalyzer:
    """Sentiment analysis for crypto market data"""
    
    def __init__(self):
        self.finbert_pipeline = None
        self.twitter_pipeline = None
        self.sentiment_cache = {}
        
        # Initialize models if available
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize sentiment analysis models"""
        try:
            if TRANSFORMERS_AVAILABLE:
                # Initialize FinBERT for financial sentiment
                try:
                    self.finbert_pipeline = pipeline(
                        "sentiment-analysis",
                        model="ProsusAI/finbert",
                        tokenizer="ProsusAI/finbert",
                        return_all_scores=True
                    )
                    logger.info("FinBERT model loaded successfully")
                except Exception as e:
                    logger.warning(f"Could not load FinBERT: {e}")
                
                # Initialize Twitter RoBERTa for general sentiment
                try:
                    self.twitter_pipeline = pipeline(
                        "sentiment-analysis",
                        model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                        return_all_scores=True
                    )
                    logger.info("Twitter RoBERTa model loaded successfully")
                except Exception as e:
                    logger.warning(f"Could not load Twitter RoBERTa: {e}")
            
        except Exception as e:
            logger.error(f"Error initializing sentiment models: {e}")
    
    def analyze_text_sentiment(self, text: str, model_type: str = 'finbert') -> Dict[str, Any]:
        """Analyze sentiment of a single text"""
        try:
            if not text or len(text.strip()) < 3:
                return self._get_neutral_sentiment()
            
            # Clean text
            cleaned_text = self._clean_text(text)
            
            # Choose model
            pipeline = self.finbert_pipeline if model_type == 'finbert' else self.twitter_pipeline
            
            if pipeline is None:
                return self._get_neutral_sentiment()
            
            # Analyze sentiment
            results = pipeline(cleaned_text)
            
            # Process results
            sentiment_scores = {}
            for result in results:
                label = result['label'].lower()
                score = result['score']
                sentiment_scores[label] = score
            
            # Calculate overall sentiment
            overall_sentiment = self._calculate_overall_sentiment(sentiment_scores, model_type)
            
            return {
                'overall_sentiment': overall_sentiment,
                'confidence': max(sentiment_scores.values()) if sentiment_scores else 0.5,
                'scores': sentiment_scores,
                'model_used': model_type,
                'text_length': len(cleaned_text)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def analyze_batch_sentiment(self, texts: List[str], model_type: str = 'finbert') -> List[Dict[str, Any]]:
        """Analyze sentiment for a batch of texts"""
        try:
            results = []
            for text in texts:
                result = self.analyze_text_sentiment(text, model_type)
                results.append(result)
            return results
        except Exception as e:
            logger.error(f"Error analyzing batch sentiment: {e}")
            return [self._get_neutral_sentiment() for _ in texts]
    
    def get_crypto_news_sentiment(self, symbol: str, hours: int = 24) -> Dict[str, Any]:
        """Get sentiment from crypto news sources"""
        try:
            # This would integrate with news APIs in a real implementation
            # For now, we'll return a mock response
            
            news_sentiments = []
            
            # Mock news data (in real implementation, fetch from news APIs)
            mock_news = [
                f"{symbol} shows strong bullish momentum with institutional adoption",
                f"Market volatility concerns for {symbol} as regulatory uncertainty persists",
                f"{symbol} technical analysis suggests potential breakout above resistance",
                f"Analysts remain divided on {symbol} short-term prospects"
            ]
            
            for news_text in mock_news:
                sentiment = self.analyze_text_sentiment(news_text, 'finbert')
                news_sentiments.append(sentiment)
            
            # Aggregate sentiment
            return self._aggregate_sentiment(news_sentiments, 'news')
            
        except Exception as e:
            logger.error(f"Error getting crypto news sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def get_social_sentiment(self, symbol: str, hours: int = 24) -> Dict[str, Any]:
        """Get sentiment from social media (Twitter, Reddit)"""
        try:
            # This would integrate with social media APIs in a real implementation
            # For now, we'll return a mock response
            
            social_sentiments = []
            
            # Mock social media data
            mock_tweets = [
                f"🚀 {symbol} to the moon! Diamond hands! 💎🙌",
                f"Not sure about {symbol} anymore, too much volatility",
                f"{symbol} looking good for long term hold",
                f"Panic selling {symbol} was a mistake, now it's pumping"
            ]
            
            for tweet in mock_tweets:
                sentiment = self.analyze_text_sentiment(tweet, 'twitter')
                social_sentiments.append(sentiment)
            
            # Aggregate sentiment
            return self._aggregate_sentiment(social_sentiments, 'social')
            
        except Exception as e:
            logger.error(f"Error getting social sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def get_combined_sentiment(self, symbol: str, hours: int = 24) -> Dict[str, Any]:
        """Get combined sentiment from all sources"""
        try:
            # Get sentiment from different sources
            news_sentiment = self.get_crypto_news_sentiment(symbol, hours)
            social_sentiment = self.get_social_sentiment(symbol, hours)
            
            # Combine sentiments with weights
            news_weight = 0.6  # News is more reliable
            social_weight = 0.4  # Social media is more volatile
            
            combined_sentiment = (
                news_sentiment['overall_sentiment'] * news_weight +
                social_sentiment['overall_sentiment'] * social_weight
            )
            
            combined_confidence = (
                news_sentiment['confidence'] * news_weight +
                social_sentiment['confidence'] * social_weight
            )
            
            return {
                'overall_sentiment': combined_sentiment,
                'confidence': combined_confidence,
                'news_sentiment': news_sentiment['overall_sentiment'],
                'social_sentiment': social_sentiment['overall_sentiment'],
                'mention_count': 10,  # Mock count
                'engagement_score': 0.7,  # Mock engagement
                'sources': ['news', 'social'],
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting combined sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def _clean_text(self, text: str) -> str:
        """Clean text for sentiment analysis"""
        try:
            # Remove URLs
            text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
            
            # Remove special characters but keep basic punctuation
            text = re.sub(r'[^\w\s.,!?]', '', text)
            
            # Remove extra whitespace
            text = ' '.join(text.split())
            
            # Truncate if too long (most models have token limits)
            if len(text) > 500:
                text = text[:500]
            
            return text.strip()
        except:
            return text
    
    def _calculate_overall_sentiment(self, sentiment_scores: Dict[str, float], model_type: str) -> float:
        """Calculate overall sentiment score from individual scores"""
        try:
            if model_type == 'finbert':
                # FinBERT labels: positive, negative, neutral
                positive = sentiment_scores.get('positive', 0.0)
                negative = sentiment_scores.get('negative', 0.0)
                neutral = sentiment_scores.get('neutral', 0.0)
                
                # Convert to -1 to +1 scale
                if positive + negative > 0:
                    return (positive - negative) / (positive + negative)
                else:
                    return 0.0
            
            else:  # Twitter RoBERTa
                # Twitter RoBERTa labels: LABEL_0 (negative), LABEL_1 (neutral), LABEL_2 (positive)
                negative = sentiment_scores.get('label_0', 0.0)
                neutral = sentiment_scores.get('label_1', 0.0)
                positive = sentiment_scores.get('label_2', 0.0)
                
                # Convert to -1 to +1 scale
                if positive + negative > 0:
                    return (positive - negative) / (positive + negative)
                else:
                    return 0.0
                    
        except Exception as e:
            logger.error(f"Error calculating overall sentiment: {e}")
            return 0.0
    
    def _aggregate_sentiment(self, sentiments: List[Dict[str, Any]], source: str) -> Dict[str, Any]:
        """Aggregate multiple sentiment scores"""
        try:
            if not sentiments:
                return self._get_neutral_sentiment()
            
            # Calculate weighted average
            total_sentiment = 0.0
            total_confidence = 0.0
            total_weight = 0.0
            
            for sentiment in sentiments:
                weight = sentiment.get('confidence', 0.5)
                total_sentiment += sentiment.get('overall_sentiment', 0.0) * weight
                total_confidence += sentiment.get('confidence', 0.5) * weight
                total_weight += weight
            
            if total_weight > 0:
                avg_sentiment = total_sentiment / total_weight
                avg_confidence = total_confidence / total_weight
            else:
                avg_sentiment = 0.0
                avg_confidence = 0.5
            
            # Calculate sentiment distribution
            positive_count = sum(1 for s in sentiments if s.get('overall_sentiment', 0) > 0.1)
            negative_count = sum(1 for s in sentiments if s.get('overall_sentiment', 0) < -0.1)
            neutral_count = len(sentiments) - positive_count - negative_count
            
            return {
                'overall_sentiment': avg_sentiment,
                'confidence': avg_confidence,
                'positive_score': positive_count / len(sentiments),
                'neutral_score': neutral_count / len(sentiments),
                'negative_score': negative_count / len(sentiments),
                'mention_count': len(sentiments),
                'source': source,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error aggregating sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def _get_neutral_sentiment(self) -> Dict[str, Any]:
        """Return neutral sentiment when analysis fails"""
        return {
            'overall_sentiment': 0.0,
            'confidence': 0.5,
            'positive_score': 0.33,
            'neutral_score': 0.34,
            'negative_score': 0.33,
            'mention_count': 0,
            'source': 'fallback',
            'timestamp': datetime.now().isoformat()
        }


class SentimentAggregator:
    """Aggregate sentiment data over time with EMA smoothing"""
    
    def __init__(self, alpha: float = 0.1):
        self.alpha = alpha  # EMA smoothing factor
        self.sentiment_history = defaultdict(list)
    
    def add_sentiment(self, symbol: str, sentiment_data: Dict[str, Any]):
        """Add new sentiment data and update EMA"""
        try:
            timestamp = datetime.now()
            sentiment_score = sentiment_data.get('overall_sentiment', 0.0)
            
            # Store raw sentiment
            self.sentiment_history[symbol].append({
                'timestamp': timestamp,
                'sentiment': sentiment_score,
                'confidence': sentiment_data.get('confidence', 0.5),
                'source': sentiment_data.get('source', 'unknown')
            })
            
            # Keep only last 1000 entries per symbol
            if len(self.sentiment_history[symbol]) > 1000:
                self.sentiment_history[symbol] = self.sentiment_history[symbol][-1000:]
                
        except Exception as e:
            logger.error(f"Error adding sentiment: {e}")
    
    def get_smoothed_sentiment(self, symbol: str, hours: int = 24) -> Dict[str, Any]:
        """Get EMA-smoothed sentiment for a symbol"""
        try:
            if symbol not in self.sentiment_history:
                return {'overall_sentiment': 0.0, 'confidence': 0.5}
            
            # Filter by time window
            cutoff_time = datetime.now() - timedelta(hours=hours)
            recent_sentiments = [
                s for s in self.sentiment_history[symbol]
                if s['timestamp'] >= cutoff_time
            ]
            
            if not recent_sentiments:
                return {'overall_sentiment': 0.0, 'confidence': 0.5}
            
            # Calculate EMA
            ema_sentiment = 0.0
            ema_confidence = 0.0
            
            for i, sentiment in enumerate(recent_sentiments):
                if i == 0:
                    ema_sentiment = sentiment['sentiment']
                    ema_confidence = sentiment['confidence']
                else:
                    ema_sentiment = self.alpha * sentiment['sentiment'] + (1 - self.alpha) * ema_sentiment
                    ema_confidence = self.alpha * sentiment['confidence'] + (1 - self.alpha) * ema_confidence
            
            return {
                'overall_sentiment': ema_sentiment,
                'confidence': ema_confidence,
                'mention_count': len(recent_sentiments),
                'time_window_hours': hours,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting smoothed sentiment: {e}")
            return {'overall_sentiment': 0.0, 'confidence': 0.5}
