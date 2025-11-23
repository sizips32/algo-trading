'use client'

import { useState } from 'react'

interface DataInputProps {
  onFetchData: (symbol: string, period: string) => void
  onRunBacktest: (symbol: string, period: string) => void
  loading: boolean
  hasData: boolean
}

export default function DataInput({ onFetchData, onRunBacktest, loading, hasData }: DataInputProps) {
  const [symbol, setSymbol] = useState('AAPL')
  const [period, setPeriod] = useState('1y')

  const periods = [
    { value: '1d', label: '1일' },
    { value: '5d', label: '5일' },
    { value: '1mo', label: '1개월' },
    { value: '3mo', label: '3개월' },
    { value: '6mo', label: '6개월' },
    { value: '1y', label: '1년' },
    { value: '2y', label: '2년' },
    { value: '5y', label: '5년' },
    { value: '10y', label: '10년' },
    { value: 'ytd', label: '올해' },
    { value: 'max', label: '전체' },
  ]

  const handleFetch = () => {
    if (symbol.trim()) {
      onFetchData(symbol.toUpperCase(), period)
    }
  }

  const handleBacktest = () => {
    if (!symbol.trim()) {
      return
    }
    if (!hasData) {
      alert('먼저 "Fetch Data" 버튼을 클릭하여 데이터를 가져와주세요.')
      return
    }
    onRunBacktest(symbol.toUpperCase(), period)
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-2xl font-bold mb-4">데이터 수집 및 백테스트</h2>
      
      <div className="space-y-4">
        {/* Symbol 입력 */}
        <div>
          <label className="block text-sm font-medium mb-2">Symbol</label>
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value)}
            placeholder="예: AAPL, TSLA, MSFT"
            className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:border-blue-500 text-white"
            disabled={loading}
          />
        </div>

        {/* Period 선택 */}
        <div>
          <label className="block text-sm font-medium mb-2">Period</label>
          <select
            value={period}
            onChange={(e) => setPeriod(e.target.value)}
            className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:border-blue-500 text-white"
            disabled={loading}
          >
            {periods.map((p) => (
              <option key={p.value} value={p.value}>
                {p.label}
              </option>
            ))}
          </select>
        </div>

        {/* 버튼들 */}
        <div className="flex gap-4">
          <button
            onClick={handleFetch}
            disabled={loading || !symbol.trim()}
            className="flex-1 px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 disabled:cursor-not-allowed rounded-lg font-semibold transition-colors flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span>데이터 로딩 중...</span>
              </>
            ) : (
              <span>Fetch Data</span>
            )}
          </button>
          
          <button
            onClick={handleBacktest}
            disabled={loading || !hasData}
            className="flex-1 px-6 py-3 bg-green-600 hover:bg-green-700 disabled:bg-slate-600 disabled:cursor-not-allowed rounded-lg font-semibold transition-colors flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span>백테스트 실행 중...</span>
              </>
            ) : (
              <span>Run Backtest</span>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

