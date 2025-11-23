'use client'

interface PerformanceCardsProps {
  performance: {
    total_return: number
    annualized_return: number
    volatility: number
    sharpe_ratio: number
    max_drawdown: number
  }
}

export default function PerformanceCards({ performance }: PerformanceCardsProps) {
  const cards = [
    {
      title: '총 수익률',
      value: `${performance.total_return.toFixed(2)}%`,
      color: performance.total_return >= 0 ? 'text-green-400' : 'text-red-400',
      bgColor: performance.total_return >= 0 ? 'bg-green-500/10' : 'bg-red-500/10',
      borderColor: performance.total_return >= 0 ? 'border-green-500' : 'border-red-500'
    },
    {
      title: '연환산 수익률',
      value: `${performance.annualized_return.toFixed(2)}%`,
      color: performance.annualized_return >= 0 ? 'text-green-400' : 'text-red-400',
      bgColor: performance.annualized_return >= 0 ? 'bg-green-500/10' : 'bg-red-500/10',
      borderColor: performance.annualized_return >= 0 ? 'border-green-500' : 'border-red-500'
    },
    {
      title: '변동성',
      value: `${performance.volatility.toFixed(2)}%`,
      color: 'text-blue-400',
      bgColor: 'bg-blue-500/10',
      borderColor: 'border-blue-500'
    },
    {
      title: '샤프 비율',
      value: performance.sharpe_ratio.toFixed(2),
      color: performance.sharpe_ratio >= 1 ? 'text-green-400' : 'text-yellow-400',
      bgColor: performance.sharpe_ratio >= 1 ? 'bg-green-500/10' : 'bg-yellow-500/10',
      borderColor: performance.sharpe_ratio >= 1 ? 'border-green-500' : 'border-yellow-500'
    },
    {
      title: '최대 낙폭',
      value: `${performance.max_drawdown.toFixed(2)}%`,
      color: 'text-red-400',
      bgColor: 'bg-red-500/10',
      borderColor: 'border-red-500'
    }
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
      {cards.map((card, index) => (
        <div
          key={index}
          className={`${card.bgColor} ${card.borderColor} border-2 rounded-lg p-4`}
        >
          <h3 className="text-sm text-slate-400 mb-2">{card.title}</h3>
          <p className={`text-2xl font-bold ${card.color}`}>{card.value}</p>
        </div>
      ))}
    </div>
  )
}

