import os
class Config:
    DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'pulse.db')
    PING_TIMEOUT = 5
