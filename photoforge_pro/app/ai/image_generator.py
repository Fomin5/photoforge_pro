import asyncio
import aiohttp
import re
import random
import replicate
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import Config

class ImageGenerator:
    def __init__(self):
        self._session = None
    
    async def _get_session(self):
        if self._session is None:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def close(self):
        if self._session:
            await self._session.close()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_custom(self, prompt: str, market: str) -> bytes:
        if not Config.CUSTOM_MODEL_ID:
            raise Exception("Custom model not configured")
        
        market_hint = Config.MARKETS.get(market, "")
        final_prompt = f"{prompt}, {market_hint}, {Config.CUSTOM_TRIGGER_WORD}, product photography, 8k"
        
        output = await asyncio.to_thread(
            replicate.run,
            Config.CUSTOM_MODEL_ID,
            input={"prompt": final_prompt, "width": 1024, "height": 1024, "num_outputs": 1}
        )
        
        if output and len(output) > 0:
            session = await self._get_session()
            async with session.get(output[0]) as resp:
                if resp.status == 200:
                    return await resp.read()
        raise Exception("Generation failed")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_flux(self, prompt: str, market: str) -> bytes:
        market_hint = Config.MARKETS.get(market, "")
        full = f"{prompt}, {market_hint}, product photography, 8k, highly detailed"
        safe = re.sub(r"[^\w\s,.-]", "", full).replace(" ", "%20")
        url = f"https://image.pollinations.ai/prompt/{safe}?width=1024&height=1024&seed={random.randint(1, 10**9)}&nologo=true"
        
        session = await self._get_session()
        async with session.get(url) as resp:
            if resp.status == 200:
                return await resp.read()
        raise Exception("Flux generation failed")
