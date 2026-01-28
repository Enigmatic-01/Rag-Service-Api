from datetime import date,timedelta
from flask import session
import os

TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()


