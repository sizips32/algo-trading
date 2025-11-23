'use client'

import { Strategy } from '@/lib/api'

interface StrategyPanelProps {
  strategies: Strategy[]
  selectedStrategy: string | null
  onSelectStrategy: (strategyId: string) => void
}

export default function StrategyPanel({ strategies, selectedStrategy, onSelectStrategy }: StrategyPanelProps) {
  if (strategies.length === 0) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <h2 className="text-2xl font-bold mb-4">전략 선택</h2>
        <div className="text-slate-400 text-center py-8">
          <p>전략을 불러오는 중...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-2xl font-bold mb-4">전략 선택</h2>
      <div className="space-y-2 max-h-[600px] overflow-y-auto">
        {strategies.map((strategy) => (
          <div
            key={strategy.id}
            onClick={() => {
              console.log('전략 선택:', strategy.id)
              onSelectStrategy(strategy.id)
            }}
            onMouseDown={(e) => e.preventDefault()}
            className={`
              p-4 rounded-lg cursor-pointer transition-all select-none
              ${selectedStrategy === strategy.id
                ? 'bg-blue-600 border-2 border-blue-400 shadow-lg shadow-blue-500/50'
                : 'bg-slate-700 border-2 border-slate-600 hover:border-slate-500 hover:bg-slate-600'
              }
            `}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault()
                onSelectStrategy(strategy.id)
              }
            }}
          >
            <h3 className="font-semibold text-lg mb-1">{strategy.name}</h3>
            <p className="text-sm text-slate-300 line-clamp-2">{strategy.description}</p>
            {selectedStrategy === strategy.id && (
              <div className="mt-2 text-xs text-blue-200">
                ✓ 선택됨
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}

