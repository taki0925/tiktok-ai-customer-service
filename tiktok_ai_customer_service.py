#!/usr/bin/env python3
"""
Manus + ManyChat API 整合系統
TikTok AI 智能客服自動回覆系統

功能：
1. 接收 TikTok 私訊
2. 用 Manus AI 基於產品知識庫進行回覆
3. 透過 ManyChat API 發送回覆
"""

import os
import json
import requests
from typing import Dict, Any
from openai import OpenAI

# 初始化 OpenAI 客戶端（Manus 預設配置）
client = OpenAI()

# ManyChat API 配置
MANYCHAT_API_KEY = "102755994880095:869241a7231ff566a9c68ddc2340ec52"
MANYCHAT_API_BASE = "https://api.manychat.com/fb"

# 產品知識庫
PRODUCT_KNOWLEDGE_BASE = """
# 天福健康生技完整產品資料庫

## 核心產品線

### 心血管保健系列
- **TF Lukin 赤引寶**：含蚓激酶60萬IU、薑黃BCM-95、全葡萄萃取物，促進新陳代謝、維持循環順暢
- **鑫絡暢 LKs**：心血管保健，每盒含600萬IU蚓激酶

### 睡眠保健系列
- **舒活夜好眠**：幫助入睡、調整體質、調節生理機能

### 骨骼關節系列
- **關節強**：維持骨骼與關節健康、增強體力
- **關節立**：維持關節靈活度、增強行動力

### 視力保健系列
- **愛晶亮**：含金盞花葉黃素、枸杞、黑醋栗、雨生紅球藻，維持眼睛健康、減少眼部疲勞

### 消化道保健系列
- **靚媞窈**：全方位酵素益生菌，幫助消化、調整體質、促進新陳代謝

### 美容保健系列
- **美激彤顏**：高單位細胞營養素，養顏美容、促進新陳代謝
- **愛亮白**：養顏美容、維持肌膚健康

### 體重管理系列
- **愛纖SO**：量子遠紅外線保健品，促進新陳代謝、調節生理機能
- **舒活寶**：體內環保、代謝調理
- **黃金四寶**：綜合營養補充

### 量子能量貼布系列（愛無限品牌）
- **好眠貼**：遠紅外線量子共振，幫助放鬆、舒緩疲勞
- **舒爽貼**：量子能量舒緩貼布，幫助放鬆、舒緩不適
- **享受貼**：量子能量享受貼布，幫助放鬆、提升舒適感
- **捷若飛量子足貼**：促進足部循環、舒緩疲勞

### 量子能量紡織品系列
- **量子能量舒眠眼罩**：石墨烯自動恆溫，幫助放鬆、舒緩眼部疲勞
- **能量內褲**：量子能量機能內褲，提升舒適感、維持健康
- **量子鞋墊**：量子能量足部支撐，提升足部舒適感

### 量子能量飾品系列
- **MWO 項鍊**：量子能量飾品，提升能量、維持平衡
- **圓寂之光能量項鍊**：高階量子能量飾品，提升能量、維持身心平衡
- **量子開運手鍊**：量子能量開運飾品，提升能量、帶來好運

## 公司資訊
- **公司名稱**：天福健康生技有限公司
- **官網**：https://www.tfbio.com.tw/
- **購物網**：https://tfbio168.waca.shop/
- **實體店**：愛無限量子體驗館，台中市南屯區惠中路三段15號
- **LINE 官方帳號**：@844bmpda

## 核心技術
- **QEID 量子植入技術**：將量子能量植入各種產品中
- **遠紅外線量子艙**：專利 M617707
- **量子能量保健品**：專利 M624984
"""

class TikTokAICustomerService:
    """TikTok AI 客服系統"""
    
    def __init__(self, manychat_api_key: str, product_knowledge: str):
        """初始化客服系統"""
        self.manychat_api_key = manychat_api_key
        self.product_knowledge = product_knowledge
        self.system_prompt = self._build_system_prompt()
    
    def _build_system_prompt(self) -> str:
        """建立系統提示詞"""
        return f"""你是天福健康生技的 AI 客服助手，在 TikTok 上提供 24/7 的客戶服務。

## 你的角色
- 友善、專業、耐心地回答客戶問題
- 基於產品知識庫提供準確的產品資訊
- 引導客戶到官方渠道購買或了解更多

## 產品知識庫
{self.product_knowledge}

## 回覆原則
1. **簡潔明快**：TikTok 私訊應保持簡短（100-200字以內）
2. **友善親切**：使用適當的表情符號和親切語氣
3. **準確專業**：只提供你確定的產品資訊
4. **引流導向**：適當引導客戶加入 LINE 官方帳號 @844bmpda 或訪問官網
5. **符合法規**：避免誇大宣傳，使用合規文案

## 常見問題回覆模板

### 詢問產品功效
回覆格式：簡述產品 → 核心成分 → 合規功效 → 引流

### 詢問購買方式
回覆格式：提供購買渠道 → 官網連結 → LINE 官方帳號

### 詢問店面資訊
回覆格式：店名 → 地址 → 營業時間 → 特色（如量子艙體驗）

### 詢問產品價格
回覆格式：建議查看官網或 LINE 官方帳號 @844bmpda 獲得最新價格

## 禁止事項
- 不提供醫療建議
- 不做出醫療聲稱
- 不承諾特定效果
- 不涉及個人隱私信息
"""
    
    def generate_response(self, customer_message: str, customer_id: str = None) -> str:
        """
        使用 Manus AI 生成回覆
        
        Args:
            customer_message: 客戶的私訊內容
            customer_id: 客戶 ID（用於追蹤）
        
        Returns:
            AI 生成的回覆文本
        """
        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",  # 使用 Manus 配置的模型
                messages=[
                    {
                        "role": "system",
                        "content": self.system_prompt
                    },
                    {
                        "role": "user",
                        "content": customer_message
                    }
                ],
                temperature=0.7,
                max_tokens=300,  # TikTok 私訊限制
                top_p=0.9
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            print(f"❌ 生成回覆失敗: {str(e)}")
            return "感謝你的詢問！請加入我們的 LINE 官方帳號 @844bmpda，我們的客服團隊會為你詳細解答。"
    
    def send_reply_via_manychat(self, subscriber_id: str, message: str) -> bool:
        """
        透過 ManyChat API 發送回覆
        
        Args:
            subscriber_id: ManyChat 訂閱者 ID
            message: 要發送的訊息
        
        Returns:
            是否發送成功
        """
        try:
            # ManyChat API 端點
            url = f"{MANYCHAT_API_BASE}/subscriber/{subscriber_id}/send_message"
            
            headers = {
                "Authorization": f"Bearer {self.manychat_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "messages": [
                    {
                        "type": "text",
                        "text": message
                    }
                ]
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ 訊息已發送給訂閱者 {subscriber_id}")
                return True
            else:
                print(f"❌ 發送失敗 (狀態碼: {response.status_code}): {response.text}")
                return False
        
        except Exception as e:
            print(f"❌ 發送訊息異常: {str(e)}")
            return False
    
    def process_tiktok_message(self, webhook_data: Dict[str, Any]) -> bool:
        """
        處理 TikTok 私訊 webhook
        
        Args:
            webhook_data: ManyChat webhook 數據
        
        Returns:
            是否處理成功
        """
        try:
            # 提取客戶信息
            subscriber_id = webhook_data.get("subscriber", {}).get("id")
            customer_message = webhook_data.get("message", {}).get("text")
            
            if not subscriber_id or not customer_message:
                print("❌ 缺少必要的 webhook 數據")
                return False
            
            print(f"📨 收到來自 {subscriber_id} 的訊息: {customer_message}")
            
            # 生成 AI 回覆
            ai_response = self.generate_response(customer_message, subscriber_id)
            print(f"🤖 AI 回覆: {ai_response}")
            
            # 發送回覆
            return self.send_reply_via_manychat(subscriber_id, ai_response)
        
        except Exception as e:
            print(f"❌ 處理訊息異常: {str(e)}")
            return False

def main():
    """主函數 - 測試系統"""
    
    print("=" * 60)
    print("🚀 TikTok AI 客服系統 - Manus + ManyChat 整合")
    print("=" * 60)
    
    # 初始化系統
    service = TikTokAICustomerService(MANYCHAT_API_KEY, PRODUCT_KNOWLEDGE_BASE)
    
    # 測試客戶問題
    test_messages = [
        "請問赤引寶是什麼？有什麼功效？",
        "我想購買產品，怎麼買？",
        "你們有實體店嗎？在哪裡？",
        "量子眼罩怎麼使用？",
        "能幫助我減肥嗎？"
    ]
    
    print("\n📝 測試 AI 回覆能力:\n")
    
    for i, msg in enumerate(test_messages, 1):
        print(f"客戶 {i}: {msg}")
        response = service.generate_response(msg)
        print(f"客服回覆: {response}\n")
        print("-" * 60 + "\n")

if __name__ == "__main__":
    main()
