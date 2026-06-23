"""
bcrp_utils

Funciones de uso general


"""
import time
import pandas as pd
from os.path import basename

import openpyxl.workbook as wb
import openpyxl.worksheet as ws
from openpyxl.worksheet.table import Table, TableStyleInfo

from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import PatternFill, Border, Side, Alignment, Protection, Font
from unicodedata import normalize
import re
from functools import wraps
from threading import current_thread

import ssl

import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.utils import COMMASPACE, formatdate



def tiempo(f):
    """ 
    Decorador para tomar el tiempo de ejecución de algún método
    uso:

        @tiempo
        def metodo....

    """

    @wraps(f)
    def _tiempo(*args,**kwargs):
        t0=time.perf_counter()
        result = f(*args,**kwargs)
        t1=time.perf_counter()
        mins = divmod((t1-t0),60)
        name = current_thread().name
        print(f"{name} se ejecutó en  {int(mins[0])}:{int(mins[1])} mins ({(t1-t0):.2f} segs)")
        return result
    return _tiempo

def quitar_caracteres_especiales(text):
    return normalize("NFC",re.sub(
         r"([^n\u0300-\u036f]|n(?!\u0303(?![\u0300-\u036f])))[\u0300-\u036f';\¿\?\!\:\,\(\)\*\®\"\|\r\n]+", r"\1", 
         normalize("NFD",text), 0, re.I) )

def isNaN(self,string):
    """ Retorna True si la cadena es NaN """
    return string != string

def isNaNOrWhitespace(self,string):
    """ Retorna True si el string es NaN o no contiene valor """
    return (string!=string) or (string=="")

def save_to_excel(df: pd.DataFrame,filename: str) -> None:
    # Representa a cada columna de una hoja excel: desde la columna A a la columna Z
    abc="ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    style = TableStyleInfo(name="TableStyleMedium9", 
                          showFirstColumn=False,
                          showLastColumn=False,
                          showRowStripes=True,
                          showColumnStripes=True)

    writer = pd.ExcelWriter(filename)
    excel_file=wb.Workbook()
    sheet_name = 'Plaza_Vea'
    excel_sheet=excel_file.create_sheet(sheet_name, -1) 
    excel_sheet.active=excel_file[sheet_name]
    rows=dataframe_to_rows(df,index=False)
    for row in rows:
        excel_sheet.append(row)
    # extrae la ultima letra en base al numero de columas del dataframe que le corresponderia a  columna excel 
    letra_end_col=abc[len(df.columns)-1]
    # calcula el rango de los datos en formato excel. Ejemplo: A1:B3
    rango=f"A1:{letra_end_col}{df.shape[0]+1}"

    excel_table = Table(displayName="Tabla1", ref=rango)
    excel_table.tableStyleInfo = style
    excel_sheet.add_table(excel_table)    
    excel_file.save(filename)
    excel_file.close()

def send_mail(send_from, send_to, send_subject=None, send_body=None, attachments=None, server="mail2.bcrp.gob.pe"):
    """ 
        Envía correo electrónica 
    """

    msg = MIMEMultipart()
    msg['From'] = send_from
    msg['To'] = COMMASPACE.join(send_to)
    msg['Date'] = formatdate(localtime=True)
    msg['Subject'] = send_subject

    if send_body != None:
        msg.attach(MIMEText(send_body,'html'))

    for f in attachments or []:
        with open(f, "rb") as fil:
            part = MIMEApplication(
                fil.read(),
                Name=basename(f)
            )
        part['Content-Disposition'] = 'attachment; filename="%s"' % basename(f)
        msg.attach(part)

    smtp = smtplib.SMTP(server)
    smtp.sendmail(send_from, send_to, msg.as_string())


def send_gmail(send_to, send_subject=None, send_body=None, attachments=None, server="smtp.gmail.com", port=465):
    send_from="jupyterhubcr@gmail.com"
    send_from_password="ojtrkryuzpnuxvxj"
    ssl_context = ssl.create_default_context()
    service = smtplib.SMTP_SSL(server,port, context=ssl_context)
    service.login(send_from,send_from_password)

    mail = MIMEMultipart('alternative')
    mail['Subject'] = send_subject
    mail['From'] = send_from
           
    mail['To'] =  COMMASPACE.join(send_to)
    if send_body != None:
        mail.attach(MIMEText(send_body,'html'))

    mimeBase = MIMEBase("application", "octet-stream")
    for f in attachments or []:
        with open(f, "rb") as fil:
            mimeBase.set_payload(fil.read())
        encoders.encode_base64(mimeBase)
        mimeBase.add_header("Content-Disposition", f"attachment; filename={basename(f)}")
        mail.attach(mimeBase)        

    service.sendmail(send_from, send_to, mail.as_string())
    service.quit()    