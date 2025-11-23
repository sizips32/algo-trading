"""
백테스터 고급 검증 테스트
- 여러 번의 매수/매도 시나리오
- 실제 전략 사용
- 수수료 누적 검증
- 일일 수익률 계산 정확성
"""
import pandas as pd
import numpy as np
from services.backtester import Backtester
from services.strategies import MovingAverageCrossoverStrategy
from services.data_fetcher import DataFetcher
from services.technical_analysis import TechnicalAnalyzer
import asyncio
import sys


def test_multiple_trades():
    """여러 번의 매수/매도 시나리오 테스트"""
    print("=" * 60)
    print("고급 테스트 1: 여러 번의 매수/매도")
    print("=" * 60)
    
    # 테스트 데이터 (10일치, 가격 변동)
    dates = pd.date_range('2024-01-01', periods=10, freq='D')
    prices = [100, 102, 98, 101, 105, 103, 107, 104, 109, 106]
    
    data = pd.DataFrame({
        'Open': prices,
        'High': [p * 1.01 for p in prices],
        'Low': [p * 0.99 for p in prices],
        'Close': prices,
        'Volume': [1000] * 10
    }, index=dates)
    
    # 신호: 1일차 매수, 4일차 매도, 5일차 매수, 8일차 매도
    data['signal'] = 0
    data.loc[dates[0], 'signal'] = 1   # 매수
    data.loc[dates[3], 'signal'] = -1  # 매도
    data.loc[dates[4], 'signal'] = 1  # 매수
    data.loc[dates[7], 'signal'] = -1 # 매도
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    trades = results['trades']
    equity_curve = results['equity_curve']
    
    print("\n[거래 내역]")
    for i, trade in enumerate(trades):
        print(f"{i+1}. {trade['date'].strftime('%Y-%m-%d')}: {trade['type']} {trade['shares']}주 @ ${trade['price']:.2f} = ${trade['value']:,.2f}")
    
    print(f"\n[자산 곡선 요약]")
    print(f"초기: ${equity_curve.iloc[0]:,.2f}")
    print(f"최종: ${equity_curve.iloc[-1]:,.2f}")
    print(f"수익률: {(equity_curve.iloc[-1] / initial_capital - 1) * 100:.2f}%")
    
    # 수동 계산 검증
    print("\n[수동 계산 검증]")
    capital = initial_capital
    
    # 첫 번째 거래: 1일차 매수 @ $100
    shares1 = int((capital * (1 - commission)) / 100)
    cost1 = shares1 * 100 * (1 + commission)
    capital -= cost1
    print(f"1일차 매수 후 자본: ${capital:,.2f}, 주식: {shares1}주")
    
    # 4일차 매도 @ $101
    proceeds1 = shares1 * 101 * (1 - commission)
    capital += proceeds1
    print(f"4일차 매도 후 자본: ${capital:,.2f}")
    
    # 5일차 매수 @ $105
    shares2 = int((capital * (1 - commission)) / 105)
    cost2 = shares2 * 105 * (1 + commission)
    capital -= cost2
    print(f"5일차 매수 후 자본: ${capital:,.2f}, 주식: {shares2}주")
    
    # 8일차 매도 @ $104
    proceeds2 = shares2 * 104 * (1 - commission)
    capital += proceeds2
    print(f"8일차 매도 후 자본: ${capital:,.2f}")
    
    # 검증
    expected_final = capital
    actual_final = equity_curve.iloc[-1]
    
    print(f"\n[검증]")
    print(f"예상 최종 자본: ${expected_final:,.2f}")
    print(f"실제 최종 자본: ${actual_final:,.2f}")
    
    if abs(expected_final - actual_final) > 0.01:
        print("❌ 최종 자본 불일치!")
        return False
    else:
        print("✅ 통과!")
        return True


def test_daily_returns_calculation():
    """일일 수익률 계산 정확성 테스트"""
    print("\n" + "=" * 60)
    print("고급 테스트 2: 일일 수익률 계산")
    print("=" * 60)
    
    dates = pd.date_range('2024-01-01', periods=5, freq='D')
    data = pd.DataFrame({
        'Open': [100, 100, 100, 100, 100],
        'High': [100, 100, 100, 100, 100],
        'Low': [100, 100, 100, 100, 100],
        'Close': [100, 105, 110, 108, 112],
        'Volume': [1000, 1000, 1000, 1000, 1000],
        'signal': [1, 0, 0, 0, 0]  # 첫날만 매수
    }, index=dates)
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    equity_curve = results['equity_curve']
    daily_returns = results['daily_returns']
    
    print("\n[일일 수익률 검증]")
    
    # 수동 계산
    shares = int((initial_capital * (1 - commission)) / 100)
    buy_cost = shares * 100 * (1 + commission)
    remaining_cash = initial_capital - buy_cost
    
    prev_equity = initial_capital
    errors = []
    
    for i, (date, equity) in enumerate(equity_curve.items()):
        if i == 0:
            expected_return = 0.0  # 첫날은 수익률 0
        else:
            expected_return = (equity - prev_equity) / prev_equity
        
        actual_return = daily_returns.loc[date]
        
        print(f"{date.strftime('%Y-%m-%d')}: 예상 {expected_return*100:.4f}%, 실제 {actual_return*100:.4f}%")
        
        if abs(expected_return - actual_return) > 0.0001:
            errors.append(f"{date.strftime('%Y-%m-%d')} 수익률 불일치")
        
        prev_equity = equity
    
    if errors:
        print("\n❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 일일 수익률 계산 정확!")
        return True


def test_sharpe_ratio_calculation():
    """샤프 비율 계산 정확성 테스트"""
    print("\n" + "=" * 60)
    print("고급 테스트 3: 샤프 비율 계산")
    print("=" * 60)
    
    # 안정적인 수익 시나리오 (낮은 변동성)
    dates = pd.date_range('2024-01-01', periods=252, freq='D')
    np.random.seed(42)
    # 작은 변동성으로 안정적인 상승
    returns = np.random.normal(0.0005, 0.01, 252)  # 일일 평균 0.05%, 표준편차 1%
    prices = 100 * np.cumprod(1 + returns)
    
    data = pd.DataFrame({
        'Open': prices,
        'High': prices * 1.005,
        'Low': prices * 0.995,
        'Close': prices,
        'Volume': [1000] * 252,
        'signal': [0] * 252
    }, index=dates)
    
    # 첫날 매수, 마지막날 매도
    data.loc[dates[0], 'signal'] = 1
    data.loc[dates[-1], 'signal'] = -1
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    performance = backtester._calculate_performance(results['equity_curve'], initial_capital)
    
    # 수동 계산
    equity_curve = results['equity_curve']
    daily_returns_manual = equity_curve.pct_change().dropna()
    
    # 연환산 수익률
    final_capital = equity_curve.iloc[-1]
    days = len(equity_curve)
    years = days / 252
    annualized_return_manual = ((final_capital / initial_capital) ** (1 / years) - 1) * 100
    
    # 연환산 변동성
    volatility_manual = daily_returns_manual.std() * np.sqrt(252) * 100
    
    # 샤프 비율 (무위험 수익률 0% 가정)
    sharpe_manual = (annualized_return_manual / volatility_manual) if volatility_manual > 0 else 0
    
    print("\n[샤프 비율 검증]")
    print(f"연환산 수익률:")
    print(f"  수동 계산: {annualized_return_manual:.2f}%")
    print(f"  백테스터: {performance['annualized_return']:.2f}%")
    
    print(f"\n변동성:")
    print(f"  수동 계산: {volatility_manual:.2f}%")
    print(f"  백테스터: {performance['volatility']:.2f}%")
    
    print(f"\n샤프 비율:")
    print(f"  수동 계산: {sharpe_manual:.2f}")
    print(f"  백테스터: {performance['sharpe_ratio']:.2f}")
    
    # 검증
    errors = []
    if abs(annualized_return_manual - performance['annualized_return']) > 0.5:
        errors.append("연환산 수익률 불일치")
    if abs(volatility_manual - performance['volatility']) > 0.5:
        errors.append("변동성 불일치")
    if abs(sharpe_manual - performance['sharpe_ratio']) > 0.1:
        errors.append("샤프 비율 불일치")
    
    if errors:
        print("\n❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 샤프 비율 계산 정확!")
        return True


def test_max_drawdown_calculation():
    """최대 낙폭 계산 정확성 테스트"""
    print("\n" + "=" * 60)
    print("고급 테스트 4: 최대 낙폭 계산")
    print("=" * 60)
    
    # 명확한 낙폭이 있는 시나리오
    dates = pd.date_range('2024-01-01', periods=10, freq='D')
    # 가격: 100 -> 120 -> 80 -> 100 (최대 낙폭: 40/120 = 33.33%)
    prices = [100, 110, 120, 115, 100, 80, 85, 90, 95, 100]
    
    data = pd.DataFrame({
        'Open': prices,
        'High': [p * 1.01 for p in prices],
        'Low': [p * 0.99 for p in prices],
        'Close': prices,
        'Volume': [1000] * 10,
        'signal': [1, 0, 0, 0, 0, 0, 0, 0, 0, -1]  # 첫날 매수, 마지막날 매도
    }, index=dates)
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    performance = backtester._calculate_performance(results['equity_curve'], initial_capital)
    
    # 수동 계산
    equity_curve = results['equity_curve']
    daily_returns = equity_curve.pct_change().dropna()
    cumulative = (1 + daily_returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max * 100
    max_drawdown_manual = abs(drawdown.min())
    
    print("\n[최대 낙폭 검증]")
    print(f"수동 계산: {max_drawdown_manual:.2f}%")
    print(f"백테스터: {performance['max_drawdown']:.2f}%")
    
    if abs(max_drawdown_manual - performance['max_drawdown']) > 0.1:
        print("❌ 최대 낙폭 불일치!")
        return False
    else:
        print("✅ 최대 낙폭 계산 정확!")
        return True


async def test_real_strategy():
    """실제 전략을 사용한 통합 테스트"""
    print("\n" + "=" * 60)
    print("고급 테스트 5: 실제 전략 통합 테스트")
    print("=" * 60)
    
    try:
        fetcher = DataFetcher()
        analyzer = TechnicalAnalyzer()
        strategy = MovingAverageCrossoverStrategy(short_period=20, long_period=50)
        backtester = Backtester()
        
        # 충분한 기간 데이터로 테스트 (200일 이동평균선을 위해 최소 1년)
        print("\n데이터 수집 중...")
        data = await fetcher.fetch_daily_data('AAPL', '1y')
        
        if data is None or data.empty:
            print("❌ 데이터 수집 실패")
            return False
        
        print(f"수집된 데이터: {len(data)}일")
        
        # 기술적 지표 계산
        print("기술적 지표 계산 중...")
        data_with_indicators = analyzer.calculate_indicators(data)
        
        if data_with_indicators.empty:
            print("❌ 지표 계산 후 데이터가 비어있음")
            return False
        
        print(f"지표 계산 후 데이터: {len(data_with_indicators)}일")
        
        # 전략 신호 생성
        print("전략 신호 생성 중...")
        data_with_signals = strategy.generate_signals(data_with_indicators)
        
        # 신호 개수 확인
        buy_signals = (data_with_signals['signal'] == 1).sum()
        sell_signals = (data_with_signals['signal'] == -1).sum()
        print(f"매수 신호: {buy_signals}개, 매도 신호: {sell_signals}개")
        
        # 백테스트 실행
        print("백테스트 실행 중...")
        initial_capital = 100000
        commission = 0.001
        
        results = backtester._execute_backtest(
            data_with_signals,
            initial_capital,
            commission
        )
        
        # 성과 지표 계산
        performance = backtester._calculate_performance(
            results['equity_curve'],
            initial_capital
        )
        
        print("\n[백테스트 결과]")
        print(f"초기 자본: ${initial_capital:,.2f}")
        print(f"최종 자본: ${results['equity_curve'].iloc[-1]:,.2f}")
        print(f"총 수익률: {performance['total_return']:.2f}%")
        print(f"연환산 수익률: {performance['annualized_return']:.2f}%")
        print(f"변동성: {performance['volatility']:.2f}%")
        print(f"샤프 비율: {performance['sharpe_ratio']:.2f}")
        print(f"최대 낙폭: {performance['max_drawdown']:.2f}%")
        print(f"거래 횟수: {len(results['trades'])}회")
        
        # 기본 검증
        if results['equity_curve'].iloc[-1] < 0:
            print("❌ 최종 자본이 음수!")
            return False
        
        if len(results['trades']) % 2 != 0:
            print("⚠️  거래 횟수가 홀수 (마지막에 자동 매도 포함)")
        
        print("\n✅ 실제 전략 통합 테스트 통과!")
        return True
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """모든 고급 테스트 실행"""
    print("\n" + "=" * 60)
    print("백테스터 고급 검증 테스트")
    print("=" * 60)
    
    tests = [
        test_multiple_trades,
        test_daily_returns_calculation,
        test_sharpe_ratio_calculation,
        test_max_drawdown_calculation,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n❌ 테스트 실행 중 오류 발생: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    # 비동기 테스트 실행
    print("\n실제 전략 통합 테스트 실행 중...")
    try:
        real_strategy_result = asyncio.run(test_real_strategy())
        results.append(real_strategy_result)
    except Exception as e:
        print(f"❌ 실제 전략 테스트 실행 중 오류: {e}")
        results.append(False)
    
    # 최종 결과
    print("\n" + "=" * 60)
    print("최종 결과")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"\n통과: {passed}/{total}")
    
    if passed == total:
        print("✅ 모든 고급 테스트 통과!")
        return 0
    else:
        print("❌ 일부 테스트 실패.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

