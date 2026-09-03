import logging,sys
from app.core.config import get_settings
def configure_logging():
    s=get_settings()
    logging.basicConfig(level=getattr(logging,s.log_level.upper(),logging.INFO),
                        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout)],force=True)
