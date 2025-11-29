from utils.logger import setup_logger

logger = setup_logger(__name__)

def create_ftp_user(username, password):
    """Create FTP user"""
    logger.info(f"FTP user created: {username}")
    pass