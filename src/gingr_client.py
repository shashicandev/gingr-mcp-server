import httpx
from typing import Optional

class GingrClient:
    def __init__(self, api_key: str, app_code: str):
        self.base_url = f"https://{app_code}.gingrapp.com/api/v1"
        self.headers = {
            #"Content-Type": "application/json"
        }
        self.api_key = api_key

    async def _get(self, endpoint: str, params: dict = None):
        params["key"] = self.api_key

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{endpoint}",
                headers=self.headers,
                params=params
            )
            response.raise_for_status()
            return response.json()
        
    async def _post(self, endpoint: str, params: dict = None):
        params["key"] = self.api_key

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{endpoint}",
                headers=self.headers,
                data=params
            )
            response.raise_for_status()
            return response.json()
        
    # Appointments
    async def get_appointments(self, start_date: str = None, end_date: str = None, checked_in: bool = False):
        params = { "checked_in": checked_in }
        if start_date: params["start_date"] = start_date # YYYY-MM-DD
        if end_date: params["end_date"] = end_date # YYYY-MM-DD

        return await self._post("/reservations", params)