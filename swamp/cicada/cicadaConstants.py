from enum import Enum , IntEnum

#SCHEMA OF CICADA - MUST MATCH WITH MOTHER
BUG_FRAME = {
    "type":int,
    "id" : int,
    "firmware":int,
    "uptime":int,
    "packetCount":int,

    "arousal" : float,
    "state" : int,
    "personality":int,


    #SENSORS

    "batteryMv" : int,
    "tiltFlips" : int,

    "light" : int,


}

CICADASTATES = {
    "STATE_RISING" : 0 ,
    "STATE_CALLING" : 1,
    "STATE_REFRACTORY" : 2
}

class PERSONALITY_NAMES(IntEnum):
  CICADA_UNCERTAIN = 0
  CICADA_EAGER = 1
  CICADA_RELUCTANT = 2
  CICADA_SCARED = 3
  CICADA_BRAVE = 4
  CICADA_RESTLESS = 5


#NUMBER OF CICADAS - 10
BROOD_IDS = { 0  , 1 , 2 , 3, 4, 5, 6, 7, 8, 9}



#FOR CALLING COUNT
CALLING_HOLD = 0.60  # seconds; tune by ear



#CICADA VARIABLES
BROOD_TIMEOUT = 3

#TILT RELATED
TILT_WINDOW = 4 #seconds of history
HANDLING_FULL_FLIPS = 30 #flips in window that count as handled

#LIGHT RELATED
LIGHT_BASELINE_RATE = 0.01
SHADOW_FULL = 0.5     

BATTERY_LOW_MV = 3500  

#FOR INTEPRETER
SWARM_DENSITY_PEAK_HIGH_THRESHOLD = 0.65
SWARM_DENSITY_PEAK_LOW_THRESHOLD = 0.40
NOTICED_HIGH_THRESHOLD = 0.4
NOTICED_LOW_THRESHOLD  = 0.15
DISTURBED_HIGH_THRESHOLD = 0.5
DISTURBED_LOW_THRESHOLD = 0.1