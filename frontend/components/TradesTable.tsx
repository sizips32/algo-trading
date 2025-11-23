'use client'

interface Trade {
  date: string
  type: 'BUY' | 'SELL'
  price: number
  shares: number
  value: number
}

interface TradesTableProps {
  trades: Trade[]
}

export default function TradesTable({ trades }: TradesTableProps) {
  if (trades.length === 0) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <h2 className="text-2xl font-bold mb-4">거래 내역</h2>
        <p className="text-slate-400">거래 내역이 없습니다.</p>
      </div>
    )
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-2xl font-bold mb-4">거래 내역</h2>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-700">
              <th className="text-left py-3 px-4 text-slate-300">날짜</th>
              <th className="text-left py-3 px-4 text-slate-300">유형</th>
              <th className="text-right py-3 px-4 text-slate-300">가격</th>
              <th className="text-right py-3 px-4 text-slate-300">수량</th>
              <th className="text-right py-3 px-4 text-slate-300">금액</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((trade, index) => (
              <tr 
                key={index} 
                className="border-b border-slate-700/50 hover:bg-slate-700/50 transition-colors"
              >
                <td className="py-3 px-4">{trade.date}</td>
                <td className="py-3 px-4">
                  <span
                    className={`px-2 py-1 rounded text-sm font-semibold ${
                      trade.type === 'BUY'
                        ? 'bg-green-500/20 text-green-400'
                        : 'bg-red-500/20 text-red-400'
                    }`}
                  >
                    {trade.type === 'BUY' ? '매수' : '매도'}
                  </span>
                </td>
                <td className="py-3 px-4 text-right">${trade.price.toFixed(2)}</td>
                <td className="py-3 px-4 text-right">{trade.shares.toLocaleString()}</td>
                <td className="py-3 px-4 text-right">${trade.value.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-4 text-sm text-slate-400">
        총 거래 횟수: {trades.length}회
      </div>
    </div>
  )
}

