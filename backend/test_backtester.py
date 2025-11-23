"""
백테스터 로직 및 수학적 정확성 검증 테스트
"""
import pandas as pd
import numpy as np
from services.backtester import Backtester
from services.strategies import MovingAverageCrossoverStrategy
import sys


def test_simple_buy_sell():
    """간단한 매수/매도 시나리오 테스트"""
    print("=" * 60)
    print("테스트 1: 간단한 매수/매도 시나리오")
    print("=" * 60)
    
    # 테스트 데이터 생성 (5일치)
    dates = pd.date_range('2024-01-01', periods=5, freq='D')
    data = pd.DataFrame({
        'Open': [100, 102, 101, 103, 105],
        'High': [101, 103, 102, 104, 106],
        'Low': [99, 101, 100, 102, 104],
        'Close': [100, 102, 101, 103, 105],
        'Volume': [1000, 1100, 1050, 1200, 1300]
    }, index=dates)
    
    # 이동평균 계산
    data['SMA_20'] = data['Close'].rolling(20).mean()
    data['SMA_50'] = data['Close'].rolling(50).mean()
    
    # 수동으로 신호 생성: 1일차에 매수, 4일차에 매도
    data['signal'] = 0
    data.loc[dates[0], 'signal'] = 1  # 1일차 매수
    data.loc[dates[3], 'signal'] = -1  # 4일차 매도
    
    # 백테스트 실행
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001  # 0.1%
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    
    # 수동 계산
    print("\n[수동 계산]")
    print(f"초기 자본: ${initial_capital:,.2f}")
    
    # 1일차 매수 (가격: $100)
    buy_price = 100
    shares = int((initial_capital * (1 - commission)) / buy_price)
    buy_cost = shares * buy_price * (1 + commission)
    remaining_cash = initial_capital - buy_cost
    print(f"\n1일차 매수:")
    print(f"  주식 수: {shares}주")
    print(f"  매수가: ${buy_price:.2f}")
    print(f"  매수 비용: ${buy_cost:,.2f} (수수료 포함)")
    print(f"  남은 현금: ${remaining_cash:,.2f}")
    
    # 2일차, 3일차 자산 가치 (보유 중)
    day2_value = remaining_cash + (shares * 102)
    day3_value = remaining_cash + (shares * 101)
    print(f"\n2일차 자산 가치: ${day2_value:,.2f} (현금 ${remaining_cash:,.2f} + 주식 {shares}주 × $102)")
    print(f"3일차 자산 가치: ${day3_value:,.2f} (현금 ${remaining_cash:,.2f} + 주식 {shares}주 × $101)")
    
    # 4일차 매도 (가격: $103)
    sell_price = 103
    sell_proceeds = shares * sell_price * (1 - commission)
    final_cash = remaining_cash + sell_proceeds
    print(f"\n4일차 매도:")
    print(f"  매도가: ${sell_price:.2f}")
    print(f"  매도 수익: ${sell_proceeds:,.2f} (수수료 차감 후)")
    print(f"  최종 현금: ${final_cash:,.2f}")
    
    # 5일차 자산 가치 (현금만)
    day5_value = final_cash
    print(f"\n5일차 자산 가치: ${day5_value:,.2f} (현금만)")
    
    total_return = (day5_value - initial_capital) / initial_capital * 100
    print(f"\n총 수익률: {total_return:.2f}%")
    
    # 백테스트 결과 검증
    print("\n[백테스트 결과 검증]")
    equity_curve = results['equity_curve']
    trades = results['trades']
    
    print(f"\n거래 내역:")
    for trade in trades:
        print(f"  {trade['date'].strftime('%Y-%m-%d')}: {trade['type']} {trade['shares']}주 @ ${trade['price']:.2f} = ${trade['value']:,.2f}")
    
    print(f"\n자산 곡선:")
    for i, (date, value) in enumerate(equity_curve.items()):
        print(f"  {date.strftime('%Y-%m-%d')}: ${value:,.2f}")
    
    # 검증
    print("\n[검증 결과]")
    errors = []
    
    # 1일차 자산 가치 검증
    expected_day1 = remaining_cash + (shares * 100)
    actual_day1 = equity_curve.iloc[0]
    if abs(expected_day1 - actual_day1) > 0.01:
        errors.append(f"1일차 자산 가치 불일치: 예상 ${expected_day1:,.2f}, 실제 ${actual_day1:,.2f}")
    
    # 2일차 자산 가치 검증
    actual_day2 = equity_curve.iloc[1]
    if abs(day2_value - actual_day2) > 0.01:
        errors.append(f"2일차 자산 가치 불일치: 예상 ${day2_value:,.2f}, 실제 ${actual_day2:,.2f}")
    
    # 3일차 자산 가치 검증
    actual_day3 = equity_curve.iloc[2]
    if abs(day3_value - actual_day3) > 0.01:
        errors.append(f"3일차 자산 가치 불일치: 예상 ${day3_value:,.2f}, 실제 ${actual_day3:,.2f}")
    
    # 4일차 자산 가치 검증 (매도 후)
    actual_day4 = equity_curve.iloc[3]
    if abs(final_cash - actual_day4) > 0.01:
        errors.append(f"4일차 자산 가치 불일치: 예상 ${final_cash:,.2f}, 실제 ${actual_day4:,.2f}")
    
    # 5일차 자산 가치 검증
    actual_day5 = equity_curve.iloc[4]
    if abs(day5_value - actual_day5) > 0.01:
        errors.append(f"5일차 자산 가치 불일치: 예상 ${day5_value:,.2f}, 실제 ${actual_day5:,.2f}")
    
    # 거래 내역 검증
    if len(trades) != 2:
        errors.append(f"거래 횟수 불일치: 예상 2회, 실제 {len(trades)}회")
    else:
        buy_trade = trades[0]
        if buy_trade['shares'] != shares:
            errors.append(f"매수 주식 수 불일치: 예상 {shares}주, 실제 {buy_trade['shares']}주")
        if abs(buy_trade['value'] - buy_cost) > 0.01:
            errors.append(f"매수 비용 불일치: 예상 ${buy_cost:,.2f}, 실제 ${buy_trade['value']:,.2f}")
        
        sell_trade = trades[1]
        if abs(sell_trade['value'] - sell_proceeds) > 0.01:
            errors.append(f"매도 수익 불일치: 예상 ${sell_proceeds:,.2f}, 실제 ${sell_trade['value']:,.2f}")
    
    if errors:
        print("❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ 모든 검증 통과!")
        return True


def test_commission_calculation():
    """수수료 계산 정확성 테스트"""
    print("\n" + "=" * 60)
    print("테스트 2: 수수료 계산 정확성")
    print("=" * 60)
    
    # 테스트 데이터
    dates = pd.date_range('2024-01-01', periods=3, freq='D')
    data = pd.DataFrame({
        'Open': [100, 100, 100],
        'High': [100, 100, 100],
        'Low': [100, 100, 100],
        'Close': [100, 100, 100],
        'Volume': [1000, 1000, 1000]
    }, index=dates)
    
    data['signal'] = 0
    data.loc[dates[0], 'signal'] = 1  # 매수
    data.loc[dates[1], 'signal'] = -1  # 매도
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    trades = results['trades']
    
    print("\n[수수료 계산 검증]")
    
    # 매수 수수료 검증
    buy_trade = trades[0]
    expected_shares = int((initial_capital * (1 - commission)) / 100)
    expected_buy_cost = expected_shares * 100 * (1 + commission)
    
    print(f"매수:")
    print(f"  예상 주식 수: {expected_shares}주")
    print(f"  실제 주식 수: {buy_trade['shares']}주")
    print(f"  예상 매수 비용: ${expected_buy_cost:,.2f}")
    print(f"  실제 매수 비용: ${buy_trade['value']:,.2f}")
    print(f"  수수료: ${expected_buy_cost - (expected_shares * 100):,.2f}")
    
    # 매도 수수료 검증
    sell_trade = trades[1]
    expected_sell_proceeds = expected_shares * 100 * (1 - commission)
    
    print(f"\n매도:")
    print(f"  예상 매도 수익: ${expected_sell_proceeds:,.2f}")
    print(f"  실제 매도 수익: ${sell_trade['value']:,.2f}")
    print(f"  수수료: ${(expected_shares * 100) - expected_sell_proceeds:,.2f}")
    
    # 검증
    errors = []
    if buy_trade['shares'] != expected_shares:
        errors.append(f"매수 주식 수 불일치")
    if abs(buy_trade['value'] - expected_buy_cost) > 0.01:
        errors.append(f"매수 비용 불일치")
    if abs(sell_trade['value'] - expected_sell_proceeds) > 0.01:
        errors.append(f"매도 수익 불일치")
    
    if errors:
        print("\n❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 수수료 계산 정확!")
        return True


def test_equity_curve_consistency():
    """자산 곡선 일관성 테스트"""
    print("\n" + "=" * 60)
    print("테스트 3: 자산 곡선 일관성")
    print("=" * 60)
    
    # 테스트 데이터 (가격 상승)
    dates = pd.date_range('2024-01-01', periods=4, freq='D')
    data = pd.DataFrame({
        'Open': [100, 100, 100, 100],
        'High': [100, 100, 100, 100],
        'Low': [100, 100, 100, 100],
        'Close': [100, 105, 110, 115],  # 가격 상승
        'Volume': [1000, 1000, 1000, 1000]
    }, index=dates)
    
    data['signal'] = 0
    data.loc[dates[0], 'signal'] = 1  # 1일차 매수
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    equity_curve = results['equity_curve']
    
    print("\n[자산 곡선 검증]")
    
    # 매수 후 자산 가치 계산
    shares = int((initial_capital * (1 - commission)) / 100)
    buy_cost = shares * 100 * (1 + commission)
    remaining_cash = initial_capital - buy_cost
    
    print(f"매수 주식 수: {shares}주")
    print(f"매수 후 남은 현금: ${remaining_cash:,.2f}")
    print(f"\n일별 자산 가치:")
    
    errors = []
    for i, (date, value) in enumerate(equity_curve.items()):
        expected_value = remaining_cash + (shares * data.loc[date, 'Close'])
        print(f"  {date.strftime('%Y-%m-%d')}: 예상 ${expected_value:,.2f}, 실제 ${value:,.2f}")
        
        if abs(expected_value - value) > 0.01:
            errors.append(f"{date.strftime('%Y-%m-%d')} 자산 가치 불일치")
    
    if errors:
        print("\n❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 자산 곡선 일관성 확인!")
        return True


def test_performance_metrics():
    """성과 지표 계산 정확성 테스트"""
    print("\n" + "=" * 60)
    print("테스트 4: 성과 지표 계산")
    print("=" * 60)
    
    # 간단한 수익 시나리오
    dates = pd.date_range('2024-01-01', periods=252, freq='D')  # 1년치
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(252) * 2)  # 랜덤 워크
    
    data = pd.DataFrame({
        'Open': prices,
        'High': prices * 1.01,
        'Low': prices * 0.99,
        'Close': prices,
        'Volume': [1000] * 252
    }, index=dates)
    
    # 첫날 매수, 마지막날 매도
    data['signal'] = 0
    data.loc[dates[0], 'signal'] = 1
    data.loc[dates[-1], 'signal'] = -1
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    results = backtester._execute_backtest(data, initial_capital, commission)
    performance = backtester._calculate_performance(results['equity_curve'], initial_capital)
    
    print("\n[성과 지표 검증]")
    
    # 수동 계산
    final_capital = results['equity_curve'].iloc[-1]
    total_return_manual = (final_capital - initial_capital) / initial_capital * 100
    
    # 연환산 수익률
    days = len(results['equity_curve'])
    years = days / 252
    annualized_return_manual = ((final_capital / initial_capital) ** (1 / years) - 1) * 100
    
    print(f"초기 자본: ${initial_capital:,.2f}")
    print(f"최종 자본: ${final_capital:,.2f}")
    print(f"\n총 수익률:")
    print(f"  수동 계산: {total_return_manual:.2f}%")
    print(f"  백테스터: {performance['total_return']:.2f}%")
    
    print(f"\n연환산 수익률:")
    print(f"  수동 계산: {annualized_return_manual:.2f}%")
    print(f"  백테스터: {performance['annualized_return']:.2f}%")
    
    print(f"\n변동성: {performance['volatility']:.2f}%")
    print(f"샤프 비율: {performance['sharpe_ratio']:.2f}")
    print(f"최대 낙폭: {performance['max_drawdown']:.2f}%")
    
    # 검증
    errors = []
    if abs(total_return_manual - performance['total_return']) > 0.1:
        errors.append(f"총 수익률 불일치: 예상 {total_return_manual:.2f}%, 실제 {performance['total_return']:.2f}%")
    
    if abs(annualized_return_manual - performance['annualized_return']) > 0.5:
        errors.append(f"연환산 수익률 불일치: 예상 {annualized_return_manual:.2f}%, 실제 {performance['annualized_return']:.2f}%")
    
    if errors:
        print("\n❌ 오류 발견:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 성과 지표 계산 정확!")
        return True


def test_edge_cases():
    """엣지 케이스 테스트"""
    print("\n" + "=" * 60)
    print("테스트 5: 엣지 케이스")
    print("=" * 60)
    
    backtester = Backtester()
    initial_capital = 100000
    commission = 0.001
    
    # 테스트 5-1: 거래가 없는 경우
    print("\n[5-1] 거래가 없는 경우")
    dates = pd.date_range('2024-01-01', periods=5, freq='D')
    data_no_trades = pd.DataFrame({
        'Open': [100] * 5,
        'High': [100] * 5,
        'Low': [100] * 5,
        'Close': [100] * 5,
        'Volume': [1000] * 5,
        'signal': [0] * 5
    }, index=dates)
    
    results = backtester._execute_backtest(data_no_trades, initial_capital, commission)
    if len(results['trades']) != 0:
        print(f"❌ 거래가 없어야 하는데 {len(results['trades'])}건 발생")
        return False
    if abs(results['equity_curve'].iloc[-1] - initial_capital) > 0.01:
        print(f"❌ 자산이 변하지 않아야 하는데 ${results['equity_curve'].iloc[-1]:,.2f}로 변경됨")
        return False
    print("✅ 통과")
    
    # 테스트 5-2: 마지막에 포지션이 남아있는 경우
    print("\n[5-2] 마지막에 포지션이 남아있는 경우")
    data_open_position = pd.DataFrame({
        'Open': [100, 100, 100],
        'High': [100, 100, 100],
        'Low': [100, 100, 100],
        'Close': [100, 105, 110],
        'Volume': [1000, 1000, 1000],
        'signal': [1, 0, 0]  # 매수만 하고 매도 안함
    }, index=pd.date_range('2024-01-01', periods=3, freq='D'))
    
    results = backtester._execute_backtest(data_open_position, initial_capital, commission)
    # 마지막에 자동 매도되어야 함
    if results['trades'][-1]['type'] != 'SELL':
        print(f"❌ 마지막에 자동 매도가 되어야 하는데 {results['trades'][-1]['type']} 발생")
        return False
    if results['trades'][-1]['price'] != 110:
        print(f"❌ 마지막 매도 가격이 110이어야 하는데 {results['trades'][-1]['price']} 발생")
        return False
    print("✅ 통과")
    
    # 테스트 5-3: 수수료가 자본보다 큰 경우 (매우 작은 자본)
    print("\n[5-3] 매우 작은 자본으로 매수 시도")
    small_capital = 10
    data_small = pd.DataFrame({
        'Open': [100],
        'High': [100],
        'Low': [100],
        'Close': [100],
        'Volume': [1000],
        'signal': [1]
    }, index=pd.date_range('2024-01-01', periods=1, freq='D'))
    
    results = backtester._execute_backtest(data_small, small_capital, commission)
    # 주식 수가 0이거나 거래가 없어야 함
    if len(results['trades']) > 0 and results['trades'][0]['shares'] > 0:
        cost = results['trades'][0]['value']
        if cost > small_capital:
            print(f"❌ 거래 비용(${cost:.2f})이 자본(${small_capital:.2f})보다 큼")
            return False
    print("✅ 통과")
    
    print("\n✅ 모든 엣지 케이스 통과!")
    return True


def main():
    """모든 테스트 실행"""
    print("\n" + "=" * 60)
    print("백테스터 로직 및 수학적 정확성 검증")
    print("=" * 60)
    
    tests = [
        test_simple_buy_sell,
        test_commission_calculation,
        test_equity_curve_consistency,
        test_performance_metrics,
        test_edge_cases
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
    
    # 최종 결과
    print("\n" + "=" * 60)
    print("최종 결과")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"\n통과: {passed}/{total}")
    
    if passed == total:
        print("✅ 모든 테스트 통과! 백테스터 로직이 수학적으로 정확합니다.")
        return 0
    else:
        print("❌ 일부 테스트 실패. 코드를 검토해주세요.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

