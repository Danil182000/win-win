import aiohttp
from app.config import settings

class TelegramAPI:
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def get_chat_member(self, chat_id: str, user_id: int):
        """Проверяет статус пользователя в канале/чате"""
        try:
            url = f"{self.base_url}/getChatMember"
            data = {
                "chat_id": chat_id,
                "user_id": user_id
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    result = await response.json()
                    if result.get('ok'):
                        status = result['result']['status']
                        return status in ['member', 'administrator', 'creator']
                    return False
        except Exception as e:
            print(f"Ошибка проверки подписки: {e}")
            return False

telegram_api = TelegramAPI(settings.BOT_TOKEN)