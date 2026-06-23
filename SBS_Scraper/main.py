import logging
import sys
from datetime           import datetime, timedelta, date

if "/home/Tips-GTI/ModuloBCRP/bcrp" not in sys.path:
    sys.path.append("/home/Tips-GTI/ModuloBCRP/bcrp")

from bcrp.utilidades    import obtener_logger
from IAE150.bcrp_logger import Log
from sbs.sbs_scraper    import SBS_Scraper
from sbs.bcrp_utils     import send_mail

logger = logging.getLogger('IAE170_2150_SBS')
if not logger.hasHandlers():
    logger = obtener_logger('IAE170_2150_SBS')

def main():
    fecha_consulta = ""

    sbs_scraper = SBS_Scraper()
    sbs_scraper.ejecutar(fecha_consulta)

if __name__ == '__main__':
    main()