import httpx
from typing import List, Dict, Any

ROBLOX_API_BASE_URL = "https://web.roblox.com"
DEVELOP_API_BASE_URL = "https://develop.roblox.com"
ASSET_DELIVERY_API_BASE_URL = "https://assetdelivery.roblox.com"
IDE_API_BASE_URL = "https://ide.roblox.com"

async def get_asset_info(asset_ids: List[int], cookie: str) -> List[Dict[str, Any]]:
    """
    Gets information about a batch of assets.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{DEVELOP_API_BASE_URL}/v1/assets",
            json={"assetIds": asset_ids},
            cookies={".ROBLOSECURITY": cookie},
        )
        response.raise_for_status()
        return response.json()["data"]

async def get_asset_locations(asset_requests: List[Dict[str, Any]], cookie: str, place_id: int) -> List[Dict[str, Any]]:
    """
    Gets the locations of a batch of assets.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{ASSET_DELIVERY_API_BASE_URL}/v2/assets/batch",
            json=asset_requests,
            cookies={".ROBLOSECURITY": cookie},
            params={"placeId": place_id},
        )
        response.raise_for_status()
        return response.json()

async def get_asset_data(asset_location: str, cookie: str) -> bytes:
    """
    Gets the asset data from a given location.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(
            asset_location,
            cookies={".ROBLOSECURITY": cookie},
        )
        response.raise_for_status()
        return response.content

async def upload_animation(asset_data: bytes, asset_name: str, cookie: str, group_id: int = None) -> int:
    """
    Uploads an animation to Roblox.
    """
    params = {
        "assetType": "Animation",
        "name": asset_name,
        "description": "",
    }
    if group_id:
        params["groupId"] = group_id

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{IDE_API_BASE_URL}/v1/assets/upload/animation",
            data=asset_data,
            params=params,
            cookies={".ROBLOSECURITY": cookie},
            headers={"Content-Type": "application/octet-stream"},
        )
        response.raise_for_status()
        return response.json()["assetId"]
