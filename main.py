from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Annotated
import asyncio
import httpx

from roblox_api import (
    get_asset_info,
    get_asset_locations,
    get_asset_data,
    upload_animation,
)

app = FastAPI()

def get_cookie() -> str:
    try:
        with open("cookie.txt", "r") as f:
            cookie = f.read().strip()
            if not cookie:
                raise FileNotFoundError
            return cookie
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Cookie not found. Please create a cookie.txt file with your .ROBLOSECURITY cookie.",
        )

CookieDep = Annotated[str, Depends(get_cookie)]

class ReuploadRequest(BaseModel):
    animation_ids: List[int]

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/reupload")
async def reupload_animations(request: ReuploadRequest, cookie: CookieDep):
    animation_ids = request.animation_ids
    place_id = 123456789  # Placeholder, will be replaced with actual place ID

    try:
        asset_info = await get_asset_info(animation_ids, cookie)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"Failed to get asset info: {e}")
    except httpx.RequestError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to get asset info: {e}")

    asset_requests = [
        {"assetId": asset["assetId"], "assetType": "Animation"} for asset in asset_info
    ]

    try:
        asset_locations = await get_asset_locations(asset_requests, cookie, place_id)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"Failed to get asset locations: {e}")
    except httpx.RequestError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to get asset locations: {e}")


    async def reupload_animation_task(asset_location):
        try:
            if not asset_location.get("locations"):
                return {"old_id": asset_location["assetId"], "status": "Failed", "error": "No asset location found."}
            asset_data = await get_asset_data(asset_location["locations"][0]["location"], cookie)
            new_asset_id = await upload_animation(asset_data, "Reuploaded Animation", cookie)
            return {"old_id": asset_location["assetId"], "new_id": new_asset_id, "status": "Success"}
        except httpx.HTTPStatusError as e:
            return {"old_id": asset_location["assetId"], "status": "Failed", "error": f"HTTP Error: {e.response.status_code}"}
        except httpx.RequestError as e:
            return {"old_id": asset_location["assetId"], "status": "Failed", "error": f"Request Error: {e}"}
        except Exception as e:
            return {"old_id": asset_location["assetId"], "status": "Failed", "error": str(e)}

    tasks = [reupload_animation_task(asset) for asset in asset_locations]
    results = await asyncio.gather(*tasks)

    return {"results": results}
