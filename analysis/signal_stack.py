"""
End-to-End Signal Stack for Crypto Prediction
Implements complete pipeline from social media ingestion to prediction
"""

import asyncio
import aiohttp
import numpy as np
import pandas as pd
import re
import json
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import logging
from collections import defaultdict, Counter
import hashlib

logger = logging.getLogger(__name__)

# Check for optional dependencies
try:
    import fasttext
    FASTTEXT_AVAILABLE = True
except ImportError:
    logger.warning("FastText not available for language detection")
    FASTTEXT_AVAILABLE = False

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

try:
    from sklearn.feature_extraction.text import MinHashLSH
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    logger.warning("Scikit-learn not available")
    SKLEARN_AVAILABLE = False

@dataclass
class CryptoMessage:
    """Enhanced message structure for crypto analysis"""
    platform: str
    channel_id: str
    channel_name: str
    message_id: str
    author_id: str
    author_name: str
    content: str
    timestamp: datetime
    language: str = 'en'
    is_duplicate: bool = False
    toxicity_score: float = 0.0
    spam_score: float = 0.0
    mentioned_tickers: List[str] = None
    extracted_targets: List[Dict[str, Any]] = None
    sentiment_scores: Dict[str, float] = None
    stance_scores: Dict[str, float] = None
    emotion_scores: Dict[str, float] = None
    topic_id: int = None
    author_credibility: float = 1.0

class SignalStackPipeline:
    """
    Complete end-to-end signal stack for crypto prediction
    """
    
    def __init__(self):
        self.models = {}
        self.embeddings_model = None
        self.language_detector = None
        self._load_models()
        
        # Feature engineering parameters
        self.time_buckets = ['15m', '1h', '4h', '1d']
        self.lookback_hours = 168  # 1 week
        
        # Crypto ticker patterns
        self.ticker_patterns = [
            r'\b([A-Z]{2,5})\b',  # Standard tickers
            r'\$([A-Z]{2,5})\b',  # $ETH format
            r'#([A-Z]{2,5})\b',   # #BTC format
            r'\b([A-Z]{2,5})/USDT?\b',  # ETH/USDT pairs
            r'\b([A-Z]{2,5})-USD\b',    # ETH-USD pairs
        ]
        
        # Known crypto tickers
        self.crypto_tickers = {
            'BTC', 'ETH', 'ADA', 'SOL', 'DOT', 'LINK', 'MATIC', 'AVAX', 'ATOM', 'ALGO',
            'DOGE', 'SHIB', 'PEPE', 'FLOKI', 'BONK', 'UNI', 'AAVE', 'COMP', 'MKR',
            'FET', 'AGIX', 'OCEAN', 'RLC', 'LRC', 'IMX', 'ARB', 'OP', 'NEAR', 'FTM',
            'XRP', 'LTC', 'BCH', 'BNB', 'TRX', 'XLM', 'EOS', 'VET', 'CHZ', 'ENJ'
        }
        
    def _load_models(self):
        """Load all required models for the signal stack"""
        try:
            if TRANSFORMERS_AVAILABLE:
                # Financial sentiment models
                self.models['finbert'] = pipeline(
                    "text-classification",
                    model="ProsusAI/finbert",
                    tokenizer="ProsusAI/finbert",
                    device=-1  # CPU
                )
                
                self.models['finbert_tone'] = pipeline(
                    "text-classification",
                    model="yiyanghkust/finbert-tone",
                    device=-1
                )
                
                # Multilingual sentiment
                self.models['xlm_sentiment'] = pipeline(
                    "text-classification",
                    model="cardiffnlp/twitter-xlm-roberta-base-sentiment",
                    device=-1
                )
                
                self.models['multilingual_sentiment'] = pipeline(
                    "text-classification",
                    model="nlptown/bert-base-multilingual-uncased-sentiment",
                    device=-1
                )
                
                # Emotion detection
                self.models['emotion'] = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base",
                    device=-1
                )
                
                # Stance detection (NLI)
                self.models['nli'] = pipeline(
                    "text-classification",
                    model="microsoft/deberta-v3-large-mnli",
                    device=-1
                )
                
                # Content filtering
                self.models['toxicity'] = pipeline(
                    "text-classification",
                    model="unitary/toxic-bert",
                    device=-1
                )
                
                self.models['spam'] = pipeline(
                    "text-classification",
                    model="mrm8488/bert-tiny-finetuned-sms-spam-detection",
                    device=-1
                )
                
                # NER for crypto tickers
                self.models['ner'] = pipeline(
                    "ner",
                    model="dslim/bert-base-NER",
                    device=-1
                )
            
            if SENTENCE_TRANSFORMERS_AVAILABLE:
                # Embeddings for deduplication and clustering
                self.embeddings_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
                
            if FASTTEXT_AVAILABLE:
                # Language detection
                self.language_detector = fasttext.load_model('lid.176.bin')
                
            logger.info("Signal stack models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading signal stack models: {e}")
    
    # A. INGEST & CLEAN
    async def ingest_and_clean_messages(self, symbol: str, hours_back: int = 24) -> List[CryptoMessage]:
        """
        Step A: Ingest and clean messages from Discord and Telegram
        """
        try:
            # 1. Ingest raw messages
            raw_messages = await self._ingest_raw_messages(symbol, hours_back)
            
            # 2. Language detection and filtering
            english_messages = await self._filter_english_messages(raw_messages)
            
            # 3. Deduplication
            deduplicated_messages = await self._deduplicate_messages(english_messages)
            
            # 4. Content filtering (toxicity, spam)
            clean_messages = await self._filter_content_quality(deduplicated_messages)
            
            logger.info(f"Ingestion complete: {len(raw_messages)} raw → {len(clean_messages)} clean messages")
            return clean_messages
            
        except Exception as e:
            logger.error(f"Error in ingestion pipeline: {e}")
            return []
    
    async def _ingest_raw_messages(self, symbol: str, hours_back: int) -> List[CryptoMessage]:
        """Ingest raw messages from Discord and Telegram"""
        messages = []
        
        try:
            # Discord ingestion (simulated - replace with discord.py)
            discord_messages = await self._ingest_discord_messages(symbol, hours_back)
            messages.extend(discord_messages)
            
            # Telegram ingestion (simulated - replace with Telethon)
            telegram_messages = await self._ingest_telegram_messages(symbol, hours_back)
            messages.extend(telegram_messages)
            
        except Exception as e:
            logger.error(f"Error ingesting raw messages: {e}")
            
        return messages
    
    async def _ingest_discord_messages(self, symbol: str, hours_back: int) -> List[CryptoMessage]:
        """Ingest Discord messages using discord.py (simulated)"""
        messages = []
        
        # Simulate realistic Discord crypto discussion
        sample_messages = [
            f"ETH looking bullish AF! 🚀 Target 5k in 2 weeks",
            f"Just bought more {symbol} on this dip. Diamond hands 💎",
            f"{symbol} breaking out of triangle pattern. Moon incoming? 🌙",
            f"Bearish on {symbol} short term but long term still bullish",
            f"Whale alert: 10,000 {symbol} moved to exchange",
            f"{symbol} fundamentals are insane. This is going to 10x",
            f"FUD about {symbol} is overblown. Buying opportunity",
            f"Technical analysis shows {symbol} at strong support",
            f"BREAKING: {symbol} partnership with major bank confirmed",
            f"Scared money don't make money. {symbol} to the moon! 🚀",
            f"{symbol} chart looking like it's ready to explode",
            f"Accumulating {symbol} before the next bull run",
            f"Market makers dumping {symbol}. Might see more downside",
            f"{symbol} community is growing fast. Bullish signal",
            f"DeFi season starting. {symbol} will benefit huge",
            f"Regulation FUD hitting {symbol} hard. Temporary though",
            f"Smart money accumulating {symbol} while retail panics",
            f"{symbol} staking rewards increasing. More hodlers",
            f"Institutional adoption of {symbol} accelerating",
            f"Bear market blues. {symbol} might test lower levels"
        ]
        
        # Create realistic messages with metadata
        for i, content in enumerate(sample_messages):
            if symbol.upper() in content.upper() or 'ETH' in content:
                msg = CryptoMessage(
                    platform='discord',
                    channel_id=f'channel_{i % 3}',
                    channel_name=f'crypto-general-{i % 3}',
                    message_id=f'discord_{i}',
                    author_id=f'user_{i}',
                    author_name=f'CryptoTrader{i}',
                    content=content,
                    timestamp=datetime.now() - timedelta(hours=i % hours_back),
                    mentioned_tickers=[symbol],
                    author_credibility=0.5 + (i % 10) * 0.05  # Varying credibility
                )
                messages.append(msg)
        
        return messages
    
    async def _ingest_telegram_messages(self, symbol: str, hours_back: int) -> List[CryptoMessage]:
        """Ingest Telegram messages using Telethon (simulated)"""
        messages = []
        
        # Simulate realistic Telegram crypto signals
        sample_messages = [
            f"🚨 {symbol} PUMP SIGNAL 🚨 Target: 3x in 1 week",
            f"{symbol} technical analysis: Bullish divergence confirmed",
            f"WHALE ALERT: Large {symbol} accumulation detected",
            f"{symbol} breaking resistance at $4500. Next target $6000",
            f"Market update: {symbol} showing relative strength",
            f"{symbol} fundamentals improving. Undervalued gem",
            f"BREAKING: {symbol} listed on major exchange",
            f"{symbol} dip buying opportunity. Support at $4200",
            f"Warning: {symbol} might correct to $4000 before rally",
            f"{symbol} ecosystem growing. Long term very bullish",
            f"Institutional interest in {symbol} increasing",
            f"{symbol} developer activity at all-time high",
            f"FUD campaign against {symbol}. Don't fall for it",
            f"{symbol} chart pattern suggests 2-3x move incoming",
            f"Smart contracts on {symbol} network exploding",
            f"Bear trap in {symbol}. Reversal imminent",
            f"{symbol} staking yields attractive. Passive income",
            f"Macro environment favors {symbol} adoption",
            f"{symbol} correlation with BTC decreasing. Good sign",
            f"Volume profile shows {symbol} accumulation phase"
        ]
        
        # Create realistic messages with metadata
        for i, content in enumerate(sample_messages):
            if symbol.upper() in content.upper() or 'ETH' in content:
                msg = CryptoMessage(
                    platform='telegram',
                    channel_id=f'@channel_{i % 5}',
                    channel_name=f'CryptoSignals{i % 5}',
                    message_id=f'telegram_{i}',
                    author_id=f'tg_user_{i}',
                    author_name=f'@Expert{i}',
                    content=content,
                    timestamp=datetime.now() - timedelta(hours=i % hours_back),
                    mentioned_tickers=[symbol],
                    author_credibility=0.6 + (i % 8) * 0.05  # Varying credibility
                )
                messages.append(msg)
        
        return messages
    
    async def _filter_english_messages(self, messages: List[CryptoMessage]) -> List[CryptoMessage]:
        """Filter for English messages using language detection"""
        english_messages = []
        
        for message in messages:
            try:
                # Language detection (simulated - replace with fasttext)
                if FASTTEXT_AVAILABLE:
                    # predictions = self.language_detector.predict(message.content, k=1)
                    # language = predictions[0][0].replace('__label__', '')
                    language = 'en'  # Simulated
                else:
                    # Simple heuristic for English detection
                    english_words = ['the', 'and', 'or', 'to', 'of', 'in', 'for', 'with', 'on', 'at']
                    content_lower = message.content.lower()
                    english_count = sum(1 for word in english_words if word in content_lower)
                    language = 'en' if english_count >= 2 else 'other'
                
                if language == 'en':
                    message.language = language
                    english_messages.append(message)
                    
            except Exception as e:
                logger.error(f"Error detecting language for message {message.message_id}: {e}")
                # Include message if language detection fails
                english_messages.append(message)
        
        return english_messages
    
    async def _deduplicate_messages(self, messages: List[CryptoMessage]) -> List[CryptoMessage]:
        """Deduplicate messages using MinHash and cosine similarity"""
        if not messages:
            return messages
            
        try:
            # Create embeddings for similarity comparison
            if SENTENCE_TRANSFORMERS_AVAILABLE and self.embeddings_model:
                contents = [msg.content for msg in messages]
                embeddings = self.embeddings_model.encode(contents)
                
                # Find duplicates using cosine similarity
                similarity_threshold = 0.9
                to_remove = set()
                
                for i in range(len(embeddings)):
                    if i in to_remove:
                        continue
                    for j in range(i + 1, len(embeddings)):
                        if j in to_remove:
                            continue
                        
                        similarity = cosine_similarity([embeddings[i]], [embeddings[j]])[0][0]
                        if similarity > similarity_threshold:
                            # Mark the later message as duplicate
                            messages[j].is_duplicate = True
                            to_remove.add(j)
                
                # Filter out duplicates
                deduplicated = [msg for i, msg in enumerate(messages) if i not in to_remove]
                
            else:
                # Fallback: simple content hash deduplication
                seen_hashes = set()
                deduplicated = []
                
                for message in messages:
                    content_hash = hashlib.md5(message.content.lower().encode()).hexdigest()
                    if content_hash not in seen_hashes:
                        seen_hashes.add(content_hash)
                        deduplicated.append(message)
                    else:
                        message.is_duplicate = True
            
            logger.info(f"Deduplication: {len(messages)} → {len(deduplicated)} messages")
            return deduplicated
            
        except Exception as e:
            logger.error(f"Error in deduplication: {e}")
            return messages
    
    async def _filter_content_quality(self, messages: List[CryptoMessage]) -> List[CryptoMessage]:
        """Filter out toxic and spam messages"""
        clean_messages = []
        
        for message in messages:
            try:
                # Toxicity detection
                if 'toxicity' in self.models:
                    toxicity_result = self.models['toxicity'](message.content)[0]
                    message.toxicity_score = toxicity_result['score'] if toxicity_result['label'] == 'TOXIC' else 0.0
                else:
                    # Simple toxicity heuristic
                    toxic_words = ['scam', 'rug', 'ponzi', 'shit', 'dump it', 'exit scam']
                    message.toxicity_score = sum(0.2 for word in toxic_words if word in message.content.lower())
                
                # Spam detection
                if 'spam' in self.models:
                    spam_result = self.models['spam'](message.content)[0]
                    message.spam_score = spam_result['score'] if spam_result['label'] == 'SPAM' else 0.0
                else:
                    # Simple spam heuristic
                    spam_indicators = ['join now', 'click here', 'guaranteed profit', 'risk free']
                    message.spam_score = sum(0.25 for indicator in spam_indicators if indicator in message.content.lower())
                
                # Filter based on quality scores
                if message.toxicity_score < 0.7 and message.spam_score < 0.7:
                    clean_messages.append(message)
                    
            except Exception as e:
                logger.error(f"Error filtering message quality: {e}")
                # Include message if filtering fails
                clean_messages.append(message)
        
        return clean_messages
    
    # B. ENTITY/INTENT EXTRACTION
    async def extract_crypto_entities(self, messages: List[CryptoMessage]) -> List[CryptoMessage]:
        """
        Step B: Extract crypto entities and intents from messages
        """
        try:
            for message in messages:
                # Extract tickers
                message.mentioned_tickers = self._extract_tickers(message.content)
                
                # Extract targets and horizons
                message.extracted_targets = self._extract_targets_and_horizons(message.content)
                
                # Analyze sentiment
                message.sentiment_scores = await self._analyze_message_sentiment(message.content)
                
                # Analyze stance for each mentioned ticker
                message.stance_scores = await self._analyze_stance(message.content, message.mentioned_tickers)
                
                # Analyze emotions
                message.emotion_scores = await self._analyze_emotions(message.content)
            
            return messages
            
        except Exception as e:
            logger.error(f"Error in entity extraction: {e}")
            return messages
    
    def _extract_tickers(self, content: str) -> List[str]:
        """Extract cryptocurrency tickers from message content"""
        tickers = set()
        
        try:
            # Apply ticker patterns
            for pattern in self.ticker_patterns:
                matches = re.findall(pattern, content.upper())
                for match in matches:
                    if match in self.crypto_tickers:
                        tickers.add(match)
            
            # Also check for common crypto names
            crypto_names = {
                'BITCOIN': 'BTC', 'ETHEREUM': 'ETH', 'CARDANO': 'ADA', 'SOLANA': 'SOL',
                'POLKADOT': 'DOT', 'CHAINLINK': 'LINK', 'POLYGON': 'MATIC', 'AVALANCHE': 'AVAX',
                'DOGECOIN': 'DOGE', 'SHIBA': 'SHIB', 'UNISWAP': 'UNI'
            }
            
            content_upper = content.upper()
            for name, ticker in crypto_names.items():
                if name in content_upper:
                    tickers.add(ticker)
            
            return list(tickers)
            
        except Exception as e:
            logger.error(f"Error extracting tickers: {e}")
            return []
    
    def _extract_targets_and_horizons(self, content: str) -> List[Dict[str, Any]]:
        """Extract price targets and time horizons from message content"""
        targets = []
        
        try:
            # Target patterns
            target_patterns = [
                r'target[:\s]*\$?(\d+(?:,\d+)*(?:\.\d+)?)[k]?',  # target $5000 or target 5k
                r'(\d+(?:\.\d+)?)[x]\s*in\s*(\d+)\s*(day|week|month|year)s?',  # 3x in 2 weeks
                r'reach\s*\$?(\d+(?:,\d+)*(?:\.\d+)?)[k]?',  # reach $5000
                r'hit\s*\$?(\d+(?:,\d+)*(?:\.\d+)?)[k]?',    # hit $5000
                r'(\d+(?:\.\d+)?)[x]\s*by\s*(\w+)',  # 2x by December
            ]
            
            for pattern in target_patterns:
                matches = re.findall(pattern, content.lower())
                for match in matches:
                    if isinstance(match, tuple):
                        if len(match) >= 2:
                            targets.append({
                                'target_value': match[0],
                                'timeframe': match[1],
                                'unit': match[2] if len(match) > 2 else 'unknown'
                            })
                    else:
                        targets.append({
                            'target_value': match,
                            'timeframe': 'unspecified',
                            'unit': 'price'
                        })
            
            return targets
            
        except Exception as e:
            logger.error(f"Error extracting targets: {e}")
            return []
    
    async def _analyze_message_sentiment(self, content: str) -> Dict[str, float]:
        """Analyze sentiment using multiple models"""
        sentiment_scores = {}
        
        try:
            # Financial sentiment
            if 'finbert' in self.models:
                finbert_result = self.models['finbert'](content)[0]
                sentiment_scores['finbert'] = {
                    'label': finbert_result['label'],
                    'score': finbert_result['score']
                }
            
            # General sentiment
            if 'xlm_sentiment' in self.models:
                xlm_result = self.models['xlm_sentiment'](content)[0]
                sentiment_scores['xlm_sentiment'] = {
                    'label': xlm_result['label'],
                    'score': xlm_result['score']
                }
            
            # Multilingual intensity
            if 'multilingual_sentiment' in self.models:
                multi_result = self.models['multilingual_sentiment'](content)[0]
                sentiment_scores['multilingual'] = {
                    'stars': int(multi_result['label'].split()[0]),
                    'score': multi_result['score']
                }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
        
        return sentiment_scores
    
    async def _analyze_stance(self, content: str, tickers: List[str]) -> Dict[str, Dict[str, float]]:
        """Analyze stance (bullish/bearish) for each mentioned ticker"""
        stance_scores = {}
        
        try:
            if 'nli' in self.models and tickers:
                for ticker in tickers:
                    # Create hypothesis for stance detection
                    bullish_hypothesis = f"{ticker} will go up"
                    bearish_hypothesis = f"{ticker} will go down"
                    
                    # Check bullish stance
                    bullish_result = self.models['nli'](f"{content} {bullish_hypothesis}")[0]
                    bearish_result = self.models['nli'](f"{content} {bearish_hypothesis}")[0]
                    
                    bullish_score = bullish_result['score'] if bullish_result['label'] == 'ENTAILMENT' else 0.0
                    bearish_score = bearish_result['score'] if bearish_result['label'] == 'ENTAILMENT' else 0.0
                    
                    stance_scores[ticker] = {
                        'bullish': bullish_score,
                        'bearish': bearish_score,
                        'net_stance': bullish_score - bearish_score
                    }
            
        except Exception as e:
            logger.error(f"Error analyzing stance: {e}")
        
        return stance_scores
    
    async def _analyze_emotions(self, content: str) -> Dict[str, float]:
        """Analyze emotions for hype-fear index calculation"""
        emotion_scores = {}
        
        try:
            if 'emotion' in self.models:
                emotion_result = self.models['emotion'](content)[0]
                emotion_scores = {
                    'joy': 0.0, 'anger': 0.0, 'fear': 0.0, 
                    'sadness': 0.0, 'surprise': 0.0, 'disgust': 0.0, 'neutral': 0.0
                }
                
                # Map result to our emotion categories
                label = emotion_result['label'].lower()
                score = emotion_result['score']
                
                if label in emotion_scores:
                    emotion_scores[label] = score
                
                # Calculate hype-fear index
                hype_emotions = emotion_scores['joy'] + emotion_scores['surprise']
                fear_emotions = emotion_scores['fear'] + emotion_scores['sadness']
                emotion_scores['hype_fear_index'] = hype_emotions - fear_emotions
            
        except Exception as e:
            logger.error(f"Error analyzing emotions: {e}")
        
        return emotion_scores
    
    # C. TURN TEXT INTO NUMERIC FEATURES
    async def create_numeric_features(self, messages: List[CryptoMessage], symbol: str) -> Dict[str, pd.DataFrame]:
        """
        Step C: Convert text messages into numeric features for time buckets
        """
        try:
            features_by_bucket = {}
            
            for bucket in self.time_buckets:
                bucket_minutes = self._bucket_to_minutes(bucket)
                features_df = await self._create_bucket_features(messages, symbol, bucket_minutes)
                features_by_bucket[bucket] = features_df
            
            return features_by_bucket
            
        except Exception as e:
            logger.error(f"Error creating numeric features: {e}")
            return {}
    
    def _bucket_to_minutes(self, bucket: str) -> int:
        """Convert bucket string to minutes"""
        if bucket == '15m':
            return 15
        elif bucket == '1h':
            return 60
        elif bucket == '4h':
            return 240
        elif bucket == '1d':
            return 1440
        else:
            return 60  # Default to 1 hour
    
    async def _create_bucket_features(self, messages: List[CryptoMessage], symbol: str, bucket_minutes: int) -> pd.DataFrame:
        """Create features for a specific time bucket"""
        try:
            # Group messages by time buckets
            now = datetime.now()
            bucket_data = []
            
            # Create time buckets going back
            for i in range(self.lookback_hours // (bucket_minutes // 60)):
                bucket_start = now - timedelta(minutes=(i + 1) * bucket_minutes)
                bucket_end = now - timedelta(minutes=i * bucket_minutes)
                
                # Filter messages for this bucket
                bucket_messages = [
                    msg for msg in messages 
                    if bucket_start <= msg.timestamp <= bucket_end and symbol in msg.mentioned_tickers
                ]
                
                if bucket_messages:
                    features = await self._calculate_bucket_features(bucket_messages, symbol)
                    features['timestamp'] = bucket_end
                    features['bucket'] = f"{bucket_minutes}m"
                    bucket_data.append(features)
            
            return pd.DataFrame(bucket_data)
            
        except Exception as e:
            logger.error(f"Error creating bucket features: {e}")
            return pd.DataFrame()
    
    async def _calculate_bucket_features(self, bucket_messages: List[CryptoMessage], symbol: str) -> Dict[str, float]:
        """Calculate numeric features for a time bucket"""
        try:
            if not bucket_messages:
                return self._get_empty_features()
            
            features = {}
            
            # Basic volume features
            features['msg_count'] = len(bucket_messages)
            features['unique_authors'] = len(set(msg.author_id for msg in bucket_messages))
            features['msg_velocity'] = len(bucket_messages)  # messages per bucket
            
            # Sentiment features
            sentiment_scores = []
            bullish_count = 0
            bearish_count = 0
            
            for msg in bucket_messages:
                if msg.sentiment_scores:
                    # FinBERT sentiment
                    if 'finbert' in msg.sentiment_scores:
                        finbert = msg.sentiment_scores['finbert']
                        if finbert['label'] == 'positive':
                            sentiment_scores.append(finbert['score'])
                            bullish_count += 1
                        elif finbert['label'] == 'negative':
                            sentiment_scores.append(-finbert['score'])
                            bearish_count += 1
                        else:
                            sentiment_scores.append(0.0)
                
                # Stance analysis for this symbol
                if msg.stance_scores and symbol in msg.stance_scores:
                    stance = msg.stance_scores[symbol]
                    if stance['net_stance'] > 0.1:
                        bullish_count += 1
                    elif stance['net_stance'] < -0.1:
                        bearish_count += 1
            
            # Calculate sentiment features
            features['sentiment_ema'] = np.mean(sentiment_scores) if sentiment_scores else 0.0
            features['sentiment_std'] = np.std(sentiment_scores) if len(sentiment_scores) > 1 else 0.0
            features['bullish_ratio'] = bullish_count / len(bucket_messages) if bucket_messages else 0.0
            features['bearish_ratio'] = bearish_count / len(bucket_messages) if bucket_messages else 0.0
            features['stance_bullish_pct'] = (bullish_count / len(bucket_messages)) * 100 if bucket_messages else 50.0
            
            # Emotion features (hype-fear index)
            hype_scores = []
            fear_scores = []
            
            for msg in bucket_messages:
                if msg.emotion_scores:
                    hype = msg.emotion_scores.get('joy', 0) + msg.emotion_scores.get('surprise', 0)
                    fear = msg.emotion_scores.get('fear', 0) + msg.emotion_scores.get('sadness', 0)
                    hype_scores.append(hype)
                    fear_scores.append(fear)
            
            features['hype_index'] = np.mean(hype_scores) if hype_scores else 0.0
            features['fear_index'] = np.mean(fear_scores) if fear_scores else 0.0
            features['hype_fear_index'] = features['hype_index'] - features['fear_index']
            
            # Author credibility features
            credibility_scores = [msg.author_credibility for msg in bucket_messages]
            features['avg_credibility'] = np.mean(credibility_scores) if credibility_scores else 0.5
            features['credibility_weighted_sentiment'] = features['sentiment_ema'] * features['avg_credibility']
            
            # Content quality features
            features['avg_toxicity'] = np.mean([msg.toxicity_score for msg in bucket_messages])
            features['avg_spam_score'] = np.mean([msg.spam_score for msg in bucket_messages])
            features['quality_score'] = 1.0 - (features['avg_toxicity'] + features['avg_spam_score']) / 2
            
            return features
            
        except Exception as e:
            logger.error(f"Error calculating bucket features: {e}")
            return self._get_empty_features()
    
    def _get_empty_features(self) -> Dict[str, float]:
        """Return empty feature set for buckets with no data"""
        return {
            'msg_count': 0, 'unique_authors': 0, 'msg_velocity': 0,
            'sentiment_ema': 0.0, 'sentiment_std': 0.0, 'bullish_ratio': 0.0, 'bearish_ratio': 0.0,
            'stance_bullish_pct': 50.0, 'hype_index': 0.0, 'fear_index': 0.0, 'hype_fear_index': 0.0,
            'avg_credibility': 0.5, 'credibility_weighted_sentiment': 0.0,
            'avg_toxicity': 0.0, 'avg_spam_score': 0.0, 'quality_score': 1.0
        }
    
    # ENHANCED PREDICTION METHOD
    async def generate_enhanced_prediction(self, symbol: str, timeframe_days: int) -> Dict[str, Any]:
        """
        Generate enhanced prediction using complete signal stack
        """
        try:
            logger.info(f"Generating enhanced prediction for {symbol} over {timeframe_days} days")
            
            # Step A: Ingest and clean
            messages = await self.ingest_and_clean_messages(symbol, hours_back=24)
            
            # Step B: Extract entities and intents
            processed_messages = await self.extract_crypto_entities(messages)
            
            # Step C: Create numeric features
            features_by_bucket = await self.create_numeric_features(processed_messages, symbol)
            
            # Combine features from all time buckets
            combined_features = self._combine_bucket_features(features_by_bucket)
            
            # Generate prediction summary
            prediction_summary = self._generate_prediction_summary(
                symbol, timeframe_days, combined_features, processed_messages
            )
            
            return prediction_summary
            
        except Exception as e:
            logger.error(f"Error generating enhanced prediction: {e}")
            return {
                'symbol': symbol,
                'timeframe_days': timeframe_days,
                'error': str(e),
                'prediction': 'Unable to generate prediction'
            }
    
    def _combine_bucket_features(self, features_by_bucket: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """Combine features from different time buckets"""
        combined = {}
        
        try:
            for bucket, df in features_by_bucket.items():
                if not df.empty:
                    # Take most recent values for each bucket
                    latest_features = df.iloc[-1] if len(df) > 0 else {}
                    
                    for feature, value in latest_features.items():
                        if feature not in ['timestamp', 'bucket']:
                            combined[f"{bucket}_{feature}"] = value
            
            return combined
            
        except Exception as e:
            logger.error(f"Error combining bucket features: {e}")
            return {}
    
    def _generate_prediction_summary(self, symbol: str, timeframe_days: int, 
                                   features: Dict[str, float], messages: List[CryptoMessage]) -> Dict[str, Any]:
        """Generate final prediction summary with social sentiment"""
        try:
            # Calculate overall sentiment
            sentiment_indicators = [v for k, v in features.items() if 'sentiment' in k]
            overall_sentiment = np.mean(sentiment_indicators) if sentiment_indicators else 0.0
            
            # Calculate hype factor
            hype_indicators = [v for k, v in features.items() if 'hype' in k]
            hype_factor = np.mean(hype_indicators) if hype_indicators else 0.0
            
            # Calculate activity level
            activity_indicators = [v for k, v in features.items() if 'msg_count' in k or 'velocity' in k]
            activity_level = np.mean(activity_indicators) if activity_indicators else 0.0
            
            # Generate prediction multiplier based on social signals
            base_multiplier = 1.0
            
            # Sentiment adjustment
            if overall_sentiment > 0.3:
                base_multiplier += 0.2  # Strong positive sentiment
            elif overall_sentiment > 0.1:
                base_multiplier += 0.1  # Moderate positive sentiment
            elif overall_sentiment < -0.3:
                base_multiplier -= 0.2  # Strong negative sentiment
            elif overall_sentiment < -0.1:
                base_multiplier -= 0.1  # Moderate negative sentiment
            
            # Hype adjustment
            if hype_factor > 0.3:
                base_multiplier *= 1.15  # High hype amplification
            elif hype_factor > 0.1:
                base_multiplier *= 1.08  # Moderate hype amplification
            
            # Activity adjustment
            if activity_level > 10:
                base_multiplier *= 1.1  # High activity boost
            elif activity_level > 5:
                base_multiplier *= 1.05  # Moderate activity boost
            
            # Time decay for short-term predictions
            if timeframe_days <= 7:
                base_multiplier *= 1.1  # Social sentiment more impactful short-term
            
            # Generate confidence level
            message_count = len(messages)
            if message_count >= 50:
                confidence = 'high'
            elif message_count >= 20:
                confidence = 'medium'
            else:
                confidence = 'low'
            
            # Calculate probability ranges
            if base_multiplier >= 1.5:
                probability_up = min(0.8, 0.4 + (base_multiplier - 1.0) * 0.4)
            elif base_multiplier >= 1.1:
                probability_up = 0.6
            elif base_multiplier <= 0.8:
                probability_up = 0.2
            else:
                probability_up = 0.5
            
            return {
                'symbol': symbol,
                'timeframe_days': timeframe_days,
                'expected_multiplier': base_multiplier,
                'probability_up': probability_up,
                'confidence': confidence,
                'social_sentiment': {
                    'overall_sentiment': overall_sentiment,
                    'hype_factor': hype_factor,
                    'activity_level': activity_level,
                    'message_count': message_count,
                    'bullish_percentage': features.get('1h_bullish_ratio', 0.5) * 100,
                    'quality_score': features.get('1h_quality_score', 1.0)
                },
                'features': features,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating prediction summary: {e}")
            return {
                'symbol': symbol,
                'error': str(e),
                'expected_multiplier': 1.0
            }
