'use client'

import { useState, useEffect } from 'react'
import StrategyPanel from './StrategyPanel'
import DataInput from './DataInput'
import ResultsDisplay from './ResultsDisplay'
import { getStrategies, fetchData, runBacktest, Strategy, DataFetchResponse, BacktestResponse } from '@/lib/api'

export default function Dashboard() {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [selectedStrategy, setSelectedStrategy] = useState<string | null>(null)
  const [marketData, setMarketData] = useState<DataFetchResponse | null>(null)
  const [backtestResults, setBacktestResults] = useState<BacktestResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // 전략 목록 로드
  useEffect(() => {
    loadStrategies()
  }, [])

  const loadStrategies = async () => {
    try {
      const data = await getStrategies()
      console.log('전략 목록 로드:', data)
      setStrategies(data)
      if (data.length > 0 && !selectedStrategy) {
        console.log('기본 전략 선택:', data[0].id)
        setSelectedStrategy(data[0].id)
      }
    } catch (err: any) {
      console.error('전략 로드 오류:', err)
      setError('전략 목록을 불러오는데 실패했습니다: ' + err.message)
    }
  }

  const handleDataFetch = async (symbol: string, period: string) => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchData({ symbol, period })
      setMarketData(data)
      setBacktestResults(null) // 새 데이터를 가져오면 이전 결과 초기화
    } catch (err: any) {
      setError('데이터를 불러오는데 실패했습니다: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleBacktest = async (symbol: string, period: string) => {
    // 전략 선택 확인
    if (!selectedStrategy) {
      setError('전략을 선택해주세요.')
      return
    }

    // 데이터가 없으면 먼저 가져오기
    if (!marketData || marketData.symbol !== symbol || marketData.period !== period) {
      setError('데이터를 먼저 가져와주세요.')
      // 자동으로 데이터를 가져오는 옵션 (선택사항)
      // await handleDataFetch(symbol, period)
      return
    }

    setLoading(true)
    setError(null)
    setBacktestResults(null) // 이전 결과 초기화
    
    try {
      const results = await runBacktest({
        symbol,
        period,
        strategy: selectedStrategy,
        initial_capital: 100000,
        commission: 0.001
      })
      setBacktestResults(results)
    } catch (err: any) {
      setError('백테스트 실행에 실패했습니다: ' + err.message)
      setBacktestResults(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-4xl font-bold mb-8 text-center">알고리즘 트레이딩 시스템</h1>
        
        {error && (
          <div className="bg-red-500/20 border border-red-500 text-red-200 px-4 py-3 rounded mb-4 flex items-center justify-between">
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="text-red-300 hover:text-red-100 ml-4"
            >
              ✕
            </button>
          </div>
        )}

        {loading && (
          <div className="bg-blue-500/20 border border-blue-500 text-blue-200 px-4 py-3 rounded mb-4 flex items-center gap-3">
            <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <span>처리 중...</span>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* 왼쪽 패널: 전략 선택 */}
          <div className="lg:col-span-1">
            <StrategyPanel
              strategies={strategies}
              selectedStrategy={selectedStrategy}
              onSelectStrategy={(id) => {
                console.log('전략 선택 핸들러 호출:', id)
                setSelectedStrategy(id)
              }}
            />
          </div>

          {/* 오른쪽 메인 영역 */}
          <div className="lg:col-span-3 space-y-6">
            {/* 데이터 입력 */}
            <DataInput
              onFetchData={handleDataFetch}
              onRunBacktest={handleBacktest}
              loading={loading}
              hasData={!!marketData}
            />

            {/* 결과 표시 */}
            {backtestResults && (
              <ResultsDisplay results={backtestResults} />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

