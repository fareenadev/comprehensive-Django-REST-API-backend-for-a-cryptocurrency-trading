"""
Quality Control System for Message Processing
Handles language detection, spam filtering, and deduplication
"""

import re
import logging
from typing import Dict, List
import hashlib

logger = logging.getLogger(__name__)

# Try to import language detection
try:
    import fasttext
    FASTTEXT_AVAILABLE = True
except ImportError:
    FASTTEXT_AVAILABLE = False
    logger.warning("FastText not available for language detection")


class QualityController:
    """
    Controls message quality with various filters
    """
    
    def __init__(self):
        self.language_model = None
        self.setup_language_detection()
        
        # Spam patterns
        self.spam_patterns = [
            r'(?i)join\s+my\s+(channel|group|discord)',
            r'(?i)free\s+(money|crypto|bitcoin|eth)',
            r'(?i)(pump|dump)\s+group',
            r'(?i)guaranteed\s+(profit|returns)',
            r'(?i)click\s+here',
            r'(?i)dm\s+me',
            r'(?i)private\s+message',
            r'(?i)\$\d+\s+in\s+\d+\s+(days|hours)',
            r'(?i)100%\s+(sure|guaranteed)',
            r'(?i)insider\s+(info|trading)',
        ]
        
        # Toxic patterns
        self.toxic_patterns = [
            r'(?i)(fuck|shit|damn|hell)',
            r'(?i)(retard|idiot|stupid|moron)',
            r'(?i)(scam|rugpull|ponzi)',
            r'(?i)(kill\s+yourself|kys)',
        ]
        
        # Low quality patterns
        self.low_quality_patterns = [
            r'^[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]*$',  # Only symbols
            r'^(.)\1{10,}$',  # Repeated characters
            r'(?i)^(lol|lmao|rofl|omg|wtf|fml)$',  # Only internet slang
            r'^[0-9\s]+$',  # Only numbers
        ]
    
    def setup_language_detection(self):
        """Setup language detection model"""
        if not FASTTEXT_AVAILABLE:
            return
        
        try:
            # In production, download the fasttext language detection model
            # For now, we'll use a simple heuristic
            pass
        except Exception as e:
            logger.error(f"Error setting up language detection: {e}")
    
    def detect_language(self, text: str) -> str:
        """
        Detect message language
        """
        if not text:
            return 'unknown'
        
        # Simple heuristic language detection
        # In production, use fasttext lid.176
        
        # Check for common English words
        english_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
        text_lower = text.lower()
        english_count = sum(1 for word in english_words if word in text_lower)
        
        # Check for non-Latin characters
        non_latin_chars = len([c for c in text if ord(c) > 127])
        total_chars = len(text)
        
        if english_count >= 2 and (non_latin_chars / max(total_chars, 1)) < 0.3:
            return 'en'
        elif non_latin_chars / max(total_chars, 1) > 0.5:
            return 'non-latin'
        else:
            return 'unknown'
    
    def is_spam(self, text: str) -> bool:
        """
        Check if message is spam
        """
        if not text:
            return False
        
        # Check against spam patterns
        for pattern in self.spam_patterns:
            if re.search(pattern, text):
                return True
        
        # Check for excessive capitalization
        if len(text) > 20:
            caps_ratio = sum(1 for c in text if c.isupper()) / len(text)
            if caps_ratio > 0.7:
                return True
        
        # Check for excessive repetition
        if len(set(text.lower().split())) < len(text.split()) * 0.3:
            return True
        
        return False
    
    def is_toxic(self, text: str) -> bool:
        """
        Check if message is toxic
        """
        if not text:
            return False
        
        # Check against toxic patterns
        for pattern in self.toxic_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def is_low_quality(self, text: str) -> bool:
        """
        Check if message is low quality
        """
        if not text:
            return True
        
        # Too short
        if len(text.strip()) < 3:
            return True
        
        # Too long (likely spam)
        if len(text) > 2000:
            return True
        
        # Check against low quality patterns
        for pattern in self.low_quality_patterns:
            if re.search(pattern, text):
                return True
        
        return False
    
    def calculate_quality_score(self, text: str, is_spam: bool, is_toxic: bool) -> float:
        """
        Calculate overall quality score (0-1)
        """
        if not text:
            return 0.0
        
        score = 1.0
        
        # Penalty for spam/toxic
        if is_spam:
            score *= 0.1
        if is_toxic:
            score *= 0.2
        
        # Penalty for low quality
        if self.is_low_quality(text):
            score *= 0.3
        
        # Bonus for good length
        text_length = len(text.strip())
        if 10 <= text_length <= 500:
            score *= 1.1
        elif text_length < 10:
            score *= 0.5
        
        # Bonus for crypto relevance
        crypto_mentions = sum(1 for keyword in self.crypto_keywords if keyword in text.lower())
        if crypto_mentions > 0:
            score *= min(1.5, 1.0 + crypto_mentions * 0.1)
        
        return min(1.0, max(0.0, score))
    
    async def check_message(self, text: str) -> Dict:
        """
        Comprehensive message quality check
        """
        if not text:
            return {
                'passes_quality': False,
                'reason': 'Empty message',
                'language': 'unknown',
                'is_spam': False,
                'is_toxic': False,
                'quality_score': 0.0,
            }
        
        # Detect language
        language = self.detect_language(text)
        
        # Quality checks
        is_spam = self.is_spam(text)
        is_toxic = self.is_toxic(text)
        is_low_quality = self.is_low_quality(text)
        
        # Calculate quality score
        quality_score = self.calculate_quality_score(text, is_spam, is_toxic)
        
        # Determine if passes quality
        passes_quality = (
            language == 'en' and
            not is_spam and
            not is_toxic and
            not is_low_quality and
            quality_score >= 0.3
        )
        
        # Determine reason if failed
        reason = None
        if not passes_quality:
            if language != 'en':
                reason = f'Non-English language: {language}'
            elif is_spam:
                reason = 'Detected as spam'
            elif is_toxic:
                reason = 'Detected as toxic'
            elif is_low_quality:
                reason = 'Low quality content'
            elif quality_score < 0.3:
                reason = f'Low quality score: {quality_score:.2f}'
        
        return {
            'passes_quality': passes_quality,
            'reason': reason,
            'language': language,
            'is_spam': is_spam,
            'is_toxic': is_toxic,
            'quality_score': quality_score,
        }


# Deduplication utilities
class MessageDeduplicator:
    """
    Handles message deduplication using content hashing and similarity
    """
    
    def __init__(self):
        pass
    
    def generate_minhash(self, text: str) -> str:
        """
        Generate MinHash for near-duplicate detection
        Simple implementation - in production use datasketch library
        """
        # Simple shingle-based hash
        shingles = self.get_shingles(text, k=3)
        return hashlib.md5(''.join(sorted(shingles)).encode()).hexdigest()
    
    def get_shingles(self, text: str, k: int = 3) -> List[str]:
        """
        Get k-shingles from text
        """
        text = re.sub(r'\s+', ' ', text.lower().strip())
        words = text.split()
        
        if len(words) < k:
            return [text]
        
        shingles = []
        for i in range(len(words) - k + 1):
            shingle = ' '.join(words[i:i+k])
            shingles.append(shingle)
        
        return shingles
    
    def is_near_duplicate(self, text1: str, text2: str, threshold: float = 0.8) -> bool:
        """
        Check if two texts are near duplicates
        """
        if not text1 or not text2:
            return False
        
        # Simple Jaccard similarity on shingles
        shingles1 = set(self.get_shingles(text1))
        shingles2 = set(self.get_shingles(text2))
        
        if not shingles1 or not shingles2:
            return False
        
        intersection = len(shingles1.intersection(shingles2))
        union = len(shingles1.union(shingles2))
        
        similarity = intersection / union if union > 0 else 0
        return similarity >= threshold
