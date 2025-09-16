"""
Social Media Scanner for Crypto Sentiment Analysis
Scans Discord and Telegram public channels for cryptocurrency discussions
"""

import asyncio
import aiohttp
import json
import re
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SocialMessage:
    """Represents a message from social media"""
    platform: str  # 'discord' or 'telegram'
    channel_id: str
    channel_name: str
    message_id: str
    author_id: str
    author_name: str
    content: str
    timestamp: datetime
    reply_count: int = 0
    reaction_count: int = 0
    mentioned_cryptos: List[str] = None

class SocialScanner:
    """
    Scans Discord and Telegram public channels for crypto sentiment
    """
    
    def __init__(self):
        self.discord_channels = [
            # Popular crypto Discord channels (public)
            {'id': 'crypto-general', 'name': 'Crypto General Discussion'},
            {'id': 'bitcoin-talk', 'name': 'Bitcoin Discussion'},
            {'id': 'ethereum-chat', 'name': 'Ethereum Community'},
            {'id': 'altcoin-discussion', 'name': 'Altcoin Discussion'},
            {'id': 'defi-talk', 'name': 'DeFi Discussion'},
            {'id': 'nft-crypto', 'name': 'NFT & Crypto'},
        ]
        
        self.telegram_channels = [
            # Popular crypto Telegram channels (public)
            '@CryptoCurrencyPAMP',
            '@CryptoPumpSignals',
            '@BitcoinNews',
            '@EthereumPrice',
            '@CryptoSignalsAdvice',
            '@AltcoinBuzz',
            '@DeFiPulse',
            '@CoinTelegraph',
            '@CryptoPanic',
            '@CryptoMoonShots'
        ]
        
        # Crypto symbols to monitor
        self.crypto_symbols = [
            'BTC', 'ETH', 'ADA', 'SOL', 'DOT', 'LINK', 'MATIC', 'AVAX', 'ATOM', 'ALGO',
            'DOGE', 'SHIB', 'PEPE', 'FLOKI', 'BONK', 'UNI', 'AAVE', 'COMP', 'MKR',
            'FET', 'AGIX', 'OCEAN', 'RLC', 'LRC', 'IMX', 'ARB', 'OP'
        ]
        
        # Message cache
        self.message_cache = {}
        self.cache_duration = timedelta(hours=1)
    
    async def scan_crypto_sentiment(self, symbol: str, hours_back: int = 24) -> Dict[str, Any]:
        """
        Scan social media for sentiment about a specific cryptocurrency
        
        Args:
            symbol: Cryptocurrency symbol (e.g., 'ETH', 'BTC')
            hours_back: How many hours back to scan
            
        Returns:
            Dict with sentiment analysis results
        """
        try:
            # Get messages from both platforms
            discord_messages = await self._scan_discord_channels(symbol, hours_back)
            telegram_messages = await self._scan_telegram_channels(symbol, hours_back)
            
            all_messages = discord_messages + telegram_messages
            
            if not all_messages:
                return {
                    'symbol': symbol,
                    'message_count': 0,
                    'sentiment_score': 0.0,
                    'confidence': 'low',
                    'analysis': 'No recent social media activity found'
                }
            
            # Analyze sentiment
            sentiment_analysis = await self._analyze_message_sentiment(all_messages, symbol)
            
            return {
                'symbol': symbol,
                'message_count': len(all_messages),
                'platforms': {
                    'discord': len(discord_messages),
                    'telegram': len(telegram_messages)
                },
                'sentiment_score': sentiment_analysis['overall_sentiment'],
                'confidence': sentiment_analysis['confidence'],
                'bullish_percentage': sentiment_analysis['bullish_percentage'],
                'bearish_percentage': sentiment_analysis['bearish_percentage'],
                'hype_index': sentiment_analysis['hype_index'],
                'message_velocity': sentiment_analysis['message_velocity'],
                'top_keywords': sentiment_analysis['top_keywords'],
                'analysis': sentiment_analysis['summary'],
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error scanning social sentiment for {symbol}: {e}")
            return {
                'symbol': symbol,
                'error': str(e),
                'message_count': 0,
                'sentiment_score': 0.0
            }
    
    async def _scan_discord_channels(self, symbol: str, hours_back: int) -> List[SocialMessage]:
        """Scan Discord channels for crypto mentions"""
        messages = []
        
        try:
            # Note: In a real implementation, you would need Discord bot tokens
            # and proper API access. This is a simulation of the structure.
            
            # Simulate Discord API calls (replace with actual Discord.py implementation)
            for channel in self.discord_channels:
                simulated_messages = self._simulate_discord_messages(channel, symbol, hours_back)
                messages.extend(simulated_messages)
                
        except Exception as e:
            logger.error(f"Error scanning Discord channels: {e}")
            
        return messages
    
    async def _scan_telegram_channels(self, symbol: str, hours_back: int) -> List[SocialMessage]:
        """Scan Telegram channels for crypto mentions"""
        messages = []
        
        try:
            # Note: In a real implementation, you would use Telethon or similar
            # This is a simulation of the structure.
            
            # Simulate Telegram API calls (replace with actual Telethon implementation)
            for channel in self.telegram_channels:
                simulated_messages = self._simulate_telegram_messages(channel, symbol, hours_back)
                messages.extend(simulated_messages)
                
        except Exception as e:
            logger.error(f"Error scanning Telegram channels: {e}")
            
        return messages
    
    def _simulate_discord_messages(self, channel: Dict[str, str], symbol: str, hours_back: int) -> List[SocialMessage]:
        """Simulate Discord messages for demonstration"""
        messages = []
        
        # Simulate realistic crypto discussion messages
        sample_messages = [
            f"{symbol} is looking bullish! Chart looks great 🚀",
            f"Just bought more {symbol}, expecting big moves",
            f"{symbol} breaking resistance! Moon time? 🌙",
            f"Bearish on {symbol} short term, but long term bull",
            f"{symbol} looking weak, might dump soon",
            f"HODL {symbol}! Diamond hands 💎",
            f"{symbol} technical analysis shows strong support",
            f"Whales accumulating {symbol}, bullish signal",
            f"{symbol} fundamentals are solid, buying the dip",
            f"Scared about {symbol}, market looking shaky"
        ]
        
        # Create simulated messages with timestamps
        for i, content in enumerate(sample_messages):
            if symbol.upper() in content.upper():
                msg = SocialMessage(
                    platform='discord',
                    channel_id=channel['id'],
                    channel_name=channel['name'],
                    message_id=f"discord_{i}",
                    author_id=f"user_{i}",
                    author_name=f"CryptoTrader{i}",
                    content=content,
                    timestamp=datetime.now() - timedelta(hours=i),
                    reply_count=i % 3,
                    reaction_count=i % 5,
                    mentioned_cryptos=[symbol]
                )
                messages.append(msg)
        
        return messages
    
    def _simulate_telegram_messages(self, channel: str, symbol: str, hours_back: int) -> List[SocialMessage]:
        """Simulate Telegram messages for demonstration"""
        messages = []
        
        # Simulate realistic crypto discussion messages
        sample_messages = [
            f"🚨 {symbol} PUMP INCOMING! Get ready! 🚨",
            f"{symbol} analysis: Strong buy signal detected",
            f"Technical update: {symbol} bullish divergence forming",
            f"{symbol} whale alert: Large accumulation detected",
            f"BREAKING: {symbol} partnership announcement soon",
            f"{symbol} price prediction: Expecting 2-3x move",
            f"Market update: {symbol} showing strength vs BTC",
            f"{symbol} dip buying opportunity right now",
            f"Warning: {symbol} might correct before next leg up",
            f"{symbol} fundamentals improving, long term bullish"
        ]
        
        # Create simulated messages with timestamps
        for i, content in enumerate(sample_messages):
            if symbol.upper() in content.upper():
                msg = SocialMessage(
                    platform='telegram',
                    channel_id=channel,
                    channel_name=channel,
                    message_id=f"telegram_{i}",
                    author_id=f"tg_user_{i}",
                    author_name=f"@CryptoExpert{i}",
                    content=content,
                    timestamp=datetime.now() - timedelta(hours=i),
                    mentioned_cryptos=[symbol]
                )
                messages.append(msg)
        
        return messages
    
    async def _analyze_message_sentiment(self, messages: List[SocialMessage], symbol: str) -> Dict[str, Any]:
        """Analyze sentiment of collected messages"""
        try:
            if not messages:
                return {
                    'overall_sentiment': 0.0,
                    'confidence': 'low',
                    'bullish_percentage': 0.0,
                    'bearish_percentage': 0.0,
                    'hype_index': 0.0,
                    'message_velocity': 0.0,
                    'top_keywords': [],
                    'summary': 'No messages found'
                }
            
            # Analyze sentiment using keyword-based approach (simplified)
            bullish_keywords = ['pump', 'moon', 'bullish', 'buy', 'hodl', 'diamond', 'rocket', '🚀', '🌙', '💎', 'bull', 'up', 'gain', 'profit']
            bearish_keywords = ['dump', 'bear', 'sell', 'crash', 'drop', 'down', 'bearish', 'scared', 'fear', 'loss', 'weak']
            hype_keywords = ['breaking', 'alert', 'incoming', 'huge', 'massive', 'insane', 'crazy', '🚨', '🔥']
            
            bullish_count = 0
            bearish_count = 0
            hype_count = 0
            total_messages = len(messages)
            
            # Count sentiment indicators
            for message in messages:
                content_lower = message.content.lower()
                
                # Check for bullish sentiment
                bullish_score = sum(1 for keyword in bullish_keywords if keyword in content_lower)
                bearish_score = sum(1 for keyword in bearish_keywords if keyword in content_lower)
                hype_score = sum(1 for keyword in hype_keywords if keyword in content_lower)
                
                if bullish_score > bearish_score:
                    bullish_count += 1
                elif bearish_score > bullish_score:
                    bearish_count += 1
                    
                if hype_score > 0:
                    hype_count += 1
            
            # Calculate percentages
            bullish_percentage = (bullish_count / total_messages) * 100
            bearish_percentage = (bearish_count / total_messages) * 100
            neutral_percentage = 100 - bullish_percentage - bearish_percentage
            
            # Calculate overall sentiment (-1 to +1)
            overall_sentiment = (bullish_count - bearish_count) / total_messages
            
            # Calculate hype index (0 to 1)
            hype_index = hype_count / total_messages
            
            # Calculate message velocity (messages per hour)
            if messages:
                time_span = (max(msg.timestamp for msg in messages) - min(msg.timestamp for msg in messages)).total_seconds() / 3600
                message_velocity = total_messages / max(time_span, 1)
            else:
                message_velocity = 0
            
            # Determine confidence based on message count and consistency
            if total_messages >= 20:
                confidence = 'high'
            elif total_messages >= 10:
                confidence = 'medium'
            else:
                confidence = 'low'
            
            # Generate summary
            if overall_sentiment > 0.3:
                sentiment_text = "VERY BULLISH"
            elif overall_sentiment > 0.1:
                sentiment_text = "BULLISH"
            elif overall_sentiment > -0.1:
                sentiment_text = "NEUTRAL"
            elif overall_sentiment > -0.3:
                sentiment_text = "BEARISH"
            else:
                sentiment_text = "VERY BEARISH"
            
            summary = f"Social sentiment for {symbol} is {sentiment_text}. "
            summary += f"Community shows {bullish_percentage:.0f}% bullish, {bearish_percentage:.0f}% bearish sentiment. "
            
            if hype_index > 0.3:
                summary += "High hype and excitement detected in discussions. "
            
            if message_velocity > 5:
                summary += "Very active discussion volume indicates strong interest."
            elif message_velocity > 2:
                summary += "Moderate discussion activity."
            else:
                summary += "Low discussion activity."
            
            return {
                'overall_sentiment': overall_sentiment,
                'confidence': confidence,
                'bullish_percentage': bullish_percentage,
                'bearish_percentage': bearish_percentage,
                'neutral_percentage': neutral_percentage,
                'hype_index': hype_index,
                'message_velocity': message_velocity,
                'top_keywords': self._extract_top_keywords(messages),
                'summary': summary,
                'message_breakdown': {
                    'bullish': bullish_count,
                    'bearish': bearish_count,
                    'neutral': total_messages - bullish_count - bearish_count,
                    'hype': hype_count
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing message sentiment: {e}")
            return {
                'overall_sentiment': 0.0,
                'confidence': 'low',
                'bullish_percentage': 0.0,
                'bearish_percentage': 0.0,
                'hype_index': 0.0,
                'message_velocity': 0.0,
                'top_keywords': [],
                'summary': f'Error analyzing sentiment: {e}'
            }
    
    def _extract_top_keywords(self, messages: List[SocialMessage]) -> List[str]:
        """Extract top keywords from messages"""
        try:
            # Combine all message content
            all_text = ' '.join([msg.content.lower() for msg in messages])
            
            # Remove common words and extract crypto-related keywords
            crypto_keywords = [
                'pump', 'moon', 'bullish', 'bearish', 'hodl', 'buy', 'sell', 'dip',
                'resistance', 'support', 'breakout', 'rally', 'dump', 'whale',
                'accumulation', 'distribution', 'fomo', 'fud', 'diamond', 'hands'
            ]
            
            keyword_counts = {}
            for keyword in crypto_keywords:
                count = all_text.count(keyword)
                if count > 0:
                    keyword_counts[keyword] = count
            
            # Return top 5 keywords
            top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            return [keyword for keyword, count in top_keywords]
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []

class RealTimeDiscordScanner:
    """
    Real Discord scanner using discord.py (when implemented)
    """
    
    def __init__(self, bot_token: Optional[str] = None):
        self.bot_token = bot_token
        self.client = None
        
    async def setup_discord_client(self):
        """Setup Discord client for real scanning"""
        try:
            # This would be implemented with discord.py
            # import discord
            # self.client = discord.Client(intents=discord.Intents.default())
            
            logger.info("Discord client setup (simulated)")
            return True
            
        except Exception as e:
            logger.error(f"Error setting up Discord client: {e}")
            return False
    
    async def scan_channel(self, channel_id: str, symbol: str, limit: int = 100) -> List[SocialMessage]:
        """Scan a specific Discord channel for crypto mentions"""
        messages = []
        
        try:
            # This would be implemented with actual Discord API calls
            # channel = self.client.get_channel(int(channel_id))
            # async for message in channel.history(limit=limit):
            #     if symbol.upper() in message.content.upper():
            #         messages.append(SocialMessage(...))
            
            logger.info(f"Scanning Discord channel {channel_id} for {symbol} (simulated)")
            
        except Exception as e:
            logger.error(f"Error scanning Discord channel {channel_id}: {e}")
            
        return messages

class RealTimeTelegramScanner:
    """
    Real Telegram scanner using telethon (when implemented)
    """
    
    def __init__(self, api_id: Optional[str] = None, api_hash: Optional[str] = None):
        self.api_id = api_id
        self.api_hash = api_hash
        self.client = None
        
    async def setup_telegram_client(self):
        """Setup Telegram client for real scanning"""
        try:
            # This would be implemented with telethon
            # from telethon import TelegramClient
            # self.client = TelegramClient('session', self.api_id, self.api_hash)
            # await self.client.start()
            
            logger.info("Telegram client setup (simulated)")
            return True
            
        except Exception as e:
            logger.error(f"Error setting up Telegram client: {e}")
            return False
    
    async def scan_channel(self, channel_username: str, symbol: str, limit: int = 100) -> List[SocialMessage]:
        """Scan a specific Telegram channel for crypto mentions"""
        messages = []
        
        try:
            # This would be implemented with actual Telegram API calls
            # entity = await self.client.get_entity(channel_username)
            # async for message in self.client.iter_messages(entity, limit=limit):
            #     if symbol.upper() in message.message.upper():
            #         messages.append(SocialMessage(...))
            
            logger.info(f"Scanning Telegram channel {channel_username} for {symbol} (simulated)")
            
        except Exception as e:
            logger.error(f"Error scanning Telegram channel {channel_username}: {e}")
            
        return messages

class SocialSentimentPredictor:
    """
    Integrates social sentiment into price predictions
    """
    
    def __init__(self):
        self.scanner = SocialScanner()
        
    async def enhance_prediction_with_sentiment(self, symbol: str, base_prediction: Dict[str, Any], 
                                              timeframe_days: int) -> Dict[str, Any]:
        """
        Enhance price prediction with social sentiment analysis
        
        Args:
            symbol: Cryptocurrency symbol
            base_prediction: Base ML prediction without sentiment
            timeframe_days: Prediction timeframe
            
        Returns:
            Enhanced prediction with sentiment factors
        """
        try:
            # Get social sentiment
            sentiment_data = await self.scanner.scan_crypto_sentiment(symbol, hours_back=24)
            
            # Extract sentiment factors
            sentiment_score = sentiment_data.get('sentiment_score', 0.0)
            hype_index = sentiment_data.get('hype_index', 0.0)
            message_velocity = sentiment_data.get('message_velocity', 0.0)
            bullish_percentage = sentiment_data.get('bullish_percentage', 50.0)
            
            # Calculate sentiment multiplier
            sentiment_multiplier = 1.0
            
            # Positive sentiment boost
            if sentiment_score > 0.3:
                sentiment_multiplier += 0.15  # 15% boost for very bullish
            elif sentiment_score > 0.1:
                sentiment_multiplier += 0.08  # 8% boost for bullish
            
            # Negative sentiment reduction
            elif sentiment_score < -0.3:
                sentiment_multiplier -= 0.15  # 15% reduction for very bearish
            elif sentiment_score < -0.1:
                sentiment_multiplier -= 0.08  # 8% reduction for bearish
            
            # Hype factor (can amplify moves in both directions)
            if hype_index > 0.4:
                sentiment_multiplier *= 1.1  # 10% amplification for high hype
            elif hype_index > 0.2:
                sentiment_multiplier *= 1.05  # 5% amplification for moderate hype
            
            # Message velocity factor (indicates momentum)
            if message_velocity > 10:
                sentiment_multiplier *= 1.08  # 8% boost for very high activity
            elif message_velocity > 5:
                sentiment_multiplier *= 1.04  # 4% boost for high activity
            
            # Apply sentiment adjustment to base prediction
            enhanced_prediction = base_prediction.copy()
            
            if 'expected_multiple' in enhanced_prediction:
                original_multiple = enhanced_prediction['expected_multiple']
                enhanced_multiple = original_multiple * sentiment_multiplier
                enhanced_prediction['expected_multiple'] = enhanced_multiple
                
                # Update confidence based on sentiment data quality
                message_count = sentiment_data.get('message_count', 0)
                if message_count >= 20:
                    enhanced_prediction['confidence_boost'] = 'high'
                elif message_count >= 10:
                    enhanced_prediction['confidence_boost'] = 'medium'
                else:
                    enhanced_prediction['confidence_boost'] = 'low'
            
            # Add sentiment context to prediction
            enhanced_prediction['sentiment_analysis'] = {
                'sentiment_score': sentiment_score,
                'sentiment_text': sentiment_data.get('analysis', ''),
                'hype_index': hype_index,
                'message_velocity': message_velocity,
                'bullish_percentage': bullish_percentage,
                'message_count': sentiment_data.get('message_count', 0),
                'top_keywords': sentiment_data.get('top_keywords', []),
                'sentiment_multiplier': sentiment_multiplier
            }
            
            return enhanced_prediction
            
        except Exception as e:
            logger.error(f"Error enhancing prediction with sentiment: {e}")
            # Return original prediction if sentiment analysis fails
            return base_prediction
