"""Compatibility CLI/import shim; implementation lives in simulator.py."""
from .simulator import CRSCalligraphySimulationError,load_crs_instance,main,simulate_crs_instance
__all__=["CRSCalligraphySimulationError","load_crs_instance","simulate_crs_instance","main"]
if __name__=="__main__": main()
