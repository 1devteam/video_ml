from utils.bus import Bus
from agents import segment, caption, style
from utils import logger

def main():
    video_path = "data/assets/sample.mp4"
    logger.log("Orchestrator", f"Starting pipeline for {video_path}")
    bus = Bus()
    segment.register(bus)
    caption.register(bus)
    style.register(bus)
    bus.emit("video_loaded", video_path)

if __name__ == "__main__":
    main()
