"""
Crypto services for Django
"""

import ccxt
import aiohttp
import asyncio
import ssl
import requests
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class CryptoDataService:
    """Crypto data service for Django"""
    
    def __init__(self):
        self.ccxt_exchanges = {
            'binance': ccxt.binance(),
            'coinbase': ccxt.coinbase(),
            'kraken': ccxt.kraken(),
            'bitfinex': ccxt.bitfinex(),
        }
        
        # API endpoints
        self.cryptocompare_base = "https://min-api.cryptocompare.com/data"
        self.coingecko_base = "https://api.coingecko.com/api/v3"
        
        # CoinGecko API Key
        self.coingecko_api_key = "CG-V5RR7FtW4aoDvLjyiLxMg7m5"
        
        # Rate limiting
        self.last_request_time = {}
        self.min_request_interval = 0.1  # 100ms between requests
        
        # SSL context for development
        self.ssl_context = self._create_ssl_context()
    
    def _create_ssl_context(self):
        """Create SSL context for HTTP requests"""
        # For development, always create unverified SSL context
        # This helps with local development and testing
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        return ssl_context
    
    async def get_crypto_price(self, symbol: str, exchange: str = 'binance') -> Dict[str, Any]:
        """Get current crypto price - try CoinGecko first, then CCXT as fallback"""
        try:
            # First try CoinGecko with API key
            coingecko_price = await self._get_coingecko_price(symbol)
            if coingecko_price and 'error' not in coingecko_price:
                return coingecko_price
            
            # Fallback to CCXT
            logger.info(f"CoinGecko failed for {symbol}, trying CCXT with {exchange}")
            return await self._get_ccxt_price(symbol, exchange)
            
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return await self._fallback_price(symbol)
    
    async def _get_coingecko_price(self, symbol: str) -> Dict[str, Any]:
        """Get price from CoinGecko with API key"""
        try:
            # Get coin ID from symbol
            coin_id = await self._get_coin_id(symbol)
            if not coin_id:
                return {'error': f'Coin ID not found for {symbol}'}
            
            url = f"{self.coingecko_base}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true',
                'include_last_updated_at': 'true'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        price_data = data.get(coin_id, {})
                        
                        return {
                            'symbol': symbol.upper(),
                            'exchange': 'coingecko',
                            'price': price_data.get('usd', 0),
                            'change_24h': price_data.get('usd_24h_change', 0),
                            'change_percent_24h': price_data.get('usd_24h_change', 0),
                            'volume': price_data.get('usd_24h_vol', 0),
                            'timestamp': datetime.now().isoformat(),
                            'source': 'coingecko'
                        }
                    else:
                        logger.error(f"CoinGecko API error: {response.status}")
                        return {'error': f'CoinGecko API error: {response.status}'}
                        
        except Exception as e:
            logger.error(f"Error fetching CoinGecko price for {symbol}: {e}")
            # Fallback to synchronous requests
            return self._get_coingecko_price_sync(symbol)
    
    def _get_coingecko_price_sync(self, symbol: str) -> Dict[str, Any]:
        """Synchronous fallback to get price data from CoinGecko"""
        try:
            coin_id = self._get_coin_id_sync(symbol)
            if not coin_id:
                return {'error': f'Coin ID not found for {symbol}'}
            
            url = f"{self.coingecko_base}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true',
                'include_last_updated_at': 'true'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                data = response.json()
                price_data = data.get(coin_id, {})
                
                return {
                    'symbol': symbol.upper(),
                    'exchange': 'coingecko',
                    'price': price_data.get('usd', 0),
                    'change_24h': price_data.get('usd_24h_change', 0),
                    'change_percent_24h': price_data.get('usd_24h_change', 0),
                    'volume': price_data.get('usd_24h_vol', 0),
                    'timestamp': datetime.now().isoformat(),
                    'source': 'coingecko_sync'
                }
            else:
                logger.error(f"CoinGecko price API error: {response.status_code}")
                return {'error': f'CoinGecko API error: {response.status_code}'}
                
        except Exception as e:
            logger.error(f"Error getting CoinGecko price for {symbol} (sync): {e}")
            return {'error': f'An error occurred: {str(e)}'}
    
    async def _get_ccxt_price(self, symbol: str, exchange: str = 'binance') -> Dict[str, Any]:
        """Get price from CCXT exchange"""
        try:
            if exchange not in self.ccxt_exchanges:
                exchange = 'binance'
                
            exchange_obj = self.ccxt_exchanges[exchange]
            
            # Normalize symbol format (e.g., BTC/USDT)
            if '/' not in symbol:
                symbol = f"{symbol}/USDT"
            
            ticker = exchange_obj.fetch_ticker(symbol)
            
            return {
                'symbol': symbol,
                'exchange': exchange,
                'price': ticker['last'],
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'volume': ticker['baseVolume'],
                'change_24h': ticker['change'],
                'change_percent_24h': ticker['percentage'],
                'high_24h': ticker['high'],
                'low_24h': ticker['low'],
                'timestamp': datetime.now().isoformat(),
                'source': 'ccxt'
            }
            
        except Exception as e:
            logger.error(f"Error fetching CCXT price for {symbol} from {exchange}: {e}")
            return {'error': str(e)}
    
    async def get_historical_data(self, symbol: str, timeframe: str = '1d', limit: int = 100) -> Dict[str, Any]:
        """Get historical price data - try CoinGecko first, then CCXT as fallback"""
        try:
            # First try CoinGecko with API key
            coingecko_data = await self._get_coingecko_historical_data(symbol, limit)
            if coingecko_data and 'error' not in coingecko_data:
                return coingecko_data
            
            # Fallback to CCXT
            logger.info(f"CoinGecko historical data failed for {symbol}, trying CCXT")
            return await self._get_ccxt_historical_data(symbol, timeframe, limit)
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return await self._fallback_historical_data(symbol, limit)
    
    async def _get_coingecko_historical_data(self, symbol: str, days: int = 30) -> Dict[str, Any]:
        """Get historical data from CoinGecko with API key"""
        try:
            # Get coin ID from symbol
            coin_id = await self._get_coin_id(symbol)
            if not coin_id:
                return {'error': f'Coin ID not found for {symbol}'}
            
            url = f"{self.coingecko_base}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily' if days > 1 else 'hourly'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Process price data
                        prices = data.get('prices', [])
                        volumes = data.get('total_volumes', [])
                        market_caps = data.get('market_caps', [])
                        
                        timestamps = []
                        closes = []
                        volumes_data = []
                        market_caps_data = []
                        
                        for i, price_point in enumerate(prices):
                            timestamps.append(datetime.fromtimestamp(price_point[0] / 1000).isoformat())
                            closes.append(price_point[1])
                            
                            if i < len(volumes):
                                volumes_data.append(volumes[i][1])
                            if i < len(market_caps):
                                market_caps_data.append(market_caps[i][1])
                        
                        return {
                            'symbol': symbol.upper(),
                            'timeframe': f'{days}d',
                            'data': {
                                'timestamps': timestamps,
                                'closes': closes,
                                'volumes': volumes_data,
                                'market_caps': market_caps_data
                            },
                            'source': 'coingecko'
                        }
                    else:
                        logger.error(f"CoinGecko historical API error: {response.status}")
                        return {'error': f'CoinGecko API error: {response.status}'}
                        
        except Exception as e:
            logger.error(f"Error fetching CoinGecko historical data for {symbol}: {e}")
            # Fallback to synchronous requests
            return self._get_coingecko_historical_data_sync(symbol, days)
    
    def _get_coingecko_historical_data_sync(self, symbol: str, days: int = 30) -> Dict[str, Any]:
        """Synchronous fallback to get historical data from CoinGecko"""
        try:
            # Get coin ID from symbol
            coin_id = self._get_coin_id_sync(symbol)
            if not coin_id:
                return {'error': f'Coin ID not found for {symbol}'}
            
            url = f"{self.coingecko_base}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily' if days > 1 else 'hourly'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                data = response.json()
                
                # Process price data
                prices = data.get('prices', [])
                volumes = data.get('total_volumes', [])
                market_caps = data.get('market_caps', [])
                
                timestamps = []
                closes = []
                volumes_data = []
                market_caps_data = []
                
                for i, price_point in enumerate(prices):
                    timestamps.append(datetime.fromtimestamp(price_point[0] / 1000).isoformat())
                    closes.append(price_point[1])
                    
                    if i < len(volumes):
                        volumes_data.append(volumes[i][1])
                    if i < len(market_caps):
                        market_caps_data.append(market_caps[i][1])
                
                return {
                    'symbol': symbol.upper(),
                    'timeframe': 'daily' if days > 1 else 'hourly',
                    'data': {
                        'timestamps': timestamps,
                        'closes': closes,
                        'volumes': volumes_data,
                        'market_caps': market_caps_data
                    },
                    'source': 'coingecko_sync'
                }
            else:
                logger.error(f"CoinGecko historical API error: {response.status_code}")
                return {'error': f'CoinGecko API error: {response.status_code}'}
                
        except Exception as e:
            logger.error(f"Error fetching CoinGecko historical data for {symbol} (sync): {e}")
            return {'error': str(e)}
    
    async def _get_ccxt_historical_data(self, symbol: str, timeframe: str = '1d', limit: int = 100) -> Dict[str, Any]:
        """Get historical data from CCXT exchange"""
        try:
            exchange = self.ccxt_exchanges['binance']
            
            # Normalize symbol
            if '/' not in symbol:
                symbol = f"{symbol}/USDT"
            
            # Fetch OHLCV data
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            # Process data
            timestamps = []
            opens = []
            highs = []
            lows = []
            closes = []
            volumes = []
            
            for candle in ohlcv:
                timestamps.append(datetime.fromtimestamp(candle[0] / 1000).isoformat())
                opens.append(candle[1])
                highs.append(candle[2])
                lows.append(candle[3])
                closes.append(candle[4])
                volumes.append(candle[5])
            
            return {
                'symbol': symbol,
                'timeframe': timeframe,
                'data': {
                    'timestamps': timestamps,
                    'opens': opens,
                    'highs': highs,
                    'lows': lows,
                    'closes': closes,
                    'volumes': volumes
                },
                'source': 'ccxt'
            }
            
        except Exception as e:
            logger.error(f"Error fetching CCXT historical data for {symbol}: {e}")
            return {'error': str(e)}
    
    async def get_crypto_news(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Get crypto news from CryptoCompare"""
        try:
            url = f"{self.cryptocompare_base}/v2/news/"
            params = {'lang': 'EN'}
            
            if symbol:
                params['feeds'] = 'coindesk,cointelegraph'
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        news_items = []
                        
                        for item in data.get('Data', [])[:10]:  # Limit to 10 items
                            news_items.append({
                                'title': item.get('title', ''),
                                'body': item.get('body', ''),
                                'url': item.get('url', ''),
                                'source': item.get('source', ''),
                                'published_on': datetime.fromtimestamp(item.get('published_on', 0)).isoformat(),
                                'tags': item.get('tags', ''),
                                'categories': item.get('categories', '')
                            })
                        
                        return news_items
                    else:
                        logger.error(f"CryptoCompare API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching crypto news: {e}")
            return []
    
    async def get_market_data(self, symbol: str) -> Dict[str, Any]:
        """Get comprehensive market data from CoinGecko with API key"""
        try:
            # Get coin ID from symbol
            coin_id = await self._get_coin_id(symbol)
            if not coin_id:
                return {}
            
            url = f"{self.coingecko_base}/coins/{coin_id}"
            params = {
                'localization': 'false',
                'tickers': 'true',
                'market_data': 'true',
                'community_data': 'true',
                'developer_data': 'true',
                'sparkline': 'false'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        market_data = data.get('market_data', {})
                        
                        return {
                            'id': data.get('id'),
                            'symbol': data.get('symbol', '').upper(),
                            'name': data.get('name'),
                            'price': market_data.get('current_price', {}).get('usd', 0),
                            'current_price': market_data.get('current_price', {}).get('usd', 0),
                            'market_cap': market_data.get('market_cap', {}).get('usd', 0),
                            'total_volume': market_data.get('total_volume', {}).get('usd', 0),
                            'change_24h': market_data.get('price_change_24h', 0),
                            'price_change_24h': market_data.get('price_change_24h', 0),
                            'price_change_percentage_24h': market_data.get('price_change_percentage_24h', 0),
                            'market_cap_rank': market_data.get('market_cap_rank'),
                            'circulating_supply': market_data.get('circulating_supply', 0),
                            'total_supply': market_data.get('total_supply', 0),
                            'max_supply': market_data.get('max_supply'),
                            'high_24h': market_data.get('high_24h', {}).get('usd', 0),
                            'low_24h': market_data.get('low_24h', {}).get('usd', 0),
                            'ath': market_data.get('ath', {}).get('usd', 0),
                            'ath_change_percentage': market_data.get('ath_change_percentage', {}).get('usd', 0),
                            'atl': market_data.get('atl', {}).get('usd', 0),
                            'atl_change_percentage': market_data.get('atl_change_percentage', {}).get('usd', 0),
                            'source': 'coingecko'
                        }
                    else:
                        logger.error(f"CoinGecko API error: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Error fetching market data for {symbol}: {e}")
            # Fallback to synchronous requests
            return self._get_market_data_sync(symbol)
    
    def _get_market_data_sync(self, symbol: str) -> Dict[str, Any]:
        """Synchronous fallback to get comprehensive market data from CoinGecko"""
        try:
            # Get coin ID from symbol
            coin_id = self._get_coin_id_sync(symbol)
            if not coin_id:
                return {}
            
            url = f"{self.coingecko_base}/coins/{coin_id}"
            params = {
                'localization': 'false',
                'tickers': 'true',
                'market_data': 'true',
                'community_data': 'true',
                'developer_data': 'true',
                'sparkline': 'false'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                data = response.json()
                market_data = data.get('market_data', {})
                
                return {
                    'id': data.get('id'),
                    'symbol': data.get('symbol', '').upper(),
                    'name': data.get('name'),
                    'price': market_data.get('current_price', {}).get('usd', 0),
                    'current_price': market_data.get('current_price', {}).get('usd', 0),
                    'market_cap': market_data.get('market_cap', {}).get('usd', 0),
                    'total_volume': market_data.get('total_volume', {}).get('usd', 0),
                    'change_24h': market_data.get('price_change_24h', 0),
                    'price_change_24h': market_data.get('price_change_24h', 0),
                    'price_change_percentage_24h': market_data.get('price_change_percentage_24h', 0),
                    'market_cap_rank': market_data.get('market_cap_rank'),
                    'circulating_supply': market_data.get('circulating_supply', 0),
                    'total_supply': market_data.get('total_supply', 0),
                    'max_supply': market_data.get('max_supply'),
                    'high_24h': market_data.get('high_24h', {}).get('usd', 0),
                    'low_24h': market_data.get('low_24h', {}).get('usd', 0),
                    'ath': market_data.get('ath', {}).get('usd', 0),
                    'ath_change_percentage': market_data.get('ath_change_percentage', {}).get('usd', 0),
                    'atl': market_data.get('atl', {}).get('usd', 0),
                    'atl_change_percentage': market_data.get('atl_change_percentage', {}).get('usd', 0),
                    'source': 'coingecko_sync'
                }
            else:
                logger.error(f"CoinGecko API error: {response.status_code}")
                return {}
                
        except Exception as e:
            logger.error(f"Error fetching market data for {symbol} (sync): {e}")
            return {}
    
    async def get_exchange_rates(self) -> Dict[str, float]:
        """Get current exchange rates"""
        try:
            url = f"{self.cryptocompare_base}/price"
            params = {
                'fsym': 'USD',
                'tsyms': 'EUR,GBP,JPY,CNY,INR,BTC,ETH'
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data
                    else:
                        logger.error(f"Exchange rates API error: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Error fetching exchange rates: {e}")
            return {}
    
    async def get_top_cryptos(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get top cryptocurrencies by market cap"""
        try:
            url = f"{self.coingecko_base}/coins/markets"
            params = {
                'vs_currency': 'usd',
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': 'false',
                'price_change_percentage': '24h'
            }
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        cryptos = []
                        
                        for coin in data:
                            cryptos.append({
                                'id': coin.get('id'),
                                'symbol': coin.get('symbol', '').upper(),
                                'name': coin.get('name'),
                                'current_price': coin.get('current_price', 0),
                                'market_cap': coin.get('market_cap', 0),
                                'market_cap_rank': coin.get('market_cap_rank'),
                                'total_volume': coin.get('total_volume', 0),
                                'price_change_24h': coin.get('price_change_24h', 0),
                                'price_change_percentage_24h': coin.get('price_change_percentage_24h', 0),
                                'circulating_supply': coin.get('circulating_supply', 0),
                                'total_supply': coin.get('total_supply', 0)
                            })
                        
                        return cryptos
                    else:
                        logger.error(f"Top cryptos API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching top cryptos: {e}")
            return []
    
    async def get_crypto_analysis(self, symbol: str) -> Dict[str, Any]:
        """Get comprehensive crypto analysis combining multiple sources"""
        try:
            # Get data from multiple sources
            price_data = await self.get_crypto_price(symbol)
            market_data = await self.get_market_data(symbol)
            historical_data = await self.get_historical_data(symbol, limit=30)
            news = await self.get_crypto_news(symbol)
            
            # Calculate technical indicators
            if historical_data and historical_data.get('data', {}).get('closes'):
                closes = historical_data['data']['closes']
                technical_indicators = self._calculate_technical_indicators(closes)
            else:
                technical_indicators = {}
            
            return {
                'symbol': symbol.upper(),
                'price_data': price_data,
                'market_data': market_data,
                'historical_data': historical_data,
                'technical_indicators': technical_indicators,
                'news': news[:5],  # Top 5 news items
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in crypto analysis for {symbol}: {e}")
            return {}
    
    def _calculate_technical_indicators(self, closes: List[float]) -> Dict[str, Any]:
        """Calculate basic technical indicators"""
        if len(closes) < 20:
            return {}
        
        try:
            # Simple Moving Averages
            sma_7 = sum(closes[-7:]) / 7
            sma_14 = sum(closes[-14:]) / 14
            sma_30 = sum(closes[-30:]) / 30
            
            # RSI calculation
            rsi = self._calculate_rsi(closes)
            
            # Price change percentages
            change_1d = ((closes[-1] - closes[-2]) / closes[-2] * 100) if len(closes) > 1 else 0
            change_7d = ((closes[-1] - closes[-8]) / closes[-8] * 100) if len(closes) > 7 else 0
            change_30d = ((closes[-1] - closes[-31]) / closes[-31] * 100) if len(closes) > 30 else 0
            
            return {
                'sma_7': round(sma_7, 2),
                'sma_14': round(sma_14, 2),
                'sma_30': round(sma_30, 2),
                'rsi': round(rsi, 2),
                'change_1d': round(change_1d, 2),
                'change_7d': round(change_7d, 2),
                'change_30d': round(change_30d, 2),
                'current_price': closes[-1]
            }
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators: {e}")
            return {}
    
    def _calculate_rsi(self, closes: List[float], period: int = 14) -> float:
        """Calculate RSI (Relative Strength Index)"""
        if len(closes) < period + 1:
            return 50.0
        
        try:
            deltas = [closes[i] - closes[i-1] for i in range(1, len(closes))]
            gains = [delta if delta > 0 else 0 for delta in deltas]
            losses = [-delta if delta < 0 else 0 for delta in deltas]
            
            avg_gain = sum(gains[-period:]) / period
            avg_loss = sum(losses[-period:]) / period
            
            if avg_loss == 0:
                return 100.0
            
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            return rsi
            
        except Exception as e:
            logger.error(f"Error calculating RSI: {e}")
            return 50.0
    
    async def _get_coin_id(self, symbol: str) -> Optional[str]:
        """Get CoinGecko coin ID from symbol"""
        try:
            url = f"{self.coingecko_base}/coins/list"
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Priority list for common cryptocurrencies
                        priority_coins = {
                            'BTC': 'bitcoin',
                            'ETH': 'ethereum',
                            'ADA': 'cardano',
                            'DOT': 'polkadot',
                            'LINK': 'chainlink',
                            'LTC': 'litecoin',
                            'XRP': 'ripple',
                            'BCH': 'bitcoin-cash',
                            'BNB': 'binancecoin',
                            'SOL': 'solana',
                            'MATIC': 'matic-network',
                            'AVAX': 'avalanche-2',
                            'ATOM': 'cosmos',
                            'ALGO': 'algorand',
                            'VET': 'vechain',
                            'FIL': 'filecoin',
                            'TRX': 'tron',
                            'XLM': 'stellar',
                            'EOS': 'eos',
                            'DOGE': 'dogecoin',
                            'SHIB': 'shiba-inu',
                            'UNI': 'uniswap',
                            'AAVE': 'aave',
                            'COMP': 'compound-governance-token',
                            'MKR': 'maker',
                            'SNX': 'havven',
                            'YFI': 'yearn-finance',
                            'SUSHI': 'sushi',
                            'CRV': 'curve-dao-token',
                            '1INCH': '1inch',
                            'BAL': 'balancer',
                            'LRC': 'loopring',
                            'ZRX': '0x',
                            'BAT': 'basic-attention-token',
                            'ENJ': 'enjincoin',
                            'MANA': 'decentraland',
                            'SAND': 'the-sandbox',
                            'AXS': 'axie-infinity',
                            'CHZ': 'chiliz',
                            'FLOW': 'flow',
                            'ICP': 'internet-computer',
                            'NEAR': 'near',
                            'FTM': 'fantom',
                            'LUNA': 'terra-luna',
                            'UST': 'terrausd',
                            'TERRA': 'terra-luna'
                        }
                        
                        # First try to find the priority coin
                        if symbol.upper() in priority_coins:
                            priority_id = priority_coins[symbol.upper()]
                            for coin in data:
                                if coin.get('id') == priority_id:
                                    return coin.get('id')
                        
                        # Fallback to first match
                        for coin in data:
                            if coin.get('symbol', '').upper() == symbol.upper():
                                return coin.get('id')
                    else:
                        logger.error(f"CoinGecko coin list API error: {response.status}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting coin ID for {symbol}: {e}")
            # Fallback to synchronous requests
            return self._get_coin_id_sync(symbol)
    
    def _get_coin_id_sync(self, symbol: str) -> Optional[str]:
        """Synchronous fallback to get CoinGecko coin ID from symbol"""
        try:
            url = f"{self.coingecko_base}/coins/list"
            
            headers = {
                'x-cg-demo-api-key': self.coingecko_api_key
            }
            
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            if response.status_code == 200:
                data = response.json()
                
                # Priority mapping for common symbols
                priority_mapping = {
                    'BTC': 'bitcoin',
                    'BITCOIN': 'bitcoin',
                    'ETH': 'ethereum',
                    'ETHEREUM': 'ethereum',
                    'ADA': 'cardano',
                    'CARDANO': 'cardano',
                    'DOT': 'polkadot',
                    'POLKADOT': 'polkadot',
                    'LINK': 'chainlink',
                    'CHAINLINK': 'chainlink',
                    'LTC': 'litecoin',
                    'LITECOIN': 'litecoin',
                    'XRP': 'ripple',
                    'RIPPLE': 'ripple',
                    'BCH': 'bitcoin-cash',
                    'BITCOIN CASH': 'bitcoin-cash',
                    'BNB': 'binancecoin',
                    'BINANCE COIN': 'binancecoin',
                    'SOL': 'solana',
                    'SOLANA': 'solana',
                    'MATIC': 'matic-network',
                    'POLYGON': 'matic-network',
                    'AVAX': 'avalanche-2',
                    'AVALANCHE': 'avalanche-2',
                    'ATOM': 'cosmos',
                    'COSMOS': 'cosmos',
                    'ALGO': 'algorand',
                    'ALGORAND': 'algorand',
                    'VET': 'vechain',
                    'VECHAIN': 'vechain',
                    'FIL': 'filecoin',
                    'FILECOIN': 'filecoin',
                    'TRX': 'tron',
                    'TRON': 'tron',
                    'XLM': 'stellar',
                    'STELLAR': 'stellar',
                    'EOS': 'eos',
                    'DOGE': 'dogecoin',
                    'DOGECOIN': 'dogecoin',
                    'SHIB': 'shiba-inu',
                    'SHIBA': 'shiba-inu'
                }
                
                # Check priority mapping first
                if symbol.upper() in priority_mapping:
                    return priority_mapping[symbol.upper()]
                
                # Fallback to exact symbol match
                for coin in data:
                    if coin.get('symbol', '').upper() == symbol.upper():
                        return coin.get('id')
            else:
                logger.error(f"CoinGecko coin list API error: {response.status_code}")
            return None
                    
        except Exception as e:
            logger.error(f"Error getting coin ID for {symbol} (sync): {e}")
            return None
    
    async def _fallback_price(self, symbol: str) -> Dict[str, Any]:
        """Fallback price data when CCXT fails"""
        try:
            # Try CoinGecko as fallback
            coin_id = await self._get_coin_id(symbol)
            if coin_id:
                url = f"{self.coingecko_base}/simple/price"
                params = {
                    'ids': coin_id,
                    'vs_currencies': 'usd',
                    'include_24hr_change': 'true'
                }
                
                headers = {
                    'x-cg-demo-api-key': self.coingecko_api_key
                }
                
                async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=self.ssl_context)) as session:
                    async with session.get(url, params=params, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            price_data = data.get(coin_id, {})
                            
                            return {
                                'symbol': symbol,
                                'exchange': 'coingecko',
                                'price': price_data.get('usd', 0),
                                'change_percent_24h': price_data.get('usd_24h_change', 0),
                                'timestamp': datetime.now().isoformat(),
                                'source': 'coingecko_fallback'
                            }
            
            return {
                'symbol': symbol,
                'error': 'Unable to fetch price data',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Fallback price error for {symbol}: {e}")
            return {
                'symbol': symbol,
                'error': 'Price data unavailable',
                'timestamp': datetime.now().isoformat()
            }
    
    async def _fallback_historical_data(self, symbol: str, limit: int) -> Dict[str, Any]:
        """Fallback historical data when CCXT fails"""
        return {
            'symbol': symbol,
            'error': 'Historical data unavailable',
            'timestamp': datetime.now().isoformat()
        }
