
import copy
import time
from collections import deque

REPORT_INTERVAL = 10

#length with size limit
EVENTS =  deque(maxlen=50)


COMMANDS = {
    "shutdown" : False,
    "restart" : False
}

STATUS_REPORT ={


     "cicadas" : None,
     "current_active_cicadas" :  None,
     "current_calling_cicadas" : 0,

     "cicada_swarm":None,

     "cicada_messages_to_puredata" :  None,

     "panel_messages_to_puredata":  None,

     "mapped" : None,

     "current_pot_values" : None,
     "current_button_press" : None,

     "current_active_gesture" :  None,

     "current_mother_mood" :  None,

     "current_zone_touched" :  None,
}

#events tracking
    #port loss
    #port missing
    #bug missing
    #pd restarted




def add_event(text ):
    now = time.strftime("%H:%M:%S")
    EVENTS.append((text, now ))

def get_error_report():
    return list(EVENTS)

def get_snapshot():
    copied = copy.deepcopy(STATUS_REPORT)
    #show recent events in snapshot
    copied["recent_events"] = get_error_report()
    return copied