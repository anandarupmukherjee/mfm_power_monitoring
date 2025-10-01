import traceback
import asyncio
import logging
import struct


logging.basicConfig(
    level=logging.INFO,  # or DEBUG
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class HOBUT_850_LTHN:
    def __init__(self, config, variables):
            
        #---------- Three Phase ----------
        
        self.regkW = config.get("register_total_real_power", 0x002A)
        self.regkVA = config.get("register_total_reactive_power", 0x002E)
        self.regkVAR = config.get("register_total_apparent_power", 0x002C)
        self.regHz = config.get("register_average_frequency", 0x0038)
        self.regPF = config.get("register_average_power_factor", 0x0036)

        self.regV1 = config.get("register_voltage_phase_1", 0x0000)
        self.regV2 = config.get("register_voltage_phase_2", 0x0002)
        self.regV3 = config.get("register_voltage_phase_3", 0x0004)

        self.regI1 = config.get("register_current_phase_1", 0x0010)
        self.regI2 = config.get("register_current_phase_2", 0x0012)
        self.regI3 = config.get("register_current_phase_3", 0x0014)
        
        
        #---------- Three Phase ----------
        
        
        #---------- Single Phase ----------
        
      # self.regkW = config.get("register_total_real_power", 0x0018)
        #self.regkVA = config.get("register_total_reactive_power", 0x0024)
        #self.regkVAR = config.get("register_total_apparent_power", 0x001E)
        #self.regHz = config.get("register_average_frequency", 0x0038)
       #self.regPF = config.get("register_average_power_factor", 0x0030)

        #self.regV1 = config.get("register_voltage_phase_1", 0x0000)
        #self.regI1 = config.get("register_current_phase_1", 0x0010)
        
        #self.regI2 = config.get("register_current_phase_2", 0x0012)
        #self.regI3 = config.get("register_current_phase_3", 0x0014)
        #self.regV2 = config.get("register_voltage_phase_2", 0x0002)
        #self.regV3 = config.get("register_voltage_phase_3", 0x0004)
        
        #---------- Single Phase ----------


        self.regTHD_V1 = config.get("register_thd_V1", 0x0054)
        self.regTHD_V2 = config.get("register_thd_V2", 0x0056)
        self.regTHD_V3 = config.get("register_thd_V3", 0x0058)

        self.regTHD_I1 = config.get("register_thd_I1", 0x005A)
        self.regTHD_I2 = config.get("register_thd_I2", 0x005C)
        self.regTHD_I3 = config.get("register_thd_I3", 0x005E)

        self.slave_id = config.get("slave_id")

        self.modbus = None

        self.varkW = variables.get('power_real')
        self.varkVA = variables.get('power_reactive')
        self.varkVAR = variables.get('power_apparent')
        self.varHz = variables.get('frequency')
        self.varPF = variables.get('PF')

        self.varI1 = variables.get('I1')
        self.varI2 = variables.get('I2')
        self.varI3 = variables.get('I3')

        self.varV1 = variables.get('V1')
        self.varV2 = variables.get('V2')
        self.varV3 = variables.get('V3')

        self.varTHD_V1 = variables.get('THD_V1')
        self.varTHD_V2 = variables.get('THD_V2')
        self.varTHD_V3 = variables.get('THD_V3')

        self.varTHD_I1 = variables.get('THD_I1')
        self.varTHD_I2 = variables.get('THD_I2')
        self.varTHD_I3 = variables.get('THD_I3')

    def initialise(self, interface):
        self.modbus = interface

    async def sample(self):
        try:
            readings = {}

            if self.varI1 is not None:
                readings[self.varI1] = await self.read_modbus_register(self.regI1)
            if self.varI2 is not None:
                readings[self.varI2] = await self.read_modbus_register(self.regI2)
            if self.varI3 is not None:
                readings[self.varI3] = await self.read_modbus_register(self.regI3)

            if self.varV1 is not None:
                readings[self.varV1] = await self.read_modbus_register(self.regV1)
            if self.varV2 is not None:
                readings[self.varV2] = await self.read_modbus_register(self.regV2)
            if self.varV3 is not None:
                readings[self.varV3] = await self.read_modbus_register(self.regV3)

            if self.varTHD_V1 is not None:
                readings[self.varTHD_V1] = await self.read_modbus_register(self.regTHD_V1)
            if self.varTHD_V2 is not None:
                readings[self.varTHD_V2] = await self.read_modbus_register(self.regTHD_V2)
            if self.varTHD_V3 is not None:
                readings[self.varTHD_V3] = await self.read_modbus_register(self.regTHD_V3)

            if self.varTHD_I1 is not None:
                readings[self.varTHD_I1] = await self.read_modbus_register(self.regTHD_I1)
            if self.varTHD_I2 is not None:
                readings[self.varTHD_I2] = await self.read_modbus_register(self.regTHD_I2)
            if self.varTHD_I3 is not None:
                readings[self.varTHD_I3] = await self.read_modbus_register(self.regTHD_I3)

            if self.varkW is not None:
                readings[self.varkW] = await self.read_modbus_register(self.regkW) * 1000
            if self.varkVA is not None:
                readings[self.varkVA] = await self.read_modbus_register(self.regkVA) * 1000
            if self.varkVAR is not None:
                readings[self.varkVAR] = await self.read_modbus_register(self.regkVAR) * 1000
            if self.varHz is not None:
                readings[self.varHz] = await self.read_modbus_register(self.regHz)
            if self.varPF is not None:
                readings[self.varPF] = await self.read_modbus_register(self.regPF)

            return readings
        except Exception as e:
            logger.error(traceback.format_exc())
            raise e
            
    async def read_modbus_register(self, register):
        try:
            # No decoding here; value is already float
            result = self.modbus.read_register(
                register_addr=register,
                count=2,
                slave_id=self.slave_id
            )

            if asyncio.iscoroutine(result):
                return await result

            return result
        except Exception as e:
            logger.error(f"❌ Modbus read failed at {hex(register)}: {e}")
            return None


