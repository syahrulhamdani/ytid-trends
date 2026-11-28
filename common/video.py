"""Module for representing a video."""
from dataclasses import dataclass
from typing import Any, Dict

THUMBNAIL_PREFERENCE = ("high", "medium", "default")


# Columns kept so the CSV schema stays stable, but YouTube no longer fills
# them: public dislike counts were removed in Dec 2021 and favoriteCount is
# always 0. Consumers should not rely on them.
DEPRECATED_STATISTICS = ("dislike", "favorite")


@dataclass
class Video:
    """Video resource instance."""
    id: str
    snippet: Dict[str, str]
    content_detail: Dict[str, str]
    statistic: Dict[str, int]

    def _best_thumbnail(self) -> Dict[str, Any]:
        """Return the highest available thumbnail, or an empty dict."""
        thumbnails = self.snippet.get("thumbnails") or {}
        for size in THUMBNAIL_PREFERENCE:
            if thumbnails.get(size):
                return thumbnails[size]
        return {}

    def to_dict(self, **kwargs):
        """Convert video instance to dictionary."""
        thumbnail = self._best_thumbnail()
        snippet = {
            "publish_time": self.snippet.get("publishedAt"),
            "channel_id": self.snippet.get("channelId"),
            "title": self.snippet.get("title"),
            "description": self.snippet.get("description"),
            "thumbnail_url": thumbnail.get("url"),
            "thumbnail_width": thumbnail.get("width"),
            "thumbnail_height": thumbnail.get("height"),
            "channel_name": self.snippet.get("channelTitle"),
            "tags": self.snippet.get("tags"),
            "category_id": self.snippet.get("categoryId"),
            "live_status": self.snippet.get(
                "liveBroadcastContent"),
            "local_title": self.snippet.get(
                "localized", {}).get("title"),
            "local_description": self.snippet.get(
                "localized", {}).get("description"),
        }
        content = {
            "duration": self.content_detail.get("duration"),
            "dimension": self.content_detail.get("dimension"),
            "definition": self.content_detail.get(
                "definition"),
            "caption": self.content_detail.get("caption"),
            "license_status": self.content_detail.get(
                "licensedContent"),
            "allowed_region": self.content_detail.get(
                "regionRestriction", {}).get("allowed"),
            "blocked_region": self.content_detail.get(
                "regionRestriction", {}).get("blocked"),
        }
        # `dislike` and `favorite` are kept for schema compatibility only;
        # see DEPRECATED_STATISTICS.
        statistic = {
            "view": self.statistic.get("viewCount"),
            "like": self.statistic.get("likeCount"),
            "dislike": self.statistic.get("dislikeCount"),
            "favorite": self.statistic.get("favoriteCount"),
            "comment": self.statistic.get("commentCount")
        }
        video_id = {"video_id": self.id}

        return dict(**video_id, **snippet, **content, **statistic, **kwargs)
