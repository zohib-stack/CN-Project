import os
import threading
import socket
from utils.logger import setup_logger

logger = setup_logger(__name__)

class FTPServer:
    def __init__(self, host="0.0.0.0", port=21, ftp_dir="data/ftp_files"):
        self.host = host
        self.port = port
        self.ftp_dir = ftp_dir
        self.running = False
        self.socket = None
    
    def start(self):
        """Start FTP server"""
        try:
            os.makedirs(self.ftp_dir, exist_ok=True)
            self.running = True
            logger.info(f"FTP server started on {self.host}:{self.port}")
            
            thread = threading.Thread(target=self.run, daemon=True)
            thread.start()
        except Exception as e:
            logger.error(f"FTP server error: {str(e)}")
    
    def run(self):
        """Run FTP server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            
            while self.running:
                try:
                    client, addr = self.socket.accept()
                    logger.info(f"FTP client connected: {addr}")
                    client.close()
                except:
                    break
        except Exception as e:
            logger.error(f"FTP server run error: {str(e)}")
    
    def stop(self):
        """Stop FTP server"""
        self.running = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        logger.info("FTP server stopped")