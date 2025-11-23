"""
백테스팅 엔진
트레이딩 전략의 성과를 시뮬레이션하고 분석합니다.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from services.strategies import BaseStrategy


class Backtester:
    """백테스팅 엔진 클래스"""
    
    def __init__(self):
        """백테스터 초기화"""
        pass
    
    def run(
        self,
        data: pd.DataFrame,
        strategy: BaseStrategy,
        initial_capital: float = 100000.0,
        commission: float = 0.001,
        period: Optional[str] = None,
        original_date_range: Optional[tuple] = None
    ) -> Dict[str, Any]:
        """
        백테스트를 실행합니다.
        
        Args:
            data: 기술적 지표가 포함된 데이터프레임
            strategy: 실행할 전략
            initial_capital: 초기 자본금
            commission: 거래 수수료율 (예: 0.001 = 0.1%)
        
        Returns:
            백테스트 결과 딕셔너리
        """
        # 전략 신호 생성
        data_with_signals = strategy.generate_signals(data.copy())
        
        # 백테스트 실행
        results = self._execute_backtest(
            data_with_signals,
            initial_capital,
            commission
        )
        
        # 성과 지표 계산
        performance = self._calculate_performance(
            results['equity_curve'],
            initial_capital
        )
        
        # 거래 내역 정리
        trades = self._format_trades(results['trades'])
        
        # 날짜를 문자열로 변환하여 JSON 직렬화 가능하게 만듦
        equity_curve_dict = {
            str(date): float(value) 
            for date, value in results['equity_curve'].items()
        }
        daily_returns_dict = {
            str(date): float(value) 
            for date, value in results['daily_returns'].items()
        }
        
        # 기간 표시: 요청한 period를 한국어로 변환
        period_map = {
            '1d': '1일',
            '5d': '5일',
            '1mo': '1개월',
            '3mo': '3개월',
            '6mo': '6개월',
            '1y': '1년',
            '2y': '2년',
            '5y': '5년',
            '10y': '10년',
            'ytd': '올해',
            'max': '전체'
        }
        
        if period and period in period_map:
            period_display = period_map[period]
        elif period:
            period_display = period
        else:
            period_display = f"{data.index[0].strftime('%Y-%m-%d')} ~ {data.index[-1].strftime('%Y-%m-%d')}"
        
        # 날짜 범위: 원본 데이터 범위가 있으면 사용, 없으면 현재 데이터 범위 사용
        if original_date_range and len(original_date_range) == 2:
            date_range_str = f"{original_date_range[0].strftime('%Y-%m-%d')} ~ {original_date_range[1].strftime('%Y-%m-%d')}"
        elif len(data) > 0:
            date_range_str = f"{data.index[0].strftime('%Y-%m-%d')} ~ {data.index[-1].strftime('%Y-%m-%d')}"
        else:
            date_range_str = "N/A"
        
        # 최종 자본 계산 (안전하게)
        final_capital = initial_capital
        if len(results['equity_curve']) > 0:
            final_capital = float(results['equity_curve'].iloc[-1])
        
        return {
            "strategy_name": strategy.get_name(),
            "symbol": str(data.index[0]) if len(data) > 0 else "N/A",
            "period": period_display,
            "date_range": date_range_str,
            "initial_capital": initial_capital,
            "final_capital": final_capital,
            "performance": performance,
            "equity_curve": equity_curve_dict,
            "trades": trades,
            "daily_returns": daily_returns_dict
        }
    
    def _execute_backtest(
        self,
        data: pd.DataFrame,
        initial_capital: float,
        commission: float
    ) -> Dict[str, pd.Series]:
        """백테스트 실행 로직"""
        capital = initial_capital
        position = 0  # 보유 주식 수
        trades = []
        equity_curve = []
        daily_returns = []
        
        prev_equity = initial_capital
        
        for i, (date, row) in enumerate(data.iterrows()):
            signal = row.get('signal', 0)
            price = row['Close']
            
            # 매수 신호
            if signal == 1 and position == 0:
                # 가능한 주식 수 계산 (수수료 고려)
                shares = int((capital * (1 - commission)) / price)
                if shares > 0:
                    cost = shares * price * (1 + commission)
                    if cost <= capital:
                        position = shares
                        capital -= cost
                        trades.append({
                            'date': date,
                            'type': 'BUY',
                            'price': price,
                            'shares': shares,
                            'value': cost
                        })
            
            # 매도 신호
            elif signal == -1 and position > 0:
                proceeds = position * price * (1 - commission)
                capital += proceeds
                trades.append({
                    'date': date,
                    'type': 'SELL',
                    'price': price,
                    'shares': position,
                    'value': proceeds
                })
                position = 0
            
            # 현재 자산 가치 계산
            current_value = capital + (position * price)
            equity_curve.append(current_value)
            
            # 일일 수익률 계산
            if i > 0:
                daily_return = (current_value - prev_equity) / prev_equity
                daily_returns.append(daily_return)
            else:
                daily_returns.append(0.0)
            
            prev_equity = current_value
        
        # 최종 매도 (백테스트 종료 시)
        if position > 0:
            final_price = data.iloc[-1]['Close']
            proceeds = position * final_price * (1 - commission)
            capital += proceeds
            trades.append({
                'date': data.index[-1],
                'type': 'SELL',
                'price': final_price,
                'shares': position,
                'value': proceeds
            })
            position = 0
        
        return {
            'equity_curve': pd.Series(equity_curve, index=data.index),
            'daily_returns': pd.Series(daily_returns, index=data.index),
            'trades': trades
        }
    
    def _calculate_performance(
        self,
        equity_curve: pd.Series,
        initial_capital: float
    ) -> Dict[str, float]:
        """성과 지표 계산"""
        if len(equity_curve) == 0:
            return {}
        
        final_capital = equity_curve.iloc[-1]
        total_return = (final_capital - initial_capital) / initial_capital * 100
        
        # 일일 수익률 계산
        daily_returns = equity_curve.pct_change().dropna()
        
        if len(daily_returns) == 0:
            return {
                "total_return": total_return,
                "annualized_return": 0.0,
                "volatility": 0.0,
                "sharpe_ratio": 0.0,
                "max_drawdown": 0.0
            }
        
        # 연환산 수익률
        days = len(equity_curve)
        years = days / 252  # 거래일 기준
        annualized_return = ((final_capital / initial_capital) ** (1 / years) - 1) * 100 if years > 0 else 0
        
        # 변동성 (연환산)
        volatility = daily_returns.std() * np.sqrt(252) * 100
        
        # 샤프 비율 (무위험 수익률 0% 가정)
        sharpe_ratio = (annualized_return / volatility) if volatility > 0 else 0
        
        # 최대 낙폭 (Maximum Drawdown)
        cumulative = (1 + daily_returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max * 100
        max_drawdown = abs(drawdown.min())
        
        # 승률 계산 (거래 내역 필요)
        # 여기서는 간단히 생략하고, trades에서 계산하도록 함
        
        return {
            "total_return": round(total_return, 2),
            "annualized_return": round(annualized_return, 2),
            "volatility": round(volatility, 2),
            "sharpe_ratio": round(sharpe_ratio, 2),
            "max_drawdown": round(max_drawdown, 2)
        }
    
    def _format_trades(self, trades: List[Dict]) -> List[Dict]:
        """거래 내역 포맷팅"""
        formatted_trades = []
        for trade in trades:
            formatted_trades.append({
                'date': trade['date'].strftime('%Y-%m-%d') if hasattr(trade['date'], 'strftime') else str(trade['date']),
                'type': trade['type'],
                'price': round(trade['price'], 2),
                'shares': trade['shares'],
                'value': round(trade['value'], 2)
            })
        return formatted_trades

