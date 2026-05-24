from utils import logger
def generate_captions(video_path):
    logger.log("CaptionAgent", f"Generating captions for: {video_path}")
    return {"captions": ["Welcome", "This is AI", "Thanks for watching"]}
def register(bus):
    def handler(video_path):
        captions = generate_captions(video_path)
        bus.emit("captions_ready", captions)
    bus.subscribe("video_loaded", handler)
