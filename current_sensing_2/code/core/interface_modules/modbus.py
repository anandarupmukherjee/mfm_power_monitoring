import pymodbus.client
import pymodbus.exceptions
import pymodbus.constants
import pymodbus.payload
import pymodbus.transaction
import pymodbus.framer
import struct

from pymodbus.payload import BinaryPayloadDecoder
from pymodbus.constants import Endian

import logging

logger = logging.getLogger(__name__)

pip_requirements = {"pymodbus": "3.8.3"}


class ModbusRTUSocketClient:
    def __init__(self, config):
        self.adapter_addr = config.get("adapter_addr")
        self.adapter_port = config.get("adapter_port", 502)

        self.modbus_client = pymodbus.client.ModbusSerialClient(
            port=f"socket://{self.adapter_addr}:{self.adapter_port}",
            baudrate=9600,
            stopbits=1,
            bytesize=8,
            parity='N',
            timeout=1
        )

    def initialise(self):
        if not self.modbus_client.connect():
            logger.error("❌ Failed to connect to RS485-over-Ethernet tunnel")
            raise pymodbus.exceptions.ConnectionException("Socket RTU connection failed")
        logger.info("✅ Connected to Modbus RTU-over-socket")


    def read_register(self, register_addr, count, slave_id):
        try:
            response = self.modbus_client.read_input_registers(
                address=register_addr,
                count=int(count),
                slave=int(slave_id)
            )

            if response.isError():
                logger.error("❌ Modbus error at address %s: %s", hex(register_addr), response)
                return None

            registers = response.registers
            logger.debug("📦 Raw registers @ %s: %s", hex(register_addr), registers)

            # Convert two 16-bit registers into one float32 (4 bytes)
            raw_bytes = struct.pack('>HH', registers[0], registers[1])  # Big-endian word order
            value = struct.unpack('>f', raw_bytes)[0]  # Big-endian float

            value = round(value, 3)
            logger.debug("✅ Decoded float @ %s = %s", hex(register_addr), value)
            return value

        
        except Exception as e:
            logger.error("❌ Modbus read failed at %s: %r", hex(register_addr), e)
            return None

class ModbusTCPSync:
    def __init__(self, config):
        self.adapter_addr = config.get("adapter_addr")
        self.adapter_port = config.get("adaptor_port", 502)

        self.modbus_client = pymodbus.client.ModbusTcpClient(self.adapter_addr, port=self.adapter_port,
                                                             framer=pymodbus.framer.FramerType.RTU)

    def initialise(self):
        self.modbus_client.connect()

    def read_register(self, register_addr, count, slave_id):
        try:
            modbus_response = self.modbus_client.read_input_registers(address=register_addr, count=int(count),
                                                                      slave=int(slave_id))
        except pymodbus.exceptions.ModbusException as exc:
            logger.error(f"ERROR: exception in pymodbus {exc}")
            raise exc

        if modbus_response.isError():
            logger.error(f"{modbus_response}")
            raise pymodbus.exceptions.ModbusException(str(modbus_response))

        reading = self.modbus_client.convert_from_registers(modbus_response.registers,
                                                            self.modbus_client.DATATYPE.FLOAT32,
                                                            word_order="little")
        
        logger.debug(f"reading: {reading}")
        
        return reading

class ModbusTCPAsync:
    def __init__(self, config):
        self.adapter_addr = config.get("adapter_addr")
        self.adapter_port = config.get("adaptor_port", 502)

        self.modbus_client = pymodbus.client.AsyncModbusTcpClient(self.adapter_addr, port=self.adapter_port,
                                                             framer=pymodbus.framer.FramerType.RTU)


    async def initialise(self):
        await self.modbus_client.connect()


    async def read_register(self, register_addr, count, slave_id):
        try:
            modbus_response = await self.modbus_client.read_input_registers(address=register_addr, count=int(count), slave=int(slave_id))
        except pymodbus.exceptions.ModbusException as exc:
            logger.error(f"ERROR: exception in pymodbus {exc}")
            raise exc

        if modbus_response.isError():
            logger.error(f"{modbus_response}")
            raise pymodbus.exceptions.ModbusException(str(modbus_response))

        reading = self.modbus_client.convert_from_registers(modbus_response.registers,
                                                            self.modbus_client.DATATYPE.FLOAT32,
                                                            word_order="little")
        
        logger.debug(f"reading: {reading}")
        
        return reading
        

        
# class ModbusSerialSync:
#     pass
#
# class ModbusUDPSync:
#     pass
#
# class ModbusTLSSync:
#     pass
