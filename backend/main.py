"""
FastAPI 백엔드 서버
알고리즘 트레이딩 시스템의 API 엔드포인트를 제공합니다.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv

from services.data_fetcher import DataFetcher
from services.technical_analysis import TechnicalAnalyzer
from services.strategies import StrategyManager
from services.backtester import Backtester

load_dotenv()

app = FastAPI(title="Algorithm Trading System", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3654",
        "http://127.0.0.1:3654",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 전역 서비스 인스턴스
data_fetcher = DataFetcher()
technical_analyzer = TechnicalAnalyzer()
strategy_manager = StrategyManager()
backtester = Backtester()


# 요청 모델
class DataFetchRequest(BaseModel):
    symbol: str
    period: str = "1y"  # 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max


class BacktestRequest(BaseModel):
    symbol: str
    period: str
    strategy: str
    initial_capital: float = 100000.0
    commission: float = 0.001


# 응답 모델
class StrategyInfo(BaseModel):
    id: str
    name: str
    description: str
    parameters: Dict[str, Any]


@app.get("/")
async def root():
    """API 상태 확인"""
    return {"status": "ok", "message": "Algorithm Trading System API"}


@app.get("/strategies", response_model=List[StrategyInfo])
async def get_strategies():
    """사용 가능한 모든 전략 목록 반환"""
    try:
        strategies = strategy_manager.get_all_strategies()
        result = []
        for strategy_id, info in strategies.items():
            try:
                # parameters가 dict가 아닌 경우 변환
                params = info.get("parameters", {})
                if not isinstance(params, dict):
                    params = {}
                
                result.append(
                    StrategyInfo(
                        id=strategy_id,
                        name=info.get("name", strategy_id),
                        description=info.get("description", ""),
                        parameters=params
                    )
                )
            except Exception as e:
                # 개별 전략 처리 실패 시 로그만 남기고 계속 진행
                print(f"전략 {strategy_id} 처리 중 오류: {str(e)}")
                continue
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"전략 목록을 가져오는데 실패했습니다: {str(e)}")


@app.post("/data/fetch")
async def fetch_data(request: DataFetchRequest):
    """Yahoo Finance에서 주식 데이터를 가져옵니다"""
    try:
        data = await data_fetcher.fetch_daily_data(request.symbol, request.period)
        if data is None or data.empty:
            raise HTTPException(
                status_code=404, 
                detail=f"데이터를 찾을 수 없습니다: {request.symbol}. 심볼이 올바른지 확인하거나 다른 기간을 시도해보세요."
            )
        
        # 기술적 지표 계산
        data_with_indicators = technical_analyzer.calculate_indicators(data)
        
        if data_with_indicators.empty:
            raise HTTPException(
                status_code=500,
                detail=f"기술적 지표 계산 후 데이터가 비어있습니다. 데이터 기간이 너무 짧을 수 있습니다."
            )
        
        return {
            "symbol": request.symbol,
            "period": request.period,
            "data": data_with_indicators.to_dict(orient="records"),
            "dates": data_with_indicators.index.strftime("%Y-%m-%d").tolist()
        }
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        # 더 자세한 에러 메시지 제공
        if "429" in error_msg or "Too Many Requests" in error_msg:
            raise HTTPException(
                status_code=429,
                detail="요청이 너무 많습니다. 잠시 후 다시 시도해주세요."
            )
        raise HTTPException(status_code=500, detail=f"데이터 수집 실패: {error_msg}")


@app.post("/backtest/run")
async def run_backtest(request: BacktestRequest):
    """백테스트를 실행합니다"""
    try:
        # 데이터 가져오기
        data = await data_fetcher.fetch_daily_data(request.symbol, request.period)
        if data is None or data.empty:
            raise HTTPException(status_code=404, detail=f"데이터를 찾을 수 없습니다: {request.symbol}")
        
        # 원본 데이터의 날짜 범위 저장 (기술적 지표 계산 후 데이터가 줄어들 수 있음)
        original_date_range = (data.index[0], data.index[-1]) if len(data) > 0 else None
        
        # 기술적 지표 계산
        data_with_indicators = technical_analyzer.calculate_indicators(data)
        
        if data_with_indicators.empty:
            raise HTTPException(
                status_code=500,
                detail="기술적 지표 계산 후 데이터가 비어있습니다. 데이터 기간이 너무 짧을 수 있습니다."
            )
        
        # 전략 실행
        strategy = strategy_manager.get_strategy(request.strategy)
        if strategy is None:
            raise HTTPException(status_code=404, detail=f"전략을 찾을 수 없습니다: {request.strategy}")
        
        # 백테스트 실행
        results = backtester.run(
            data=data_with_indicators,
            strategy=strategy,
            initial_capital=request.initial_capital,
            commission=request.commission,
            period=request.period,  # 요청한 기간 전달
            original_date_range=original_date_range  # 원본 데이터 날짜 범위 전달
        )
        
        # 심볼 정보 추가
        results["symbol"] = request.symbol
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"백테스트 실행 실패: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8234)

