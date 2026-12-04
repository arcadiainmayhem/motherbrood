
from swamp.puredataManager import PuredataManager
from swamp.buglinkManager import BugLinkManager
from swamp.panellinkManager import PanellinkManager
from panel.motherpanel import MotherPanel
from directors.panelDirector import PanelDirector
from directors.moodDirector import MoodDirector
from gesture.gestureReader import GestureReader

from swamp.bed.swampbedConstants import BED_OSC_PORT , PANEL_OSC_PORT
from swamp.patches.patchlibrary import TEST_PATCH

import traceback

from swamp.broodswarm import Broodswarm
from swamp.bed.bedmapper import Bedmapper

from swamp.cicada.cicadaConstants import BROOD_IDS
from swamp.cicada.swarmReader import SwarmReader
from swamp.bed.swampbedConstants import BED_PREFIX , PANEL_PREFIX , MOOD_PREFIX

from core.installationConstants import MODE 
from hardware.hardwareConstants import MOTHER_PORT,MOTHER_BAUD , MOTHER_PANEL_PORT , MOTHER_LED_PORT

from led.ledlinkManager import LedLinkManager

from monitoring.status_logger import STATUS_REPORT , REPORT_INTERVAL , add_event

import time


class SwampbedDirector():


    def __init__(self):

      
        #swampbed variables
        #main switch to be on
        self.isSwampActive = False
        #check for audio connectivity
        self.isAudioConnected = False
        self.isAudioActive = False

        #status report

        self.lastReport = 0
        #check for patch availability


        #check connections


        #setup motherpanel
        self.motherPanel = MotherPanel()
        #setup puredatamanager
        self.puredatabed = PuredataManager(TEST_PATCH , BED_OSC_PORT , PANEL_OSC_PORT)
        #setup buglink to mother 
        self.buglink = BugLinkManager( MOTHER_PORT , MOTHER_BAUD)
        #setup panellink 
        self.panellink = PanellinkManager(MOTHER_PANEL_PORT, MOTHER_BAUD)
        #setup Bedmapper
        self.bedmapper = Bedmapper()
        #setup led link
        self.ledLink = LedLinkManager(MOTHER_LED_PORT , MOTHER_BAUD)
        #setup gesture reader
        self.gestureReader = GestureReader()
        #setup mooddirector
        self.moodDirector = MoodDirector(self.ledLink , self.puredatabed)
        #setup motherpanel director
        self.panelDirector = PanelDirector(self.motherPanel , self.puredatabed , self.moodDirector , self.gestureReader)
   
        #initialise swarm
        self.swarm = Broodswarm(BROOD_IDS)
       #setup swarmreader
        self.swarmReader = SwarmReader(self.swarm)

    #start PD , open port
    def start(self):
        #get current mode
        print(f"[SWAMPBEDDIRECTOR] Current Mode : {MODE}")

        #start puredata 

        # if DEV_MODE:
        #     print ("[SWAMPBEDDIRECTOR] Starting in DEVMODE")
        #     return True

        # self.puredatabed.start()
        # self.buglink.open()
        # self.panellink.open()
   
        if not self.puredatabed.start():
            print("[SWAMPBEDDIRECTOR] Puredata Not Started")
            return False


         #start MOTHER PORT link
        if not self.buglink.open():
            print("[SWAMPBEDDIRECTOR] MOTHER Port Not Open")
            return False

        if not self.ledLink.open():
            print("[SWAMPBEDDIRECTOR] LED LINK PORT Not Open"  )
            return False
        
        if not self.panellink.open():
            print("[SWAMPBEDDIRECTOR] MOTHER Panel Port Not Open")
            return False      

     

        #after everything has been iniitialised
        self.isSwampActive = True

        print("[SWAMPBEDDIRECTOR] PUREDATA , MOTHER PORT , PANEL PORT , LED PORT - Everything Started Successfully")

        return True
    
    def tick(self, now):

        self._read_bug_frames(now)
        self._read_panel_frames(now)
        self._read_led_frames(now)

        self._process_events(now)
        self._process_levels(now)


        if (now - self.lastReport) >=  REPORT_INTERVAL:
            self._report_status(now)
            self.lastReport = now

        try:
            #gesture
            gesture = self.gestureReader.update(now)
            
            if gesture is not None:
                print(f"[SWAMPBEDDIRECTOR] Gesture: {gesture} Received. Calling Mood Director")
                self.moodDirector.on_gesture(gesture , now)
        except Exception as e:
            add_event(f"gesture_failed as {e}")
            traceback.print_exc()

    #probably can combine later if theres time 

    def _report_status(self , now):
        #pulls data of current status for logger to take
        active_cicadas = self.swarm.active_count(now)
        calling_count = self.swarm.calling_count(now)   

        cicadaStatusMessages = {} 
        panelStatusMessages = {}

        for address, ( value, sent_at) in self.puredatabed.lastSent.items():
            if address.startswith(BED_PREFIX):
                name = address[len(BED_PREFIX):]
                cicadaStatusMessages[name] = {
                    "value" : value,
                    "age" : round(now - sent_at, 1),
                }
            elif address.startswith(PANEL_PREFIX):
                name = address[len(PANEL_PREFIX):]
                panelStatusMessages[name] = {
                    "value" : value,
                    "age" : round(now - sent_at, 1),
                }
            elif address.startswith(MOOD_PREFIX):
                name = address[len(MOOD_PREFIX):]
                panelStatusMessages[name] = {
                    "value" : value,
                    "age" : round(now - sent_at, 1),
                }                
            else:
                print(f"[SWAMPBEDDIRECTOR Uncognised Address {address}]")

        cicadas =self.swarm.status(now)
        swarm = self.swarmReader.status(now)
        mapped = self.bedmapper.bedvalues.copy()

        STATUS_REPORT["cicadas"] = cicadas

        STATUS_REPORT["current_active_cicadas"] = active_cicadas
        STATUS_REPORT["current_calling_cicadas"] = calling_count

        STATUS_REPORT["cicada_swarm"] = swarm

        STATUS_REPORT["cicada_messages_to_puredata"]  = cicadaStatusMessages

        STATUS_REPORT["panel_messages_to_puredata"] = panelStatusMessages

        STATUS_REPORT["mapped"] = mapped

        STATUS_REPORT["current_pot_values"] = self.panelDirector.get_current_pot_values()
        STATUS_REPORT["current_button_press"] = self.panelDirector.get_current_panel_button_pressed()

        STATUS_REPORT["current_active_gesture"] = self.gestureReader.get_current_gesture()

        STATUS_REPORT["current_mother_mood"]  = self.moodDirector.get_current_mood()


        STATUS_REPORT["current_zone_touched"] = self.moodDirector.get_current_zone_touched()


    #reads incoming frames
    def _read_bug_frames(self, now):
        try:

            frames = self.buglink.poll()
     

            #print(f"[SWAMPBEDDIRECTOR] Frames: ",frames, ".There are ",self.buglink.droppedFrames, " Dropped Frames: ")       

            #map to cicada
            for frame in frames:
                #print(frame)
                self.swarm.update(frame , now) 

                bugId = frame['id']            

                #print(f"[SWAMPBEDDIRECTOR] Current Updated Cicada: BUGID : {bugId} - {self.swarm.broodlings[bugId]}")
                #print(f"[SWAMPBEDDIRECTOR] Current Cicadas: BUGID : {bugId} - {self.swarm.broodlings}")

        except Exception as e:
            print(f"[SWAMPBEDDIRECTOR Cant read incoming frames because of : {e}] ")
            traceback.print_exc()

    def _read_panel_frames(self,now):
        try:
            panel_frames = self.panellink.poll()


            for frame in panel_frames:
                self.motherPanel.update(frame)
                self.panelDirector.update(now)


                #print(f"[SWAMPBEDDIRECTOR] Current Pot + Button Reads: {frame}")


        except Exception as e:
            print(f"[SWAMPBEDDIRECTOR Cant read incoming panel frames because of : {e}] ")
            traceback.print_exc()

    def _read_led_frames(self,now):
        try:    
            #director already polls frames 
            self.moodDirector.update(now)
        except Exception as e:
            print(f"[SWAMPBEDDIRECTOR Cant read incoming LED frames because of : {e}]")
            traceback.print_exc()


    def _process_events(self , now):

    
        for name, value in self.swarmReader.events(now):
            self.puredatabed.send(f"{BED_PREFIX}{name}",value)

    
    #send out commands . values to mothers 
    def _process_levels(self,now):
        #send for bed mapper
        #continuous mapping

        levels = self.swarmReader.read(now)
        #to updates
        self.bedmapper.update(levels)
        for name,value in self.bedmapper.bedvalues.items():
            self.puredatabed.send(f"{BED_PREFIX}{name}" , value)




    def stop(self):
        #stop puredata - [MIGHT NOT BE STOPPING IT PROPERLY]
        self.puredatabed.stop() 

        #close bug and panel link
        self.buglink.close()
        self.panellink.close()
        #close led link
        self.ledLink.close()

    def restart(self):
        self.stop()
        self.start()

  


