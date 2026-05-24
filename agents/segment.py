from utils import logger
def segment_video(video_path):
    logger.log("SegmentAgent", f"Segmenting video: {video_path}")
    return {"segments": ["intro", "main", "outro"]}
def register(bus):
    def handler(video_path):
        segments = segment_video(video_path)
        bus.emit("segments_ready", segments)
    bus.subscribe("video_loaded", handler)
