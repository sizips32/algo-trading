"""
트레이딩 전략 구현
다양한 기술적 분석 및 머신러닝 기반 전략을 포함합니다.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Callable
from abc import ABC, abstractmethod
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class BaseStrategy(ABC):
    """모든 전략의 기본 클래스"""
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        매수/매도 신호를 생성합니다.
        
        Args:
            data: 기술적 지표가 포함된 데이터프레임
        
        Returns:
            'signal' 컬럼이 추가된 데이터프레임 (1: 매수, -1: 매도, 0: 보유)
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """전략 이름 반환"""
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """전략 설명 반환"""
        pass


class MovingAverageCrossoverStrategy(BaseStrategy):
    """이동평균선 교차 전략"""
    
    def __init__(self, short_period: int = 20, long_period: int = 50):
        self.short_period = short_period
        self.long_period = long_period
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        
        # 단기/장기 이동평균 계산
        if f'SMA_{self.short_period}' not in df.columns:
            df[f'SMA_{self.short_period}'] = df['Close'].rolling(window=self.short_period).mean()
        if f'SMA_{self.long_period}' not in df.columns:
            df[f'SMA_{self.long_period}'] = df['Close'].rolling(window=self.long_period).mean()
        
        # 신호 생성
        df['signal'] = 0
        df.loc[df[f'SMA_{self.short_period}'] > df[f'SMA_{self.long_period}'], 'signal'] = 1
        df.loc[df[f'SMA_{self.short_period}'] < df[f'SMA_{self.long_period}'], 'signal'] = -1
        
        # 포지션 변화 시점만 신호 생성
        df['position'] = df['signal'].diff()
        df['signal'] = 0
        df.loc[df['position'] > 0, 'signal'] = 1  # 매수
        df.loc[df['position'] < 0, 'signal'] = -1  # 매도
        
        return df
    
    def get_name(self) -> str:
        return f"이동평균선 교차 ({self.short_period}/{self.long_period})"
    
    def get_description(self) -> str:
        return f"단기 이동평균선({self.short_period}일)이 장기 이동평균선({self.long_period}일)을 상향 돌파하면 매수, 하향 돌파하면 매도하는 전략입니다."


class RSIStrategy(BaseStrategy):
    """RSI 기반 전략"""
    
    def __init__(self, oversold: float = 30, overbought: float = 70):
        self.oversold = oversold
        self.overbought = overbought
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        
        if 'RSI' not in df.columns:
            return df
        
        df['signal'] = 0
        # RSI가 과매도 구간에서 벗어나면 매수
        df.loc[(df['RSI'] < self.oversold) & (df['RSI'].shift(1) >= self.oversold), 'signal'] = 1
        # RSI가 과매수 구간에서 벗어나면 매도
        df.loc[(df['RSI'] > self.overbought) & (df['RSI'].shift(1) <= self.overbought), 'signal'] = -1
        
        return df
    
    def get_name(self) -> str:
        return f"RSI 전략 ({self.oversold}/{self.overbought})"
    
    def get_description(self) -> str:
        return f"RSI가 {self.oversold} 이하로 떨어졌다가 회복하면 매수, {self.overbought} 이상으로 올라갔다가 하락하면 매도하는 전략입니다."


class MACDStrategy(BaseStrategy):
    """MACD 기반 전략"""
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        
        if 'MACD_12_26_9' not in df.columns or 'MACDs_12_26_9' not in df.columns:
            return df
        
        df['signal'] = 0
        # MACD가 시그널선을 상향 돌파하면 매수
        df.loc[
            (df['MACD_12_26_9'] > df['MACDs_12_26_9']) & 
            (df['MACD_12_26_9'].shift(1) <= df['MACDs_12_26_9'].shift(1)),
            'signal'
        ] = 1
        # MACD가 시그널선을 하향 돌파하면 매도
        df.loc[
            (df['MACD_12_26_9'] < df['MACDs_12_26_9']) & 
            (df['MACD_12_26_9'].shift(1) >= df['MACDs_12_26_9'].shift(1)),
            'signal'
        ] = -1
        
        return df
    
    def get_name(self) -> str:
        return "MACD 전략"
    
    def get_description(self) -> str:
        return "MACD가 시그널선을 상향 돌파하면 매수, 하향 돌파하면 매도하는 전략입니다."


class MLStrategy(BaseStrategy):
    """머신러닝 기반 전략 (Random Forest)"""
    
    def __init__(self, lookback_period: int = 5):
        self.lookback_period = lookback_period
        self.model = None
        self.scaler = StandardScaler()
    
    def _prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """머신러닝 모델을 위한 특징 생성"""
        df = data.copy()
        
        # 기본 특징
        features = ['RSI', 'SMA_20', 'SMA_50', 'ATR', 'OBV']
        
        # 사용 가능한 특징만 선택
        available_features = [f for f in features if f in df.columns]
        
        # 과거 데이터를 특징으로 사용
        feature_df = pd.DataFrame(index=df.index)
        for feature in available_features:
            for lag in range(1, self.lookback_period + 1):
                feature_df[f'{feature}_lag_{lag}'] = df[feature].shift(lag)
        
        # 수익률 특징
        feature_df['returns_1'] = df['Close'].pct_change(1)
        feature_df['returns_5'] = df['Close'].pct_change(5)
        feature_df['returns_10'] = df['Close'].pct_change(10)
        
        return feature_df.dropna()
    
    def _prepare_labels(self, data: pd.DataFrame, forward_period: int = 5) -> pd.Series:
        """미래 수익률을 기반으로 레이블 생성"""
        future_returns = data['Close'].shift(-forward_period) / data['Close'] - 1
        labels = (future_returns > 0.02).astype(int)  # 2% 이상 상승하면 1, 아니면 0
        return labels
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        
        # 특징 준비
        features = self._prepare_features(df)
        labels = self._prepare_labels(df)
        
        # 공통 인덱스 찾기
        common_idx = features.index.intersection(labels.index)
        if len(common_idx) < 100:  # 최소 데이터 요구사항
            df['signal'] = 0
            return df
        
        X = features.loc[common_idx]
        y = labels.loc[common_idx]
        
        # 훈련/테스트 분할 (80/20)
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
        
        # 결측치 처리
        X_train = X_train.fillna(0)
        X_test = X_test.fillna(0)
        
        # 모델 훈련
        self.model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
        self.model.fit(X_train, y_train)
        
        # 전체 데이터에 대해 예측
        X_all = features.fillna(0)
        predictions = self.model.predict(X_all)
        probabilities = self.model.predict_proba(X_all)[:, 1]
        
        # 신호 생성 (높은 확률일 때만 매수)
        df['signal'] = 0
        df.loc[X_all.index, 'ml_probability'] = probabilities
        
        # 매수 신호: 확률이 0.6 이상이고 이전보다 증가
        buy_condition = (probabilities > 0.6) & (pd.Series(probabilities, index=X_all.index).shift(1) <= 0.6)
        df.loc[X_all.index[buy_condition], 'signal'] = 1
        
        # 매도 신호: 확률이 0.4 이하로 떨어짐
        sell_condition = (probabilities < 0.4) & (pd.Series(probabilities, index=X_all.index).shift(1) >= 0.4)
        df.loc[X_all.index[sell_condition], 'signal'] = -1
        
        return df
    
    def get_name(self) -> str:
        return "머신러닝 전략 (Random Forest)"
    
    def get_description(self) -> str:
        return "Random Forest 모델을 사용하여 기술적 지표와 과거 가격 패턴을 학습하고, 미래 수익률을 예측하여 매수/매도 신호를 생성하는 전략입니다."


class CombinedStrategy(BaseStrategy):
    """여러 전략을 결합한 전략"""
    
    def __init__(self):
        self.ma_strategy = MovingAverageCrossoverStrategy()
        self.rsi_strategy = RSIStrategy()
        self.macd_strategy = MACDStrategy()
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()
        
        # 각 전략 실행
        ma_signals = self.ma_strategy.generate_signals(df)['signal']
        rsi_signals = self.rsi_strategy.generate_signals(df)['signal']
        macd_signals = self.macd_strategy.generate_signals(df)['signal']
        
        # 신호 합산 (2개 이상의 전략이 동의하면 신호 생성)
        combined_signal = ma_signals + rsi_signals + macd_signals
        df['signal'] = 0
        df.loc[combined_signal >= 2, 'signal'] = 1  # 2개 이상 매수
        df.loc[combined_signal <= -2, 'signal'] = -1  # 2개 이상 매도
        
        return df
    
    def get_name(self) -> str:
        return "복합 전략 (MA + RSI + MACD)"
    
    def get_description(self) -> str:
        return "이동평균선, RSI, MACD 전략을 결합하여 2개 이상의 전략이 동의할 때만 매수/매도 신호를 생성하는 전략입니다."


class StrategyManager:
    """전략 관리 클래스"""
    
    def __init__(self):
        """전략 매니저 초기화 및 전략 등록"""
        self.strategies: Dict[str, BaseStrategy] = {
            "ma_crossover": MovingAverageCrossoverStrategy(20, 50),
            "ma_crossover_fast": MovingAverageCrossoverStrategy(10, 30),
            "rsi": RSIStrategy(30, 70),
            "rsi_aggressive": RSIStrategy(40, 60),
            "macd": MACDStrategy(),
            "ml": MLStrategy(),
            "combined": CombinedStrategy(),
        }
    
    def get_strategy(self, strategy_id: str) -> Optional[BaseStrategy]:
        """전략 ID로 전략 가져오기"""
        return self.strategies.get(strategy_id)
    
    def get_all_strategies(self) -> Dict[str, Dict]:
        """모든 전략 정보 반환"""
        result = {}
        for strategy_id, strategy in self.strategies.items():
            # 직렬화 가능한 파라미터만 추출
            params = {}
            strategy_dict = getattr(strategy, '__dict__', {})
            for key, value in strategy_dict.items():
                # 직렬화 가능한 타입만 포함
                if isinstance(value, (str, int, float, bool, type(None))):
                    params[key] = value
                elif isinstance(value, (list, tuple)):
                    # 리스트/튜플의 경우 직렬화 가능한 요소만 포함
                    params[key] = [v for v in value if isinstance(v, (str, int, float, bool, type(None)))]
                elif isinstance(value, dict):
                    # 딕셔너리의 경우 재귀적으로 처리
                    params[key] = {k: v for k, v in value.items() 
                                  if isinstance(v, (str, int, float, bool, type(None)))}
            
            result[strategy_id] = {
                "name": strategy.get_name(),
                "description": strategy.get_description(),
                "parameters": params
            }
        return result

