#PARA TC
USER_AGENT_TC= "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
URL_TC_SBS = "https://www.sbs.gob.pe/app/pp/SISTIP_PORTAL/Paginas/Publicacion/TipoCambioPromedio.aspx"
XPATH_BARRA_FECHA = "//input[@name = 'ctl00$cphContent$rdpDate$dateInput']"
XPATH_BOTON_CONSULTAR = "//input[@name = 'ctl00$cphContent$btnConsultar']"
XPATH_SUBTITULO_FECHA = "//span[@id='ctl00_cphContent_lblFecha'][1]"
XPATH_NOMBRE_MONEDA = "//table[@id = 'ctl00_cphContent_rgTipoCambio_ctl00']//tr//td[@class = 'APLI_fila3']"
XPATH_TC_VENTA = "//table[@id = 'ctl00_cphContent_rgTipoCambio_ctl00']//tr//td[@class='APLI_fila2'][2]"
XPATH_TC_COMPRA =  "//table[@id = 'ctl00_cphContent_rgTipoCambio_ctl00']//tr//td[@class='APLI_fila2'][1]"
XPATH_TASA_INPUT_DIA = '//input[@name="ctl00$cphContent$rdpDate$dateInput"]'
XPATH_TASA_BOTON = '//input[@name="ctl00$cphContent$btnConsultar"]'
XPATH_TASA_SUBTITULO = "//table[@class='APLI_conteTabla2_new'][2]//td[@class='td-padding-10 APLI_subtitulo']//strong//span[@id='ctl00_cphContent_lblFecha']"
XPATH_TASA_MENSAJE = '//table//td[@class="APLI_fila2"]//span'

#PARA TASAS MN Y MEX
URL_TASAS_SBS = "https://www.sbs.gob.pe/app/pp/EstadisticasSAEEPortal/Paginas/TIActivaMercado.aspx?tip=B"
USER_AGENT_TASAS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

#Reintentos del codigo
INTENTOS_MAXIMOS = 4    
INTENTOS = 0

#Mensajes
DOMINGO = "La fecha ingresada es de un dia domingo. El programa no se ejecutará."
SABADO = "La fecha ingresada es de un día sabado. El programa no se ejecutará."
FERIADO = "La fecha ingresada es de un dia feriado. El programa no se ejecutará."
REVISAR = "Revisar fecha"
DIA_CORRECTO = "Esta fecha no es un feriado, ni sabado, ni domingo. Se ejecturá el código"