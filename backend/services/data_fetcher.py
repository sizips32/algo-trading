"""
Yahoo Finance 데이터 수집 서비스
최신 API를 사용하여 일일 주가 데이터를 가져옵니다.
"""
import yfinance as yf
import pandas as pd
from typing import Optional
import asyncio
from functools import partial


class DataFetcher:
    """Yahoo Finance에서 주식 데이터를 가져오는 클래스"""
    
    def __init__(self):
        """데이터 페처 초기화"""
        self.cache = {}  # 간단한 캐시 (실제로는 Redis 등을 사용 권장)
    
    async def fetch_daily_data(
        self, 
        symbol: str, 
        period: str = "1y"
    ) -> Optional[pd.DataFrame]:
        """
        Yahoo Finance에서 일일 주가 데이터를 가져옵니다.
        
        Args:
            symbol: 주식 심볼 (예: 'AAPL', 'TSLA')
            period: 기간 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        
        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume
        """
        cache_key = f"{symbol}_{period}"
        
        # 캐시 확인
        if cache_key in self.cache:
            return self.cache[cache_key].copy()
        
        try:
            # 비동기로 데이터 가져오기
            loop = asyncio.get_event_loop()
            
            # yfinance.download를 사용하여 더 안정적으로 데이터 가져오기
            def fetch_data():
                import time
                max_retries = 3
                retry_delay = 2
                
                # period 유효성 검사
                valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max']
                if period not in valid_periods:
                    raise ValueError(f"지원하지 않는 기간입니다: {period}. 지원 기간: {', '.join(valid_periods)}")
                
                for attempt in range(max_retries):
                    try:
                        # 방법 1: download 메서드 사용 (더 안정적)
                        # 일일 데이터이므로 interval은 항상 '1d'
                        data = yf.download(
                            symbol, 
                            period=period, 
                            interval='1d',
                            progress=False,
                            auto_adjust=True
                        )
                        
                        # MultiIndex인 경우 처리
                        if isinstance(data.columns, pd.MultiIndex):
                            data = data.droplevel(1, axis=1)
                        
                        # 데이터가 비어있으면 Ticker.history 시도
                        if data.empty:
                            ticker = yf.Ticker(symbol)
                            data = ticker.history(period=period, interval='1d')
                            
                            if data.empty:
                                # 마지막 시도: 간단한 download
                                time.sleep(retry_delay)
                                data = yf.download(symbol, period=period, progress=False)
                                if isinstance(data.columns, pd.MultiIndex):
                                    data = data.droplevel(1, axis=1)
                        
                        if not data.empty:
                            return data
                            
                    except Exception as e:
                        error_msg = str(e)
                        # 429 Too Many Requests 에러인 경우 재시도
                        if '429' in error_msg or 'Too Many Requests' in error_msg:
                            if attempt < max_retries - 1:
                                wait_time = retry_delay * (attempt + 1)
                                print(f"요청 제한 초과. {wait_time}초 후 재시도... (시도 {attempt + 1}/{max_retries})")
                                time.sleep(wait_time)
                                continue
                        print(f"yfinance 오류 (시도 {attempt + 1}/{max_retries}): {error_msg}")
                        if attempt == max_retries - 1:
                            raise e
                        time.sleep(retry_delay)
                
                return pd.DataFrame()
            
            data = await loop.run_in_executor(None, fetch_data)
            
            if data is None or data.empty:
                print(f"데이터가 비어있습니다: {symbol}, {period}")
                return None
            
            # 필요한 컬럼만 선택 및 정리
            required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            
            # 사용 가능한 컬럼만 선택
            available_columns = [col for col in required_columns if col in data.columns]
            if len(available_columns) < 4:  # 최소 4개 컬럼 필요 (Open, High, Low, Close)
                print(f"필요한 컬럼이 부족합니다. 사용 가능한 컬럼: {list(data.columns)}")
                return None
            
            data = data[available_columns].copy()
            
            # 인덱스를 날짜로 설정
            data.index.name = 'Date'
            data = data.reset_index()
            data['Date'] = pd.to_datetime(data['Date'])
            data = data.set_index('Date')
            
            # 결측치 제거
            data = data.dropna()
            
            # 캐시에 저장
            self.cache[cache_key] = data.copy()
            
            return data
            
        except Exception as e:
            print(f"데이터 수집 오류 ({symbol}, {period}): {str(e)}")
            return None
    
    def clear_cache(self):
        """캐시 초기화"""
        self.cache.clear()

