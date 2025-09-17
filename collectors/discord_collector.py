"""
Discord Data Collector
Collects messages from Discord channels for sentiment analysis
"""

import discord
import asyncio
import hashlib
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from django.utils import timezone
from django.conf import settings

from .models import RawMessage
from .quality_control import QualityController

logger = logging.getLogger(__name__)


class DiscordCollector:
    """
    Collects messages from Discord channels
    """
    
    def __init__(self, token: str = None):
        self.token = token or getattr(settings, 'DISCORD_BOT_TOKEN', None)
        self.client = None
        self.quality_controller = QualityController()
        
        # Target channels for crypto discussion
        self.target_channels = [
            # Add your target Discord channel IDs here
            # Example: 123456789012345678
        ]
        
        # Crypto-related keywords to filter messages
        self.crypto_keywords = [
            'eth', 'ethereum', 'btc', 'bitcoin', 'crypto', 'cryptocurrency',
            'defi', 'nft', 'web3', 'blockchain', 'altcoin', 'hodl', 'moon',
            'pump', 'dump', 'bull', 'bear', 'rekt', 'diamond hands'
        ]
    
    async def setup_client(self):
        """Setup Discord client"""
        if not self.token:
            logger.warning("Discord token not configured")
            return False
        
        intents = discord.Intents.default()
        intents.message_content = True
        self.client = discord.Client(intents=intents)
        
        @self.client.event
        async def on_ready():
            logger.info(f'Discord collector connected as {self.client.user}')
        
        @self.client.event
        async def on_message(message):
            await self.process_message(message)
        
        return True
    
    def is_crypto_related(self, text: str) -> bool:
        """Check if message is crypto-related"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.crypto_keywords)
    
    def generate_content_hash(self, text: str) -> str:
        """Generate hash for deduplication"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    
    async def process_message(self, message: discord.Message):
        """Process a Discord message"""
        try:
            # Skip bot messages and empty messages
            if message.author.bot or not message.content:
                return
            
            # Skip if not crypto-related
            if not self.is_crypto_related(message.content):
                return
            
            # Skip if channel not in target list (if specified)
            if self.target_channels and message.channel.id not in self.target_channels:
                return
            
            # Quality control
            quality_result = await self.quality_controller.check_message(message.content)
            
            if not quality_result['passes_quality']:
                logger.debug(f"Message failed quality control: {quality_result['reason']}")
                return
            
            # Check for duplicates
            content_hash = self.generate_content_hash(message.content)
            if RawMessage.objects.filter(content_hash=content_hash).exists():
                logger.debug("Duplicate message detected, skipping")
                return
            
            # Store message
            raw_message = RawMessage.objects.create(
                source='discord',
                channel=f"{message.guild.name}#{message.channel.name}" if message.guild else str(message.channel),
                message_id=str(message.id),
                timestamp=timezone.make_aware(message.created_at),
                text=message.content,
                author=str(message.author),
                meta={
                    'guild_id': message.guild.id if message.guild else None,
                    'channel_id': message.channel.id,
                    'author_id': message.author.id,
                    'mentions': [str(mention) for mention in message.mentions],
                    'attachments': len(message.attachments),
                },
                language=quality_result['language'],
                is_spam=quality_result['is_spam'],
                is_toxic=quality_result['is_toxic'],
                quality_score=quality_result['quality_score'],
                content_hash=content_hash,
            )
            
            logger.info(f"Stored Discord message: {raw_message.id}")
            
        except Exception as e:
            logger.error(f"Error processing Discord message: {e}")
    
    async def collect_historical_messages(self, hours_back: int = 24) -> int:
        """
        Collect historical messages from target channels
        """
        if not self.client:
            await self.setup_client()
        
        if not self.client:
            logger.error("Could not setup Discord client")
            return 0
        
        collected_count = 0
        cutoff_time = timezone.now() - timedelta(hours=hours_back)
        
        try:
            for channel_id in self.target_channels:
                try:
                    channel = self.client.get_channel(channel_id)
                    if not channel:
                        logger.warning(f"Could not access channel {channel_id}")
                        continue
                    
                    logger.info(f"Collecting from channel: {channel.name}")
                    
                    async for message in channel.history(
                        limit=1000,
                        after=cutoff_time.replace(tzinfo=None)
                    ):
                        await self.process_message(message)
                        collected_count += 1
                        
                        # Rate limiting
                        await asyncio.sleep(0.1)
                    
                except Exception as e:
                    logger.error(f"Error collecting from channel {channel_id}: {e}")
            
        except Exception as e:
            logger.error(f"Error in historical collection: {e}")
        
        return collected_count
    
    async def start_real_time_collection(self):
        """
        Start real-time message collection
        """
        if not await self.setup_client():
            return
        
        try:
            await self.client.start(self.token)
        except Exception as e:
            logger.error(f"Error starting Discord client: {e}")
    
    async def stop_collection(self):
        """Stop collection"""
        if self.client:
            await self.client.close()


class DiscordCollectorService:
    """
    Service wrapper for Discord collection
    """
    
    def __init__(self):
        self.collector = DiscordCollector()
    
    async def collect_messages(self, hours_back: int = 1) -> Dict:
        """
        Collect messages and return summary
        """
        try:
            count = await self.collector.collect_historical_messages(hours_back)
            
            return {
                'success': True,
                'messages_collected': count,
                'hours_back': hours_back,
                'timestamp': timezone.now().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"Discord collection error: {e}")
            return {
                'success': False,
                'error': str(e),
                'messages_collected': 0,
            }
    
    def get_recent_stats(self, hours_back: int = 24) -> Dict:
        """
        Get statistics for recent Discord messages
        """
        cutoff_time = timezone.now() - timedelta(hours=hours_back)
        
        messages = RawMessage.objects.filter(
            source='discord',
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
