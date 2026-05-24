from utils import logger
def apply_style(video_path):
    logger.log("StyleAgent", f"Applying style to: {video_path}")
    return {"styled_video": f"styled_{video_path}"}
def register(bus):
    def handler(video_path):
        styled = apply_style(video_path)
        bus.emit("style_ready", styled)
    bus.subscribe("video_loaded", handler)
