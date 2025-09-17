"""
BERT Batch Processing System
Fast, GPU-free batch processing for sentiment, emotion, and embeddings
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from django.utils import timezone
import json
import re

# Temporarily comment out to avoid import errors during deployment
# from collectors.models import RawMessage, TextFeatures

logger = logging.getLogger(__name__)

# Try to import ML libraries
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    from sentence_transformers import SentenceTransformer
    import torch
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logger.warning("ML libraries not available for BERT processing")


class BERTBatchProcessor:
    """
    Batch processes messages with BERT models for sentiment, emotion, and embeddings
    """
    
    def __init__(self):
        self.models = {}
        self.pipelines = {}
        self.setup_models()
        
        # Crypto ticker patterns
        self.ticker_patterns = [
            r'\b(ETH|ETHEREUM)\b',
            r'\b(BTC|BITCOIN)\b',
            r'\b(ADA|CARDANO)\b',
            r'\b(SOL|SOLANA)\b',
            r'\b(MATIC|POLYGON)\b',
            r'\b(AVAX|AVALANCHE)\b',
            r'\b(DOT|POLKADOT)\b',
            r'\b(LINK|CHAINLINK)\b',
            r'\$[A-Z]{2,10}\b',  # $ETH, $BTC format
            r'\b[A-Z]{2,10}/USDT?\b',  # ETH/USDT format
        ]
        
        # EVM address pattern
        self.evm_address_pattern = r'\b0x[a-fA-F0-9]{40}\b'
    
    def setup_models(self):
        """
        Setup BERT models for batch processing
        """
        if not ML_AVAILABLE:
            logger.warning("ML libraries not available, using mock responses")
            return
        
        try:
            # Financial sentiment model
            self.pipelines['finbert'] = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                device=-1  # CPU only for stability
            )
            
            # Emotion detection model
            self.pipelines['emotion'] = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=-1
            )
            
            # Multilingual sentiment for international channels
            self.pipelines['multilingual_sentiment'] = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                device=-1
            )
            
            # Sentence transformer for embeddings
            self.models['embeddings'] = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
            
            logger.info("BERT models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading BERT models: {e}")
            ML_AVAILABLE = False
    
    def extract_entities(self, text: str) -> Dict:
        """
        Extract crypto tickers and addresses from text
        """
        entities = {
            'tickers': [],
            'addresses': [],
            'pairs': []
        }
        
        # Extract tickers
        for pattern in self.ticker_patterns:
            matches = re.findall(pattern, text.upper())
            entities['tickers'].extend(matches)
        
        # Extract EVM addresses
        addresses = re.findall(self.evm_address_pattern, text)
        entities['addresses'].extend(addresses)
        
        # Extract trading pairs
        pair_pattern = r'\b([A-Z]{2,10})/([A-Z]{2,10})\b'
        pairs = re.findall(pair_pattern, text.upper())
        entities['pairs'].extend([f"{base}/{quote}" for base, quote in pairs])
        
        # Remove duplicates
        entities['tickers'] = list(set(entities['tickers']))
        entities['addresses'] = list(set(entities['addresses']))
        entities['pairs'] = list(set(entities['pairs']))
        
        return entities
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment using FinBERT
        """
        if not ML_AVAILABLE or 'finbert' not in self.pipelines:
            # Mock sentiment analysis
            return {
                'label': 'neutral',
                'score': 0.5,
                'confidence': 0.5,
                'model': 'mock'
            }
        
        try:
            result = self.pipelines['finbert'](text)[0]
            
            return {
                'label': result['label'].lower(),
                'score': result['score'],
                'confidence': result['score'],
                'model': 'finbert'
            }
            
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return {
                'label': 'neutral',
                'score': 0.5,
                'confidence': 0.0,
                'model': 'error',
                'error': str(e)
            }
    
    def analyze_emotion(self, text: str) -> Dict:
        """
        Analyze emotions for hype-fear index
        """
        if not ML_AVAILABLE or 'emotion' not in self.pipelines:
            # Mock emotion analysis
            return {
                'emotion': 'neutral',
                'score': 0.5,
                'hype_fear': 0.0,
                'model': 'mock'
            }
        
        try:
            result = self.pipelines['emotion'](text)[0]
            
            # Map emotions to hype-fear index
            # Hype = joy + surprise, Fear = fear + sadness
            emotion_mapping = {
                'joy': 1.0,
                'surprise': 0.8,
                'anger': -0.3,
                'fear': -1.0,
                'sadness': -0.8,
                'disgust': -0.5,
                'neutral': 0.0
            }
            
            emotion = result['label'].lower()
            hype_fear = emotion_mapping.get(emotion, 0.0) * result['score']
            
            return {
                'emotion': emotion,
                'score': result['score'],
                'hype_fear': hype_fear,
                'model': 'emotion_english'
            }
            
        except Exception as e:
            logger.error(f"Error in emotion analysis: {e}")
            return {
                'emotion': 'neutral',
                'score': 0.0,
                'hype_fear': 0.0,
                'model': 'error',
                'error': str(e)
            }
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate sentence embeddings for clustering
        """
        if not ML_AVAILABLE or 'embeddings' not in self.models:
            # Mock embeddings
            return np.random.rand(len(texts), 384)
        
        try:
            embeddings = self.models['embeddings'].encode(texts)
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return np.random.rand(len(texts), 384)
    
    def process_message_batch(self, messages: List[RawMessage]) -> List[Dict]:
        """
        Process a batch of messages with BERT models
        """
        results = []
        
        for message in messages:
            try:
                # Extract entities
                entities = self.extract_entities(message.text)
                
                # Analyze sentiment
                sentiment = self.analyze_sentiment(message.text)
                
                # Analyze emotion
                emotion = self.analyze_emotion(message.text)
                
                # Combine results
                result = {
                    'message_id': message.id,
                    'entities': entities,
                    'sentiment': sentiment,
                    'emotion': emotion,
                    'timestamp': message.timestamp.isoformat(),
                    'source': message.source,
                    'channel': message.channel,
                    'quality_score': message.quality_score,
                }
                
                results.append(result)
                
            except Exception as e:
                logger.error(f"Error processing message {message.id}: {e}")
                results.append({
                    'message_id': message.id,
                    'error': str(e),
                    'timestamp': message.timestamp.isoformat(),
                })
        
        return results
    
    def aggregate_features(self, asset: str, bucket_type: str, bucket_ts: datetime) -> Dict:
        """
        Aggregate text features for a time bucket
        """
        try:
            # Get time range for bucket
            if bucket_type == '15m':
                time_delta = timedelta(minutes=15)
            elif bucket_type == '1h':
                time_delta = timedelta(hours=1)
            elif bucket_type == '4h':
                time_delta = timedelta(hours=4)
            elif bucket_type == '1d':
                time_delta = timedelta(days=1)
            else:
                time_delta = timedelta(hours=1)
            
            start_time = bucket_ts
            end_time = bucket_ts + time_delta
            
            # Get messages in time bucket that mention the asset
            messages = RawMessage.objects.filter(
                timestamp__gte=start_time,
                timestamp__lt=end_time,
                text__icontains=asset.lower(),
                is_processed=True,
                quality_score__gte=0.3
            )
            
            if messages.count() == 0:
                return self.get_empty_features()
            
            # Process messages
            processed_results = self.process_message_batch(list(messages))
            
            # Aggregate sentiment
            sentiments = [r['sentiment'] for r in processed_results if 'sentiment' in r]
            emotions = [r['emotion'] for r in processed_results if 'emotion' in r]
            
            # Calculate stance net (bullish - bearish)
            bullish_count = sum(1 for s in sentiments if s['label'] == 'positive')
            bearish_count = sum(1 for s in sentiments if s['label'] == 'negative')
            stance_net = (bullish_count - bearish_count) / max(len(sentiments), 1)
            
            # Calculate hype-fear index
            hype_fear_scores = [e['hype_fear'] for e in emotions if 'hype_fear' in e]
            hype_fear = np.mean(hype_fear_scores) if hype_fear_scores else 0.0
            
            # Calculate quality metrics
            quality_scores = [m.quality_score for m in messages]
            avg_quality = np.mean(quality_scores) if quality_scores else 0.0
            
            # Author credibility (simplified)
            unique_authors = messages.values('author').distinct().count()
            
            # Message volume metrics
            msg_count = messages.count()
            
            # Topic extraction (simplified - in production use BERTopic)
            topics = self.extract_simple_topics([m.text for m in messages])
            
            # Event detection (simplified)
            events = self.detect_events([m.text for m in messages])
            
            features = {
                'stance_net': float(stance_net),
                'hype_fear': float(hype_fear),
                'msg_count': msg_count,
                'unique_authors': unique_authors,
                'quality': float(avg_quality),
                'topics': topics,
                'events': events,
                'sentiment_distribution': {
                    'positive': bullish_count,
                    'negative': bearish_count,
                    'neutral': len(sentiments) - bullish_count - bearish_count
                },
                'emotion_distribution': self.get_emotion_distribution(emotions),
            }
            
            return features
            
        except Exception as e:
            logger.error(f"Error aggregating features: {e}")
            return self.get_empty_features()
    
    def get_empty_features(self) -> Dict:
        """Return empty feature set"""
        return {
            'stance_net': 0.0,
            'hype_fear': 0.0,
            'msg_count': 0,
            'unique_authors': 0,
            'quality': 0.0,
            'topics': [],
            'events': [],
            'sentiment_distribution': {'positive': 0, 'negative': 0, 'neutral': 0},
            'emotion_distribution': {},
        }
    
    def extract_simple_topics(self, texts: List[str]) -> List[str]:
        """
        Simple topic extraction (in production use BERTopic)
        """
        topic_keywords = {
            'price': ['price', 'cost', 'expensive', 'cheap', 'value'],
            'trading': ['buy', 'sell', 'trade', 'exchange', 'order'],
            'technology': ['upgrade', 'update', 'tech', 'development', 'code'],
            'regulation': ['sec', 'regulation', 'legal', 'government', 'ban'],
            'market': ['market', 'bull', 'bear', 'trend', 'analysis'],
            'defi': ['defi', 'yield', 'farming', 'liquidity', 'protocol'],
        }
        
        all_text = ' '.join(texts).lower()
        detected_topics = []
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in all_text for keyword in keywords):
                detected_topics.append(topic)
        
        return detected_topics[:5]  # Top 5 topics
    
    def detect_events(self, texts: List[str]) -> List[str]:
        """
        Detect events mentioned in messages
        """
        event_patterns = {
            'upgrade': r'(?i)(upgrade|update|hardfork|merge|improvement)',
            'regulatory': r'(?i)(sec|regulation|legal|government|ban|approve)',
            'hack': r'(?i)(hack|exploit|drain|rug|scam)',
            'marketing': r'(?i)(partnership|announce|launch|release)',
            'rumor': r'(?i)(rumor|speculation|insider|leak)',
        }
        
        all_text = ' '.join(texts)
        detected_events = []
        
        for event_type, pattern in event_patterns.items():
            if re.search(pattern, all_text):
                detected_events.append(event_type)
        
        return detected_events
    
    def get_emotion_distribution(self, emotions: List[Dict]) -> Dict:
        """
        Get distribution of emotions
        """
        emotion_counts = {}
        for emotion_result in emotions:
            if 'emotion' in emotion_result:
                emotion = emotion_result['emotion']
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        return emotion_counts
    
    async def process_unprocessed_messages(self, asset: str = 'ETH', limit: int = 1000) -> Dict:
        """
        Process unprocessed messages for a specific asset
        """
        try:
            # Get unprocessed messages mentioning the asset
            messages = RawMessage.objects.filter(
                text__icontains=asset.lower(),
                is_processed=False,
                quality_score__gte=0.3
            ).order_by('timestamp')[:limit]
            
            if not messages:
                return {
                    'processed_count': 0,
                    'message': 'No unprocessed messages found'
                }
            
            logger.info(f"Processing {messages.count()} messages for {asset}")
            
            # Process in batches
            batch_size = 50
            processed_count = 0
            
            for i in range(0, len(messages), batch_size):
                batch = messages[i:i + batch_size]
                results = self.process_message_batch(batch)
                
                # Mark messages as processed
                for message in batch:
                    message.is_processed = True
                    message.processed_at = timezone.now()
                    message.save()
                
                processed_count += len(batch)
                logger.info(f"Processed batch {i//batch_size + 1}, total: {processed_count}")
            
            return {
                'processed_count': processed_count,
                'asset': asset,
                'timestamp': timezone.now().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"Error processing messages: {e}")
            return {
                'processed_count': 0,
                'error': str(e)
            }
    
    async def generate_time_bucket_features(self, asset: str, bucket_type: str, start_time: datetime, end_time: datetime) -> Dict:
        """
        Generate aggregated features for time buckets
        """
        try:
            # Determine bucket intervals
            if bucket_type == '15m':
                interval = timedelta(minutes=15)
            elif bucket_type == '1h':
                interval = timedelta(hours=1)
            elif bucket_type == '4h':
                interval = timedelta(hours=4)
            elif bucket_type == '1d':
                interval = timedelta(days=1)
            else:
                interval = timedelta(hours=1)
            
            # Generate buckets
            current_time = start_time
            bucket_count = 0
            
            while current_time < end_time:
                bucket_end = current_time + interval
                
                # Aggregate features for this bucket
                features = self.aggregate_features(asset, bucket_type, current_time)
                
                # Store or update features
                text_features, created = TextFeatures.objects.update_or_create(
                    bucket_ts=current_time,
                    bucket_type=bucket_type,
                    asset=asset,
                    defaults={
                        'values': features,
                        'stance_net': features['stance_net'],
                        'hype_fear': features['hype_fear'],
                        'msg_count': features['msg_count'],
                        'unique_authors': features['unique_authors'],
                        'quality': features['quality'],
                    }
                )
                
                bucket_count += 1
                current_time = bucket_end
            
            return {
                'buckets_generated': bucket_count,
                'asset': asset,
                'bucket_type': bucket_type,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
            }
            
        except Exception as e:
            logger.error(f"Error generating bucket features: {e}")
            return {
                'buckets_generated': 0,
                'error': str(e)
            }


class BERTProcessorService:
    """
    Service wrapper for BERT batch processing
    """
    
    def __init__(self):
        self.processor = BERTBatchProcessor()
    
    async def process_recent_messages(self, asset: str = 'ETH', hours_back: int = 24) -> Dict:
        """
        Process recent messages and generate features
        """
        try:
            # Process unprocessed messages
            process_result = await self.processor.process_unprocessed_messages(asset)
            
            # Generate time bucket features
            end_time = timezone.now()
            start_time = end_time - timedelta(hours=hours_back)
            
            # Generate features for different time buckets
            bucket_results = {}
            for bucket_type in ['1h', '4h', '1d']:
                result = await self.processor.generate_time_bucket_features(
                    asset, bucket_type, start_time, end_time
                )
                bucket_results[bucket_type] = result
            
            return {
                'success': True,
                'processing_result': process_result,
                'bucket_results': bucket_results,
                'asset': asset,
                'hours_back': hours_back,
            }
            
        except Exception as e:
            logger.error(f"Error in BERT processing service: {e}")
            return {
                'success': False,
                'error': str(e)
            }
