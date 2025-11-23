'use client'

import { BacktestResponse } from '@/lib/api'
import PerformanceCards from './PerformanceCards'
import EquityCurveChart from './EquityCurveChart'
import TradesTable from './TradesTable'

interface ResultsDisplayProps {
  results: BacktestResponse
}

export default function ResultsDisplay({ results }: ResultsDisplayProps) {
  const profit = results.final_capital - results.initial_capital
  const profitPercent = ((profit / results.initial_capital) * 100).toFixed(2)
  const isProfit = profit >= 0

  return (
    <div className="space-y-6">
      {/* 전략 정보 */}
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold">{results.strategy_name}</h2>
          <div className={`px-4 py-2 rounded-lg font-semibold ${
            isProfit 
              ? 'bg-green-500/20 text-green-400 border border-green-500' 
              : 'bg-red-500/20 text-red-400 border border-red-500'
          }`}>
            {isProfit ? '+' : ''}{profitPercent}%
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div>
            <p className="text-slate-500">심볼</p>
            <p className="text-slate-200 font-semibold">{results.symbol}</p>
          </div>
          <div>
            <p className="text-slate-500">기간</p>
            <p className="text-slate-200 font-semibold">{results.period}</p>
            {results.date_range && (
              <p className="text-slate-400 text-xs mt-1">
                {results.date_range}
              </p>
            )}
          </div>
          <div>
            <p className="text-slate-500">거래 횟수</p>
            <p className="text-slate-200 font-semibold">{results.trades.length}회</p>
          </div>
        </div>
        <div className="mt-4 pt-4 border-t border-slate-700">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-slate-500 text-sm">초기 자본</p>
              <p className="text-slate-200 font-semibold">${results.initial_capital.toLocaleString()}</p>
            </div>
            <div className="text-2xl text-slate-400">→</div>
            <div className="text-right">
              <p className="text-slate-500 text-sm">최종 자본</p>
              <p className={`font-bold text-lg ${isProfit ? 'text-green-400' : 'text-red-400'}`}>
                ${results.final_capital.toLocaleString()}
              </p>
            </div>
          </div>
          <div className="mt-2 text-center">
            <p className={`text-sm font-semibold ${isProfit ? 'text-green-400' : 'text-red-400'}`}>
              {isProfit ? '수익' : '손실'}: ${Math.abs(profit).toLocaleString()} ({isProfit ? '+' : ''}{profitPercent}%)
            </p>
          </div>
        </div>
      </div>

      {/* 성과 지표 카드 */}
      <PerformanceCards performance={results.performance} />

      {/* 자산 곡선 차트 */}
      <EquityCurveChart equityCurve={results.equity_curve} />

      {/* 거래 내역 테이블 */}
      <TradesTable trades={results.trades} />
    </div>
  )
}

