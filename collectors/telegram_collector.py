"""
Telegram Data Collector
Collects messages from Telegram channels for sentiment analysis
"""

import asyncio
import hashlib
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from django.utils import timezone
from django.conf import settings

try:
    from telethon import TelegramClient
    from telethon.errors import SessionPasswordNeededError
    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False
    logger.warning("Telethon not available for Telegram collection")

from .models import RawMessage
from .quality_control import QualityController

logger = logging.getLogger(__name__)


class TelegramCollector:
    """
    Collects messages from Telegram channels
    """
    
    def __init__(self, api_id: str = None, api_hash: str = None):
        self.api_id = api_id or getattr(settings, 'TELEGRAM_API_ID', None)
        self.api_hash = api_hash or getattr(settings, 'TELEGRAM_API_HASH', None)
        self.client = None
        self.quality_controller = QualityController()
        
        # Target channels/groups for crypto discussion
        self.target_channels = [
            # Add your target Telegram channel usernames here
            # Example: '@cryptonews', '@ethereumtrading'
            '@cryptonews',
            '@ethereum',
            '@bitcoin',
            '@defi',
        ]
        
        # Crypto-related keywords
        self.crypto_keywords = [
            'eth', 'ethereum', 'btc', 'bitcoin', 'crypto', 'cryptocurrency',
            'defi', 'nft', 'web3', 'blockchain', 'altcoin', 'hodl', 'moon',
            'pump', 'dump', 'bull', 'bear', 'rekt', 'diamond hands', 'ape',
            'lambo', 'wagmi', 'ngmi', 'fud', 'fomo', 'dyor'
        ]
    
    async def setup_client(self):
        """Setup Telegram client"""
        if not TELETHON_AVAILABLE:
            logger.error("Telethon not available")
            return False
        
        if not self.api_id or not self.api_hash:
            logger.warning("Telegram API credentials not configured")
            return False
        
        try:
            self.client = TelegramClient('crypto_collector', self.api_id, self.api_hash)
            await self.client.start()
            
            if not await self.client.is_user_authorized():
                logger.warning("Telegram client not authorized")
                return False
            
            logger.info("Telegram collector connected successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error setting up Telegram client: {e}")
            return False
    
    def is_crypto_related(self, text: str) -> bool:
        """Check if message is crypto-related"""
        if not text:
            return False
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.crypto_keywords)
    
    def generate_content_hash(self, text: str) -> str:
        """Generate hash for deduplication"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    
    async def process_message(self, message, channel_name: str):
        """Process a Telegram message"""
        try:
            # Skip empty messages
            if not message.text:
                return
            
            # Skip if not crypto-related
            if not self.is_crypto_related(message.text):
                return
            
            # Quality control
            quality_result = await self.quality_controller.check_message(message.text)
            
            if not quality_result['passes_quality']:
                logger.debug(f"Message failed quality control: {quality_result['reason']}")
                return
            
            # Check for duplicates
            content_hash = self.generate_content_hash(message.text)
            if RawMessage.objects.filter(content_hash=content_hash).exists():
                logger.debug("Duplicate message detected, skipping")
                return
            
            # Store message
            raw_message = RawMessage.objects.create(
                source='telegram',
                channel=channel_name,
                message_id=str(message.id),
                timestamp=timezone.make_aware(message.date),
                text=message.text,
                author=f"user_{message.from_id.user_id}" if message.from_id else "unknown",
                meta={
                    'message_id': message.id,
                    'from_id': message.from_id.user_id if message.from_id else None,
                    'reply_to': message.reply_to_msg_id,
                    'forwards': message.forwards,
                    'views': message.views,
                    'edit_date': message.edit_date.isoformat() if message.edit_date else None,
                },
                language=quality_result['language'],
                is_spam=quality_result['is_spam'],
                is_toxic=quality_result['is_toxic'],
                quality_score=quality_result['quality_score'],
                content_hash=content_hash,
            )
            
            logger.info(f"Stored Telegram message: {raw_message.id}")
            
        except Exception as e:
            logger.error(f"Error processing Telegram message: {e}")
    
    async def collect_from_channel(self, channel_username: str, hours_back: int = 24) -> int:
        """
        Collect messages from a specific channel
        """
        if not self.client:
            if not await self.setup_client():
                return 0
        
        collected_count = 0
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        try:
            entity = await self.client.get_entity(channel_username)
            logger.info(f"Collecting from Telegram channel: {entity.title}")
            
            async for message in self.client.iter_messages(
                entity,
                offset_date=cutoff_time,
                limit=1000
            ):
                await self.process_message(message, entity.title or channel_username)
                collected_count += 1
                
                # Rate limiting
                await asyncio.sleep(0.1)
            
        except Exception as e:
            logger.error(f"Error collecting from channel {channel_username}: {e}")
        
        return collected_count
    
    async def collect_all_channels(self, hours_back: int = 1) -> Dict:
        """
        Collect from all target channels
        """
        total_collected = 0
        channel_results = {}
        
        for channel_username in self.target_channels:
            try:
                count = await self.collect_from_channel(channel_username, hours_back)
                channel_results[channel_username] = count
                total_collected += count
                
            except Exception as e:
                logger.error(f"Error collecting from {channel_username}: {e}")
                channel_results[channel_username] = 0
        
        return {
            'total_collected': total_collected,
            'channel_results': channel_results,
            'timestamp': timezone.now().isoformat(),
        }
    
    async def close(self):
        """Close Telegram client"""
        if self.client:
            await self.client.disconnect()


class TelegramCollectorService:
    """
    Service wrapper for Telegram collection
    """
    
    def __init__(self):
        self.collector = TelegramCollector()
    
    async def collect_messages(self, hours_back: int = 1) -> Dict:
        """
        Collect messages and return summary
        """
        try:
            result = await self.collector.collect_all_channels(hours_back)
            
            return {
                'success': True,
                'messages_collected': result['total_collected'],
                'channel_results': result['channel_results'],
                'hours_back': hours_back,
                'timestamp': result['timestamp'],
            }
            
        except Exception as e:
            logger.error(f"Telegram collection error: {e}")
            return {
                'success': False,
                'error': str(e),
                'messages_collected': 0,
            }
        finally:
            await self.collector.close()
    
    def get_recent_stats(self, hours_back: int = 24) -> Dict:
        """
        Get statistics for recent Telegram messages
        """
        cutoff_time = timezone.now() - timedelta(hours=hours_back)
        
        messages = RawMessage.objects.filter(
            source='telegram',
            timestamp__gte=cutoff_time,
            is_processed=True
        )
        
        return {
            'total_messages': messages.count(),
            'unique_channels': messages.values('channel').distinct().count(),
            'unique_authors': messages.values('author').distinct().count(),
            'avg_quality_score': messages.aggregate(
                avg_quality=models.Avg('quality_score')
            )['avg_quality'] or 0,
            'spam_rate': messages.filter(is_spam=True).count() / max(messages.count(), 1),
            'toxic_rate': messages.filter(is_toxic=True).count() / max(messages.count(), 1),
        }
