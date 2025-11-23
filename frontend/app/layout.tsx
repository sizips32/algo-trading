import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: '알고리즘 트레이딩 시스템',
  description: 'Yahoo Finance 기반 알고리즘 트레이딩 백테스팅 시스템',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  )
}

