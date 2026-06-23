"""
Extracción de datos públicos de la SBS
"""
import logging
import os
import pandas as pd
import requests
import sys
import time
import csv 
from datetime                             import datetime, timedelta, date
from lxml                                 import html
from selenium                             import webdriver
from selenium.webdriver.chrome.options    import Options
from selenium.webdriver.common.by         import By
from selenium.webdriver.support           import expected_conditions as EC
from selenium.webdriver.support.ui        import WebDriverWait

if "/home/Tips-GTI/ModuloBCRP/bcrp" not in sys.path:
    sys.path.append("/home/Tips-GTI/ModuloBCRP/bcrp")

from bcrp.utilidades import obtener_driver
from IAE150.bcrp_logger    import Log
from sbs.bcrp_utils     import send_mail

from sbs.helpers import (
    USER_AGENT_TC, USER_AGENT_TASAS, URL_TC_SBS, URL_TASAS_SBS,

    XPATH_BARRA_FECHA, XPATH_NOMBRE_MONEDA, XPATH_TC_COMPRA, XPATH_TC_VENTA,
    XPATH_SUBTITULO_FECHA, XPATH_BOTON_CONSULTAR,
    XPATH_TASA_INPUT_DIA, XPATH_TASA_BOTON, XPATH_TASA_SUBTITULO, XPATH_TASA_MENSAJE,

    INTENTOS_MAXIMOS, INTENTOS,
    DOMINGO, SABADO, FERIADO, REVISAR, DIA_CORRECTO
)

from sbs.models      import TipoCambio, TasaInteres
logger = logging.getLogger('IAE170_2150_SBS')

class SBS_Scraper:
    def __init__(self):
        """ 
         Constructor de la clase. Inicializa la lista de URLs para control de duplicados y el DataFrame
        """
#         self._urls_erroneas: int = 0
#         self._data = pd.DataFrame()
        
    @property
    def data(self) -> pd.DataFrame:
        """ DataFrame que contiene los datos extraidos"""
        return self._data

    @property
    def urls_erroneas(self) -> int:
        return self._urls_erroneas
    
    def obtener_fecha(self,fecha_consulta):
        """Obtiene la fecha a consultar
        Returns
        -------
        Fecha:
            -Fecha ingresada o del dia de hoy
        """
        feriados = self.obtener_feriados()
        
        if fecha_consulta:
            year = int(fecha_consulta[6:])
            month = int(fecha_consulta[3:5])
            day = int(fecha_consulta[:2])     
            date_obj = datetime(year, month, day)
            
            #Formato de dias feriados en obtener_feriados(self)
            if date_obj.strftime("%Y-%m-%d") in feriados:
                logger.info(FERIADO)
                logger.info(REVISAR)
            else:
                day_of_week = date_obj.weekday()
                if day_of_week == 5:
                    logger.info(SABADO)
                    logger.info(REVISAR)
                elif day_of_week == 6:
                    logger.info(DOMINGO)
                    logger.info(REVISAR)
                else:
                    logger.info(DIA_CORRECTO)
                    logger.info(f"Datos a la fecha: {str(day) + '/' + str(month) + '/' + str(year)}")
                    return date_obj.strftime("%d/%m/%Y")
                
        else:
            fecha_actual = date.today()
            fecha_actual_str = fecha_actual.strftime("%Y-%m-%d")
            es_feriado = fecha_actual_str in feriados
            dia_semana = fecha_actual.weekday()
            
            # [0-4] Rango de lunes a viernes
            es_dia_laborable = dia_semana < 5
            
            if es_feriado:
                logger.info(FERIADO)
                logger.info(REVISAR)
            elif dia_semana == 5:
                logger.info(SABADO)
                logger.info(REVISAR)
            elif dia_semana == 6:
                logger.info(DOMINGO)
                logger.info(REVISAR)
            else:
                fecha_mostrar = fecha_actual.strftime("%d/%m/%Y")
                logger.info(DIA_CORRECTO)
                logger.info(f"Datos a la fecha de hoy: {fecha_mostrar}")
                formato_hoy = fecha_actual.strftime("%d/%m/%Y")
                return formato_hoy     

    def obtener_feriados(self):
        archivo_csv = '/home/practicante.ws2@bcrp.gob.pe/IAE170_2150_FERIADOS/fechas.csv'
        datos = []

        with open(archivo_csv, newline='') as csvfile:
            lector_csv = csv.reader(csvfile, delimiter=';')

            for feriados in lector_csv:
                datos.append(feriados)
        
        return feriados
    
    def ejecutar(self,fecha_consulta):
        """Ejecuta el proceso completo.
        """
        fecha = self.obtener_fecha(fecha_consulta)
        if fecha:
            self.exportar_datos(self.scraper_tipo_cambio(fecha), self.scraper_tasa_interes(fecha))
        else:
            logger.info("No se puede scrapear los datos")           
            
    def rutina_obtencion_datos(self, driver,fecha):
        """Extraccion de datos mediante los Xpath 
        Returns
        -------
        Tipo_cambio
            -Objetos de los tipos de cambios de dolar y euro (venta y compra)
        """
        nombre_tipos_cambio = driver.find_elements(By.XPATH, XPATH_NOMBRE_MONEDA) 
        valor_compra = driver.find_elements(By.XPATH, XPATH_TC_COMPRA) 
        valor_venta = driver.find_elements(By.XPATH, XPATH_TC_VENTA)
        
        c = []
        for valor_individual in valor_compra:
            c.append(valor_individual.text)
        logger.info(c)
        
        nombres_tipo_cambio = []
        for tipo_cambio1 in nombre_tipos_cambio:
            nombres_tipo_cambio.append(tipo_cambio1.text)
        logger.info(nombres_tipo_cambio)
        
        d = []
        for valor2_indi in valor_venta:
            d.append(valor2_indi.text)   
        logger.info(d)
        
        #fecha_solicitada,dolar_compra,dolar_compra,dolar_venta,dolar_venta,euro_compra,euro_venta)
        obj = TipoCambio(fecha, c[0], c[0], d[0], d[0], c[-1], d[-1])
        df1 = pd.DataFrame([obj])
        logger.info(f"DataFrame de Tipo de Cambio creado")
        return df1

    def obtener_subtitulo(self, driver):
        """Indica la fecha una vez la pagina haya cargado por completo
        """
        return driver.find_element(By.XPATH, XPATH_SUBTITULO_FECHA).text 
    
    def scraper_tipo_cambio(self,fecha):
        """ 
          Extraccion de Tipo de Cambio de la SBS
          Returns
          ------
          DataFrame
            -Dataframe con los valores del tipo de cambio de compra y venta de dolares y euros
        """
        count = INTENTOS
        logger.info(f"Ejecutando Scrap del Tipo de Cambio")
        while count < INTENTOS_MAXIMOS:
            try:
                opts = Options()
                opts.add_argument(USER_AGENT_TC)
                driver = obtener_driver(headless = True)
                driver.get(URL_TC_SBS)

                # Selector de fecha
                input_dia = WebDriverWait(driver,20).until(EC.presence_of_element_located((By.XPATH, XPATH_BARRA_FECHA)))
                input_dia.click()
                logger.info(f"Pagina cargada correctamente")

                if self.obtener_subtitulo(driver) == "Tipo de Cambio al " + fecha:
                    logger.info(f"Tipo de cambio al dia de hoy")
                    df1 = self.rutina_obtencion_datos(driver,fecha)

                else:
                    logger.info(f"Tipo de cambio al dia: {fecha}")
                    input_dia.send_keys(fecha)
                    
                    # Boton para solicitar la consulta
                    boton = driver.find_element(By.XPATH, XPATH_BOTON_CONSULTAR)
                    boton.click()
                    while self.obtener_subtitulo(driver) != "Tipo de Cambio al " + fecha:
                        time.sleep(3)
                        logger.info("Espera")
                        if self.obtener_subtitulo(driver) == "Tipo de Cambio al " + fecha:
                            df1 = self.rutina_obtencion_datos(driver,fecha)
                            break

                driver.close()
                logger.info("Finalizo la obtencion del tipo de cambio")
                return df1

            except Exception as nombre_de_excepcion:
                logger.info(f"Se ha producido una excepción: {nombre_de_excepcion}")
                count += 1
                if count < INTENTOS_MAXIMOS:
                    logger.info(f"Intento {count}, reintentando en 3 minutos...")
                    time.sleep(120)
                    
                if count == 4:
                    logger.info(f"Intento {count}, se enviará un DataFrame incompleto y un correo al departamento")
                    obj = TipoCambio("" ,"" ,"" ,"" ,"","","")
                    df2 = pd.DataFrame([obj])

                    message_body = "<p>Resultado Scraping de la SBS:</p>"
                    message_body += "<ul>"
                    message_body += f"<li>Fecha: {datetime.today().strftime('%d-%m-%Y %H:%M')}</li>"
                    message_body += f"<li>Se intentó {count} veces, pero no se recopilaron datos del Tipo de Cambio</li>"
                    message_body += f"<li>Revisar si carga la pagina web correctamente, caso contrario revisar la estructura de la pagina web y el archivo scrap elaborado</li>"
                    message_body += f"<li>Carpeta: IAE170_2150_SBS</li>"
                    message_body += f"<li>Link: https://www.sbs.gob.pe/app/pp/SISTIP_PORTAL/Paginas/Publicacion/TipoCambioPromedio.aspx</li>"
                    message_body += "</ul>"
                    send_from = "webmaster@bcrp.gob.pe"
                    send_to   = ["practicante.ws2@bcrp.gob.pe"]

                    subject   = f"@Jupyte_rHub: SBS Scraping {datetime.today().strftime('%d-%m-%Y')}"
                    send_mail(send_from,send_to,subject,message_body,server="mail2.bcrp.gob.pe")
                    
                    return df2
            else:
                logger.info(f"El código se ejecutó sin errores, despues de {count} intentos")
                break

    def scraper_tasa_interes(self,fecha):
        """
          Extraccion de Tasas de Interes de la SBS
          Returns
          -------
          DataFrame
            -Objeto con los valores de las tasas de interes nacional y extranjera
        """
        logger.info(f"Ejecutando Scrap de la Tasa Diaria")
        logger.info(f"Tasa de interes al dia: {fecha}")
        count = INTENTOS
        while count < INTENTOS_MAXIMOS:
            try:
                opts = Options()
                opts.add_argument(USER_AGENT_TASAS)
                driver = obtener_driver(headless = True)
                driver.get(URL_TASAS_SBS)
                logger.info(f"Pagina cargada correctamente")

                # Selector de fecha
                input_dia = WebDriverWait(driver,20).until(EC.presence_of_element_located((By.XPATH,XPATH_TASA_INPUT_DIA)))
                input_dia.click()

                input_dia.clear()
                input_dia.send_keys(fecha)
                time.sleep(3)
                
                # Boton para solicitar la consulta
                boton = driver.find_element(By.XPATH, XPATH_TASA_BOTON)
                boton.click()

                def clean_data(dato):
                    return dato.replace('\n', ' ').replace('\r', ' ').replace(' ', '').replace('\xa0', '').replace('%', '')

                # Subtitulo de la fecha del tipo de cambio
                def obtener_subtitulo():
                    return WebDriverWait(driver,20).until(EC.presence_of_element_located((By.XPATH,XPATH_TASA_SUBTITULO))).text

                contador = 0
                while True:
                    logger.info("Espere")
                    time.sleep(3)
                    contador += 1
                    if obtener_subtitulo() == "Tasa de Interés Activa Promedio de Mercado Efectiva al " + fecha:
                        logger.info("Extrayendo informacion para la fecha ingresada")
                        arreglo_gn = []
                        try:
                            if driver.find_element(By.XPATH, XPATH_TASA_MENSAJE).text == "No existe información para la fecha elegida":
                                driver.close()
                                break
                        except:
                            for x in (1, 3):
                                z = 1 if x == 1 else 2
                                arreglo = []
                                for i in range(1, 3):
                                    dato_TAMN = driver.find_element(By.XPATH, f'//table//tr[@class="APLI_fila{z}"][{x}]/td[{i}]').text
                                    if i == 1:
                                        arreglo.append(dato_TAMN.replace('\n', ''))
                                    else:
                                        arreglo.append(clean_data(dato_TAMN))
                                arreglo_gn.extend(arreglo)

                            driver.close()
                            break

                    if contador == 5:
                        arreglo_gn = []
                        logger.info("No hay datos")
                        driver.close()
                        break

                def valida_datos(arreglo_gn):
                    nombre_tasa1 = "Moneda Nacional(TAMN)"
                    nombre_tasa2 = "Moneda Extranjera(TAMEX)"
                    a = 0
                    if arreglo_gn:
                        if arreglo_gn [0] != nombre_tasa1:
                            a = a + 1
                            logger.info("Primer Valor Incorrecto")
                        if arreglo_gn [2] != nombre_tasa2:
                            a = a + 1
                            logger.info("Segundo Valor Incorrecto")
                        if a>0:
                            logger.info("Existen errores")
                        else:
                            logger.info("No existen errores")
                        return a
                    else:
                        logger.info("No existe información para la fecha elegida")

                if valida_datos(arreglo_gn):
                    if valida_datos(arreglo_gn) > 0:
                        logger.info("Revisar la pagina web")


                logger.info(arreglo_gn)
                tamn = arreglo_gn[1]
                tamex = arreglo_gn[3]

                obj = TasaInteres(tamn, tamex)
                df2 = pd.DataFrame([obj])
                logger.info(f"DataFrame de tasas de interes creado")
                logger.info(f"Finalizo la obtencion de la obtencion de tasas de interes")

                return df2

            except Exception as nombre_de_excepcion:
                logger.info(f"Se ha producido una excepción: {nombre_de_excepcion}")
                count += 1
                if count < INTENTOS_MAXIMOS:
                    logger.info(f"Intento {count}, reintentando en 2 minutos...")
                    time.sleep(120)
                    
                if count == 4:
                    logger.info(f"Intento {count}, se enviará un DataFrame incompleto y un correo al departamento")
                    obj = TasaInteres("" ,"")
                    df2 = pd.DataFrame([obj])
                    message_body = "<p>Resultado Scraping de la SBS:</p>"
                    message_body += "<ul>"
                    message_body += f"<li>Fecha: {datetime.today().strftime('%d-%m-%Y %H:%M')}</li>"
                    message_body += f"<li>Se intentó {count} veces, pero no se recopilaron datos de la Tasa Diaria</li>"
                    message_body += f"<li>Revisar si carga la pagina web correctamente, caso contrario revisar la estructura de la pagina web y el archivo scrap elaborado</li>"
                    message_body += f"<li>Carpeta: IAE170_2150_SBS</li>"
                    message_body += f"<li>Link: https://www.sbs.gob.pe/app/pp/EstadisticasSAEEPortal/Paginas/TIActivaMercado.aspx?tip=B</li>"
                    message_body += "</ul>"
                    
                    send_from = "webmaster@bcrp.gob.pe"
                    send_to   = ["practicante.ws2@bcrp.gob.pe"]
                    subject   = f"@Jupyte_rHub: SBS Scraping {datetime.today().strftime('%d-%m-%Y')}"
                    send_mail(send_from,send_to,subject,message_body,server="mail2.bcrp.gob.pe")

                    return df2
            else:
                logger.info(f"El código se ejecutó sin errores, despues de {count} intentos")
                break
                
    def exportar_datos(self, df1, df2):
        """Exporta la data en archivos CSV.
        """
        logger.info(f"Exportando datos")

        destdir = "data"
        if os.path.exists(destdir)==False:
            os.makedirs(destdir)

        now = datetime.now()
        date_time = now.strftime("%Y%m%d_%H%M")

        filename = f"{destdir}/sbs_{date_time}"
        df_final = pd.concat([df1, df2], axis=1)
        df_final.to_csv(f"{filename}.csv", sep = ';', encoding='utf-8-sig', index=False)

        logger.info(f"Exportacion de datos finalizada")