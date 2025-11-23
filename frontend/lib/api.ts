/**
 * API 클라이언트
 * 백엔드 API와 통신하는 함수들을 제공합니다.
 */
import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8234'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30초 타임아웃
})

// 에러 인터셉터
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // 서버가 응답했지만 에러 상태 코드
      const message = error.response.data?.detail || error.response.data?.message || '서버 오류가 발생했습니다.'
      throw new Error(message)
    } else if (error.request) {
      // 요청이 전송되었지만 응답을 받지 못함
      throw new Error('서버에 연결할 수 없습니다. 백엔드 서버가 실행 중인지 확인하세요.')
    } else {
      // 요청 설정 중 오류 발생
      throw new Error('요청을 설정하는 중 오류가 발생했습니다: ' + error.message)
    }
  }
)

export interface Strategy {
  id: string
  name: string
  description: string
  parameters: Record<string, any>
}

export interface DataFetchRequest {
  symbol: string
  period: string
}

export interface DataFetchResponse {
  symbol: string
  period: string
  data: any[]
  dates: string[]
}

export interface BacktestRequest {
  symbol: string
  period: string
  strategy: string
  initial_capital?: number
  commission?: number
}

export interface BacktestResponse {
  strategy_name: string
  symbol: string
  period: string
  date_range?: string
  initial_capital: number
  final_capital: number
  performance: {
    total_return: number
    annualized_return: number
    volatility: number
    sharpe_ratio: number
    max_drawdown: number
  }
  equity_curve: Record<string, number>
  trades: Array<{
    date: string
    type: 'BUY' | 'SELL'
    price: number
    shares: number
    value: number
  }>
  daily_returns: Record<string, number>
}

/**
 * 사용 가능한 모든 전략 목록을 가져옵니다.
 */
export async function getStrategies(): Promise<Strategy[]> {
  const response = await api.get<Strategy[]>('/strategies')
  return response.data
}

/**
 * 주식 데이터를 가져옵니다.
 */
export async function fetchData(request: DataFetchRequest): Promise<DataFetchResponse> {
  const response = await api.post<DataFetchResponse>('/data/fetch', request)
  return response.data
}

/**
 * 백테스트를 실행합니다.
 */
export async function runBacktest(request: BacktestRequest): Promise<BacktestResponse> {
  const response = await api.post<BacktestResponse>('/backtest/run', request)
  return response.data
}

