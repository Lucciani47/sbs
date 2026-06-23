"""
  Estructuras de registros para almacenar los Tipos de Cambio y Tasa de Interes
"""
from dataclasses import dataclass
from datetime import datetime

@dataclass
class TipoCambio:
    fecha: datetime                             # fecha_extraccion
    
    P_P_TC__TCPR_SBSC__D_FDP_SOLUS_PE: float    # Tipo de cambio - Sistema Bancario (SBS) - Compra - precios_d
    P_M_TC__RIE__SBCOM_D_AVG_SOLUS_PE: float    # Tipo de cambio - Sistema Bancario (SBS) - Compra - rie_d
    
    P_M_TC__RIE__SBVEN_D_AVG_SOLUS_PE: float    # Tipo de cambio - Sistema Bancario (SBS) - Venta - rie_d
    P_P_TC__TCPR_SBSV__D_FDP_SOLUS_PE: float    # Tipo de cambio - Sistema Bancario (SBS) - Venta - precios_d
    
    P_P_TC__TCPR_EURC__D_FDP_SOLUS_PE: float    # TC Euro (S/. por €) - Compra - precios_d
    P_P_TC__TCPR_EURV__D_FDP_SOLUS_PE: float    # TC Euro (S/. por &euro;) - Venta - precios_d

@dataclass
class TasaInteres:
    P_M_TI__RIE__TAMN__D_AVG_PORCE_PE: float    # Tasa de interés (%) - TAMN - rie_d
    P_M_TI__RIE__TAMEX_D_AVG_PORCE_PE: float    # Tasa de interés ME (%) - TAMEX - rie_d