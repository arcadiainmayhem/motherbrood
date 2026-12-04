
import subprocess , time
import threading
from pathlib import Path
from core.installationConstants import *
from hardware.hardwareConstants import *
from pythonosc.udp_client import SimpleUDPClient



class PuredataManager:



    def __init__(self , patch_path , osc_port , panel_osc_port):


        self.patch_path = str(patch_path)

        #check if it exists
        if not Path(patch_path).exists():
            raise FileNotFoundError(f"Patch not found {patch_path}")

        self.audio_device = self._find_audio_device()

        self._stderr_thread = None

        self.osc_port = osc_port

        self.process = None

        self.lastSent = {}

        #start Client for bugs
        # if DEV_MODE:
        #     self.osc_client = SimpleUDPClient(WINDOWS_TARGET_IP,osc_port)
        # else:

        #     self.osc_client = SimpleUDPClient(OSC_TARGET_IP,osc_port)

        self.osc_client = SimpleUDPClient(OSC_TARGET_IP,osc_port)


     #start Client for panel
        # if DEV_MODE:
        #     self.panel_osc_client = SimpleUDPClient(WINDOWS_TARGET_IP,panel_osc_port)
        # else:

        #     self.panel_osc_client = SimpleUDPClient(OSC_TARGET_IP,panel_osc_port)

        self.panel_osc_client = SimpleUDPClient(OSC_TARGET_IP,panel_osc_port)

    

    #start swampbed - puredata
    #have to run the patch FROM the console to start + turn on DSP 
    def start(self):

        if not LAUNCH_PD:
            print("[PUREDATAMANGER] DEV MODE - PD NOT OPEN ")
            return True
    
        # if DEV_MODE:
        #     print("[PUREDATAMANAGER] DEV MODE - Assuming Plugdata is open")
            

        #configuration of PD 
        pdconfiguration = [
                PD_BINARY,"-nogui", "-alsa", '-noadc',
                "-audiooutdev", str(self.audio_device) ,"-channels","2","-r","44100", 
                "-path", PD_EXTERNALS_PATH,
                "-path", PD_EXTERNALS_PARENT,
                "-lib",  "else",
                self.patch_path
            ]

        try:
            #starts another program - tetlls OS to launch it
            self.process = subprocess.Popen(pdconfiguration , stderr=subprocess.PIPE)

            time.sleep(1)

  
            if self.process.poll() is not None:
                #died on startup    
                errors = self.process.stderr.read().decode() #.read() returns bytes and .decode() turns it into string
                print(f"[PUREDATAMANAGER] PD Died : {errors}")
            
                self.process = None
                return False
            #process is running



            #start thread to drain stderr
            self._stderr_thread = threading.Thread(target=self._drain_stderr, daemon = True)
            self._stderr_thread.start()

            return True
        
        except FileNotFoundError as e:
            
            print(f"[PUREDATAMANAGER] PUREDATA Unable to run because of : {e}")

            return False

    def stop(self):

        print("[PUREDATAMANAGER] ATTEMPTING TO STOP PD INSTANCE")
        if self.process is None:
            return
        
        print("[PUREDATAMANAGER] STOPPING PD INSTANCE NOW: ", self.process.pid)

        self.process.terminate()

        try:
            self.process.wait(timeout = 3)

            if self._stderr_thread is not None:
                self._stderr_thread.join(timeout = 1)

        except subprocess.TimeoutExpired:

            self.process.kill()
            self.process.wait()

        self.process = None

    def restart(self):
        self.stop()
        return self.start()

    def _find_audio_device(self):

        if not LAUNCH_PD:
            print("[PUREDATAMANGER] DEV MODE - NO AUDIO DEVICE ")
            return None

        if DEV_MODE:
            print("[PUREDATAMANAGER] DEV MODE - Audio Device is None")

            return None

        

        result = subprocess.run(
            [PD_BINARY , "-nogui","-alsa","-listdev","-send","pd quit"],
            capture_output=True,
            text=True,
            timeout=5,
            
        )
        
        #splitlines and search
        parsed = result.stderr.splitlines()

        #print(result.stderr)

        for x in parsed:
            if PD_AUDIO_DEVICE_NAME in x:
                result = x.split("." , 1) #returns list
                final = result[0].strip()
                return int(final)

    def _drain_stderr(self):
        lines = self.process.stderr #errors
        for line in lines:
            pass

    def is_running(self):
        return self.process is not None and self.process.poll() is None


    def send(self, address , value ):
        now = time.monotonic()
        self.osc_client.send_message(address, value)
        self.lastSent[address] = (value,now)

    def send_panel(self,address,value):
        now = time.monotonic()

        self.panel_osc_client.send_message(address,value)
        self.lastSent[address] = (value,now)
