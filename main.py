
from directors.swampbedDirector import SwampbedDirector
from monitoring.status_server import start_status_server
from monitoring.status_logger import COMMANDS
from core.installationConstants import DEV_MODE
import subprocess
import time

def main():

    #start
    swampbed = SwampbedDirector()

    

    try:    
        if not swampbed.start(): #if not true
            print("[MAIN] SWAMPBED not started successfully")
            return 

        print("[MAIN] Swampbed Started Successfully ")     

        #start status server to monitor
        start_status_server()

        print("[MAIN] Status Server Started Successfully ")     

        while True:
            time.sleep(0.1)
            now = time.monotonic()
            swampbed.tick(now)           


            if COMMANDS["shutdown"] or COMMANDS["restart"]:
                break

    except KeyboardInterrupt:
        #stop
        pass

    finally:
        swampbed.stop()
        print("[MAIN] Swamp Stopped")   


        #finally shutdown
        if COMMANDS["shutdown"] and not DEV_MODE:
            subprocess.run(["sudo", "shutdown","-h","now"])

if __name__ == "__main__":
    main()