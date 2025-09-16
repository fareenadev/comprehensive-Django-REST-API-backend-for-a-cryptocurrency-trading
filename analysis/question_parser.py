"""
Question Parser Module
Parses natural language questions about cryptocurrency investments
"""

import re
from typing import Dict, List, Tuple, Optional, Any
import logging

logger = logging.getLogger(__name__)


class QuestionParser:
    """
    Parses natural language questions to extract:
    - Cryptocurrency symbol
    - Target multiplier (e.g., 10x, 2x)
    - Timeframe (e.g., 1 year, 6 months)
    - Question type (will reach, what will be, when will reach)
    """
    
    def __init__(self):
        # Time period patterns
        self.time_patterns = {
            r'\b(\d+)\s*year[s]?\b': lambda x: int(x) * 365,
            r'\b(\d+)\s*month[s]?\b': lambda x: int(x) * 30,
            r'\b(\d+)\s*week[s]?\b': lambda x: int(x) * 7,
            r'\b(\d+)\s*day[s]?\b': lambda x: int(x),
            r'\b(\d+)\s*hour[s]?\b': lambda x: int(x) / 24,
            r'\b(\d+)\s*minute[s]?\b': lambda x: int(x) / (24 * 60),
            r'\b(\d+)\s*yr[s]?\b': lambda x: int(x) * 365,
            r'\b(\d+)\s*mo[s]?\b': lambda x: int(x) * 30,
            r'\b(\d+)\s*wk[s]?\b': lambda x: int(x) * 7,
            r'\b(\d+)\s*d\b': lambda x: int(x),
            r'\b(\d+)\s*h\b': lambda x: int(x) / 24,
            r'\b(\d+)\s*m\b': lambda x: int(x) / (24 * 60),
        }
        
        # Multiplier patterns
        self.multiplier_patterns = [
            r'(\d+(?:\.\d+)?)\s*x\b',  # 10x, 2.5x
            r'(\d+(?:\.\d+)?)\s*times\b',  # 10 times
            r'(\d+(?:\.\d+)?)\s*fold\b',  # 10 fold
            r'(\d+(?:\.\d+)?)\s*×\b',  # 10×
            r'(\d+(?:\.\d+)?)\s*multiplier\b',  # 10 multiplier
        ]
        
        # Question type patterns
        self.question_patterns = {
            'greeting': [
                r'^(hi|hello|hey)\s*$',
                r'^(who are you|what are you|what do you do)\s*$',
                r'^(how are you|how do you do)\s*$',
                r'^(thanks|thank you)\s*$',
                r'^(bye|goodbye|see you)\s*$',
                r'^(help|what can you do)\s*$',
                r'^(good morning|good afternoon|good evening)\s*$',
            ],
            'market_question': [
                r'tell\s+me\s+about\s+the\s+market',
                r'how\s+is\s+the\s+market',
                r'market\s+analysis',
                r'market\s+overview',
                r'crypto\s+market',
                r'cryptocurrency\s+market',
                r'market\s+trends',
                r'market\s+outlook',
                r'what\s+do\s+you\s+think\s+about\s+the\s+market',
                r'market\s+prediction',
                r'market\s+forecast'
            ],
            'will_reach_multiplier': [
                r'will\s+[A-Z]+\s+be\s+(\d+(?:\.\d+)?)\s*x',
                r'will\s+[A-Z]+\s+reach\s+(\d+(?:\.\d+)?)\s*x',
                r'will\s+[A-Z]+\s+hit\s+(\d+(?:\.\d+)?)\s*x',
                r'will\s+[A-Z]+\s+go\s+(\d+(?:\.\d+)?)\s*x',
                r'will\s+[A-Z]+\s+go\s+to\s+(\d+(?:\.\d+)?)\s*x',
                r'can\s+[A-Z]+\s+be\s+(\d+(?:\.\d+)?)\s*x',
                r'is\s+[A-Z]+\s+going\s+to\s+(\d+(?:\.\d+)?)\s*x',
                r'will\s+[A-Z]+\s+be\s+(\d+(?:\.\d+)?)\s*x\s+in\s+(\d+)\s+(?:days?|weeks?|months?|years?)',
                r'will\s+[A-Z]+\s+reach\s+(\d+(?:\.\d+)?)\s*x\s+in\s+(\d+)\s+(?:days?|weeks?|months?|years?)',
            ],
            'what_multiplier': [
                r'how\s+much\s+will\s+[A-Z]+\s+be',
                r'what\s+will\s+[A-Z]+\s+be\s+worth',
                r'what\s+price\s+will\s+[A-Z]+\s+be',
                r'how\s+high\s+will\s+[A-Z]+\s+go',
                r'what\s+is\s+[A-Z]+\s+going\s+to\s+be',
                r'predict\s+[A-Z]+\s+price',
                r'forecast\s+[A-Z]+\s+price',
                r'how\s+much\s+x\s+[A-Z]+\s+will\s+reach',
                r'how\s+much\s+x\s+will\s+[A-Z]+\s+reach',
                r'how\s+much\s+x\s+[A-Z]+\s+will\s+it\s+be',
                r'how\s+much\s+x\s+will\s+[A-Z]+\s+be',
                r'what\s+x\s+will\s+[A-Z]+\s+reach',
                r'what\s+x\s+[A-Z]+\s+will\s+reach',
                r'what\s+x\s+[A-Z]+\s+will\s+it\s+be',
                r'how\s+many\s+x\s+will\s+[A-Z]+\s+reach',
                r'how\s+many\s+x\s+[A-Z]+\s+will\s+reach',
                r'how\s+many\s+x\s+[A-Z]+\s+will\s+it\s+be',
            ],
            'when_multiplier': [
                r'when\s+will\s+[A-Z]+\s+reach\s+(\d+(?:\.\d+)?)\s*x',
                r'when\s+will\s+[A-Z]+\s+hit\s+(\d+(?:\.\d+)?)\s*x',
                r'when\s+will\s+[A-Z]+\s+be\s+(\d+(?:\.\d+)?)\s*x',
                r'how\s+long\s+until\s+[A-Z]+\s+(\d+(?:\.\d+)?)\s*x',
                r'how\s+soon\s+will\s+[A-Z]+\s+(\d+(?:\.\d+)?)\s*x',
            ],
            'price_question': [
                r'what\s+is\s+the\s+price\s+of\s+([a-z]+)',
                r'what\'s\s+the\s+price\s+of\s+([a-z]+)',
                r'how\s+much\s+is\s+([a-z]+)',
                r'price\s+of\s+([a-z]+)',
                r'([a-z]+)\s+price',
                r'current\s+price\s+of\s+([a-z]+)',
                r'([a-z]+)\s+current\s+price',
                r'what\s+is\s+([a-z]+)\s+worth',
                r'how\s+much\s+does\s+([a-z]+)\s+cost',
                r'([a-z]+)\s+value',
                r'value\s+of\s+([a-z]+)'
            ],
            'crypto_recommendation': [
                r'what\s+crypto\s+should\s+i\s+buy',
                r'which\s+crypto\s+should\s+i\s+buy',
                r'what\s+cryptocurrency\s+should\s+i\s+buy',
                r'which\s+cryptocurrency\s+should\s+i\s+buy',
                r'what\s+crypto\s+to\s+buy',
                r'which\s+crypto\s+to\s+buy',
                r'best\s+crypto\s+to\s+buy',
                r'best\s+cryptocurrency\s+to\s+buy',
                r'recommend\s+crypto',
                r'recommend\s+cryptocurrency',
                r'crypto\s+recommendations',
                r'cryptocurrency\s+recommendations',
                r'what\s+crypto.*to.*(\d+(?:\.\d+)?)\s*x',
                r'which\s+crypto.*to.*(\d+(?:\.\d+)?)\s*x',
                r'what.*crypto.*(\d+(?:\.\d+)?)\s*x.*money',
                r'which.*crypto.*(\d+(?:\.\d+)?)\s*x.*money'
            ],
            'general_question': [
                r'is\s+[A-Z]+\s+a\s+good\s+investment',
                r'is\s+[A-Z]+\s+safe',
                r'is\s+[A-Z]+\s+risky',
                r'should\s+i\s+invest\s+in\s+[A-Z]+',
                r'is\s+[A-Z]+\s+volatile',
                r'what\s+do\s+you\s+think\s+about\s+[A-Z]+',
                r'analyze\s+[A-Z]+',
                r'tell\s+me\s+about\s+[A-Z]+',
                r'opinion\s+on\s+[A-Z]+',
                r'advice\s+on\s+[A-Z]+',
                r'how\s+can\s+i\s+make\s+(\d+(?:\.\d+)?)\s*x\s+in\s+[a-z]+',
                r'how\s+to\s+make\s+(\d+(?:\.\d+)?)\s*x\s+in\s+[a-z]+',
                r'how\s+do\s+i\s+make\s+(\d+(?:\.\d+)?)\s*x\s+in\s+[a-z]+',
                r'how\s+can\s+i\s+get\s+(\d+(?:\.\d+)?)\s*x\s+in\s+[a-z]+',
                r'how\s+to\s+get\s+(\d+(?:\.\d+)?)\s*x\s+in\s+[a-z]+',
                r'how\s+can\s+i\s+do\s+(\d+(?:\.\d+)?)\s*x\s+with\s+[a-z]+',
                r'how\s+to\s+do\s+(\d+(?:\.\d+)?)\s*x\s+with\s+[a-z]+',
                r'how\s+do\s+i\s+do\s+(\d+(?:\.\d+)?)\s*x\s+with\s+[a-z]+',
            ]
        }
    
    def parse_question(self, question: str, crypto_symbols: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """
        Parse a natural language question about cryptocurrency investments
        
        Args:
            question: The question to parse
            crypto_symbols: Dictionary mapping crypto names to symbols
        
        Returns:
            Dict with parsed information or None if parsing failed
        """
        try:
            question_lower = question.lower().strip()
            
            # Determine question type first
            question_type = self._determine_question_type(question_lower)
            if not question_type:
                return None
            
            # Extract cryptocurrency symbol (not required for greetings, market questions, or crypto recommendations)
            symbol = self._extract_symbol(question_lower, crypto_symbols)
            if not symbol and question_type not in ['greeting', 'market_question', 'crypto_recommendation']:
                return None
            
            # Extract target multiplier
            target_multiplier = self._extract_multiplier(question_lower, question_type)
            
            # Extract timeframe
            timeframe_days = self._extract_timeframe(question_lower)
            
            # Set default timeframe if not specified
            if timeframe_days is None:
                if question_type == 'will_reach_multiplier':
                    timeframe_days = 365  # Default to 1 year for "will reach" questions
                elif question_type == 'what_multiplier':
                    timeframe_days = 180  # Default to 6 months for "what will be" questions
                else:
                    timeframe_days = 365  # Default to 1 year
            
            return {
                'symbol': symbol,
                'question_type': question_type,
                'target_multiplier': target_multiplier,
                'timeframe_days': timeframe_days,
                'original_question': question
            }
            
        except Exception as e:
            logger.error(f"Error parsing question: {e}")
            return None
    
    def _extract_symbol(self, question: str, crypto_symbols: Dict[str, str]) -> Optional[str]:
        """Extract cryptocurrency symbol from question"""
        try:
            # Look for exact matches first
            for crypto_name, symbol in crypto_symbols.items():
                if crypto_name in question:
                    return symbol
            
            # Look for symbol patterns (e.g., $BTC, BTC, #BTC)
            # Common crypto symbols to prioritize
            common_crypto_symbols = [
                'BTC', 'ETH', 'ADA', 'DOT', 'LINK', 'LTC', 'XRP', 'BCH', 'BNB', 'SOL', 
                'MATIC', 'AVAX', 'ATOM', 'ALGO', 'VET', 'FIL', 'TRX', 'XLM', 'EOS', 
                'DOGE', 'SHIB', 'UNI', 'AAVE', 'COMP', 'MKR', 'SNX', 'YFI', 'SUSHI',
                'CRV', '1INCH', 'BAL', 'LRC', 'ZRX', 'BAT', 'ENJ', 'MANA', 'SAND',
                'AXS', 'CHZ', 'FLOW', 'ICP', 'NEAR', 'FTM', 'LUNA', 'UST', 'TERRA'
            ]
            
            symbol_patterns = [
                r'\$([A-Z]{2,10})\b',  # $BTC
                r'#([A-Z]{2,10})\b',   # #BTC
            ]
            
            # First try patterns with $ or #
            for pattern in symbol_patterns:
                matches = re.findall(pattern, question.upper())
                if matches:
                    symbol = matches[0]
                    if crypto_symbols and symbol in crypto_symbols.values():
                        return symbol
                    elif not crypto_symbols:
                        return symbol
            
            # Then look for common crypto symbols
            for symbol in common_crypto_symbols:
                if re.search(r'\b' + symbol + r'\b', question.upper()):
                    if crypto_symbols and symbol in crypto_symbols.values():
                        return symbol
                    elif not crypto_symbols:
                        return symbol
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting symbol: {e}")
            return None
    
    def _determine_question_type(self, question: str) -> Optional[str]:
        """Determine the type of question being asked"""
        try:
            for question_type, patterns in self.question_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, question, re.IGNORECASE):
                        return question_type
            
            return None
            
        except Exception as e:
            logger.error(f"Error determining question type: {e}")
            return None
    
    def _extract_multiplier(self, question: str, question_type: str) -> Optional[float]:
        """Extract target multiplier from question"""
        try:
            if question_type == 'what_multiplier':
                return None  # No specific multiplier for "what will be" questions
            
            # Look for multiplier patterns
            for pattern in self.multiplier_patterns:
                matches = re.findall(pattern, question)
                if matches:
                    try:
                        multiplier = float(matches[0])
                        return multiplier
                    except ValueError:
                        continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting multiplier: {e}")
            return None
    
    def _extract_timeframe(self, question: str) -> Optional[int]:
        """Extract timeframe from question"""
        try:
            for pattern, converter in self.time_patterns.items():
                matches = re.findall(pattern, question)
                if matches:
                    try:
                        days = converter(matches[0])
                        return int(days)
                    except (ValueError, TypeError):
                        continue
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting timeframe: {e}")
            return None
    
    def get_suggested_questions(self, symbol: str) -> List[str]:
        """Get suggested questions for a given symbol"""
        return [
            f"Will {symbol} be 2x in 1 year?",
            f"Will {symbol} be 10x in 5 years?",
            f"How much will {symbol} be worth in 6 months?",
            f"What will {symbol} price be in 1 year?",
            f"When will {symbol} reach 5x?",
            f"Will {symbol} be 100x in 10 years?",
            f"How high will {symbol} go in 3 months?",
            f"Can {symbol} reach 50x in 2 years?",
        ]
    
    def validate_question(self, question: str) -> Dict[str, Any]:
        """Validate if a question can be parsed"""
        try:
            # Basic validation
            if len(question.strip()) < 10:
                return {
                    'valid': False,
                    'reason': 'Question too short',
                    'suggestion': 'Please ask a more detailed question'
                }
            
            # Check for crypto-related keywords
            crypto_keywords = ['bitcoin', 'btc', 'ethereum', 'eth', 'crypto', 'cryptocurrency', 'coin', 'token']
            if not any(keyword in question.lower() for keyword in crypto_keywords):
                return {
                    'valid': False,
                    'reason': 'No cryptocurrency mentioned',
                    'suggestion': 'Please mention a cryptocurrency (e.g., BTC, ETH, Bitcoin)'
                }
            
            # Check for investment-related keywords
            investment_keywords = ['will', 'be', 'worth', 'price', 'reach', 'hit', 'go', 'how much', 'when', 'predict']
            if not any(keyword in question.lower() for keyword in investment_keywords):
                return {
                    'valid': False,
                    'reason': 'Not an investment question',
                    'suggestion': 'Please ask about price predictions or investment returns'
                }
            
            return {
                'valid': True,
                'reason': 'Question appears valid'
            }
            
        except Exception as e:
            logger.error(f"Error validating question: {e}")
            return {
                'valid': False,
                'reason': 'Validation error',
                'suggestion': 'Please try rephrasing your question'
            }
