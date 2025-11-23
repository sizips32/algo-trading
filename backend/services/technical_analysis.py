"""
기술적 분석 지표 계산 서비스
RSI, MACD, 이동평균 등 다양한 기술적 지표를 계산합니다.
"""
import pandas as pd
import numpy as np
import pandas_ta as ta
from typing import Dict


class TechnicalAnalyzer:
    """기술적 분석 지표를 계산하는 클래스"""
    
    def __init__(self):
        """기술적 분석기 초기화"""
        pass
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        모든 기술적 지표를 계산합니다.
        
        Args:
            data: OHLCV 데이터프레임
        
        Returns:
            기술적 지표가 추가된 데이터프레임
        """
        df = data.copy()
        
        # 이동평균선
        df['SMA_20'] = ta.sma(df['Close'], length=20)
        df['SMA_50'] = ta.sma(df['Close'], length=50)
        df['SMA_200'] = ta.sma(df['Close'], length=200)
        df['EMA_12'] = ta.ema(df['Close'], length=12)
        df['EMA_26'] = ta.ema(df['Close'], length=26)
        
        # RSI (Relative Strength Index)
        df['RSI'] = ta.rsi(df['Close'], length=14)
        
        # MACD (Moving Average Convergence Divergence)
        macd = ta.macd(df['Close'])
        if macd is not None and not macd.empty:
            df = pd.concat([df, macd], axis=1)
        
        # 볼린저 밴드
        bbands = ta.bbands(df['Close'], length=20)
        if bbands is not None and not bbands.empty:
            df = pd.concat([df, bbands], axis=1)
        
        # 스토캐스틱
        stoch = ta.stoch(df['High'], df['Low'], df['Close'])
        if stoch is not None and not stoch.empty:
            df = pd.concat([df, stoch], axis=1)
        
        # ATR (Average True Range)
        df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=14)
        
        # ADX (Average Directional Index)
        adx = ta.adx(df['High'], df['Low'], df['Close'])
        if adx is not None and not adx.empty:
            df = pd.concat([df, adx], axis=1)
        
        # OBV (On Balance Volume)
        df['OBV'] = ta.obv(df['Close'], df['Volume'])
        
        # 결측치 제거 (이동평균 계산으로 인한 초기 NaN 값)
        df = df.dropna()
        
        return df
    
    def get_indicator_names(self) -> Dict[str, str]:
        """사용 가능한 모든 지표 이름 반환"""
        return {
            "SMA_20": "20일 단순 이동평균",
            "SMA_50": "50일 단순 이동평균",
            "SMA_200": "200일 단순 이동평균",
            "EMA_12": "12일 지수 이동평균",
            "EMA_26": "26일 지수 이동평균",
            "RSI": "상대강도지수 (14일)",
            "MACD": "MACD",
            "BBANDS": "볼린저 밴드",
            "STOCH": "스토캐스틱",
            "ATR": "평균진폭 (14일)",
            "ADX": "평균방향지표",
            "OBV": "거래량 균형"
        }

