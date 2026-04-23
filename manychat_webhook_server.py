#!/usr/bin/env python3
"""
ManyChat Webhook 接收器
接收 TikTok 私訊並透過 AI 自動回覆
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import asyncio
import json
import hmac
import hashlib
import os
from typing import Dict, Any
import uvicorn

from tiktok_ai_customer_service import TikTokAICustomerService, MANYCHAT_API_KEY, PRODUCT_KNOWLEDGE_BASE

# 初始化 FastAPI 應用
app = FastAPI(title="TikTok AI Customer Service", version="1.0.0")

# 初始化客服系統
service = TikTokAICustomerService(MANYCHAT_API_KEY, PRODUCT_KNOWLEDGE_BASE)

# ManyChat Webhook 密鑰（需要在 ManyChat 後台設定）
MANYCHAT_WEBHOOK_SECRET = os.environ.get("MANYCHAT_WEBHOOK_SECRET", "your_webhook_secret")

def verify_webhook_signature(request_body: str, signature: str) -> bool:
    """
    驗證 ManyChat webhook 簽名
    
    Args:
        request_body: 原始請求體
        signature: 提供的簽名
    
    Returns:
        簽名是否有效
    """
    expected_signature = hmac.new(
        MANYCHAT_WEBHOOK_SECRET.encode(),
        request_body.encode(),
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)

@app.post("/webhook/tiktok")
async def receive_tiktok_message(request: Request):
    """
    接收 TikTok 私訊 webhook
    
    ManyChat 會在以下事件時發送 webhook：
    - 新私訊
    - 客戶互動
    - 訂閱者更新
    """
    try:
        # 獲取請求體
        body = await request.body()
        body_str = body.decode()
        
        # 驗證簽名（可選，取決於 ManyChat 設定）
        signature = request.headers.get("X-ManyChat-Signature", "")
        # if signature and not verify_webhook_signature(body_str, signature):
        #     raise HTTPException(status_code=401, detail="Invalid signature")
        
        # 解析 JSON
        webhook_data = json.loads(body_str)
        
        print(f"📨 收到 Webhook: {json.dumps(webhook_data, indent=2, ensure_ascii=False)}")
        
        # 檢查是否是私訊事件
        if webhook_data.get("event") == "message:new":
            # 非同步處理訊息
            asyncio.create_task(process_message_async(webhook_data))
            
            return JSONResponse(
                status_code=200,
                content={"status": "received", "message": "訊息已接收，正在處理"}
            )
        
        # 其他事件類型
        return JSONResponse(
            status_code=200,
            content={"status": "ok", "message": "事件已接收"}
        )
    
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON")
    except Exception as e:
        print(f"❌ Webhook 處理異常: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_message_async(webhook_data: Dict[str, Any]):
    """
    非同步處理訊息
    """
    try:
        # 提取訊息信息
        subscriber_id = webhook_data.get("subscriber", {}).get("id")
        message_text = webhook_data.get("message", {}).get("text", "")
        
        if not subscriber_id or not message_text:
            print("❌ 缺少必要信息")
            return
        
        print(f"🔄 開始處理訊息...")
        
        # 生成 AI 回覆
        ai_response = service.generate_response(message_text, subscriber_id)
        
        # 發送回覆
        success = service.send_reply_via_manychat(subscriber_id, ai_response)
        
        if success:
            print(f"✅ 訊息已自動回覆")
        else:
            print(f"⚠️ 自動回覆失敗，請檢查 API 設定")
    
    except Exception as e:
        print(f"❌ 非同步處理異常: {str(e)}")

@app.get("/health")
async def health_check():
    """健康檢查端點"""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "TikTok AI Customer Service",
            "version": "1.0.0"
        }
    )

@app.get("/")
async def root():
    """根端點"""
    return JSONResponse(
        status_code=200,
        content={
            "service": "TikTok AI Customer Service - Manus + ManyChat Integration",
            "endpoints": {
                "webhook": "/webhook/tiktok (POST)",
                "health": "/health (GET)"
            },
            "docs": "/docs"
        }
    )

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 ManyChat Webhook 伺服器啟動")
    print("=" * 60)
    print(f"📍 Webhook 端點: http://localhost:8000/webhook/tiktok")
    print(f"📍 健康檢查: http://localhost:8000/health")
    print(f"📍 API 文檔: http://localhost:8000/docs")
    print("=" * 60)
    
    # 啟動伺服器
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
