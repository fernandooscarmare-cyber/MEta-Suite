from pydantic import BaseModel, Field
from typing import Optional, List, Any


# --- Facebook Pages ---

class FacebookPage(BaseModel):
    id: str
    name: str
    access_token: Optional[str] = None
    category: Optional[str] = None
    fan_count: Optional[int] = None
    picture: Optional[Any] = None
    link: Optional[str] = None


class FacebookPageList(BaseModel):
    data: List[FacebookPage]
    paging: Optional[Any] = None


# --- Facebook Post ---

class FacebookPostCreate(BaseModel):
    message: Optional[str] = Field(None, description="Post text content")
    link: Optional[str] = Field(None, description="URL to share")
    photo_url: Optional[str] = Field(None, description="URL of photo to attach")
    published: bool = Field(True, description="Publish immediately or save as draft")
    scheduled_publish_time: Optional[int] = Field(
        None, description="Unix timestamp for scheduled publishing"
    )


class FacebookPost(BaseModel):
    id: str
    message: Optional[str] = None
    story: Optional[str] = None
    created_time: Optional[str] = None
    permalink_url: Optional[str] = None


class FacebookPostList(BaseModel):
    data: List[FacebookPost]
    paging: Optional[Any] = None


# --- Photo Upload ---

class PhotoUploadCreate(BaseModel):
    url: Optional[str] = Field(None, description="Public URL of the photo")
    caption: Optional[str] = None
    published: bool = True


class PhotoUploadResponse(BaseModel):
    id: str
    post_id: Optional[str] = None


# --- Video Upload ---

class VideoUploadCreate(BaseModel):
    file_url: Optional[str] = Field(None, description="Public URL of the video file")
    title: Optional[str] = None
    description: Optional[str] = None
    published: bool = True
    scheduled_publish_time: Optional[int] = None


class VideoUploadResponse(BaseModel):
    id: str
    upload_session_id: Optional[str] = None


# --- Instagram ---

class InstagramMedia(BaseModel):
    id: str
    media_type: Optional[str] = None
    media_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    caption: Optional[str] = None
    timestamp: Optional[str] = None
    permalink: Optional[str] = None
    like_count: Optional[int] = None
    comments_count: Optional[int] = None


class InstagramMediaList(BaseModel):
    data: List[InstagramMedia]
    paging: Optional[Any] = None


class InstagramPostCreate(BaseModel):
    image_url: Optional[str] = Field(None, description="Public URL of image (for IMAGE type)")
    video_url: Optional[str] = Field(None, description="Public URL of video (for VIDEO type)")
    caption: Optional[str] = None
    media_type: str = Field("IMAGE", description="IMAGE or VIDEO")
    location_id: Optional[str] = None
    user_tags: Optional[List[dict]] = None


class InstagramReelCreate(BaseModel):
    video_url: str = Field(..., description="Public URL of the video")
    caption: Optional[str] = None
    share_to_feed: bool = True
    location_id: Optional[str] = None
    thumb_offset: Optional[int] = None


class InstagramPublishResponse(BaseModel):
    id: str
    container_id: Optional[str] = None
