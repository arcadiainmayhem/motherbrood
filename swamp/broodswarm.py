from swamp.cicada.cicadaConstants import BROOD_TIMEOUT , BUG_FRAME , CICADASTATES , CALLING_HOLD , TILT_WINDOW ,LIGHT_BASELINE_RATE , BATTERY_LOW_MV, PERSONALITY_NAMES
from collections import deque

class Broodswarm:

    def __init__(self , brood_ids):
        #container for cicadas
        self.broodlings = {}
        
        self.call_onsets = []
        #initialise broodlings
        self.tilt_log = deque() #for time, bugid, flips

        for broodling in brood_ids:

            row = {}
            self.broodlings[broodling] = row

            for name in BUG_FRAME:
                #skip id
                if name != "id":
                    row[name] = None

            row["last_seen"] = None
            
            row["light_baseline"] = None
        

    def update(self , frame, now):
        #check incoming value under key - id
        
        brood_id = frame["id"]
        


        #return if id is not 
        if brood_id not in self.broodlings:
            return 


        #check against row for correct broodling to update based on id
        row = self.broodlings[brood_id]
        
        
        previous_state = row["state"]
        #check through incoming frame 
        for name in frame:
            if name != "id":
                row[name] = frame[name]


        #time specific
        row["last_seen"] = now

        #tilt specific
        flips = frame["tiltFlips"]
        if flips:
            self.tilt_log.append((now,brood_id,flips))
        self._trim_tilts(now)

        #light specific - once every packet
        light = frame["light"] / 255
        if row["light_baseline"] is None:
            row["light_baseline"] = light
        row["light_baseline"] += (light - row["light_baseline"]) * LIGHT_BASELINE_RATE

        #after copying
        current_state = row["state"]

        if row["state"] == CICADASTATES["STATE_CALLING"]:
            row["last_calling"] = now

        #check against previous state for change
        if current_state != previous_state:
            #statechange
            if current_state== CICADASTATES["STATE_CALLING"]:
                self.call_onsets.append(brood_id)

        
    def status(self,now):

        swarm_status ={}

        self._trim_tilts(now)
        
        for brood_id,row in self.broodlings.items():
            bug_status = {}

            bug_status["id"] = brood_id

            if row["last_seen"] is None:
                bug_status["seen"] = False
                swarm_status[brood_id] = bug_status
                continue

            bug_status["seen"] = True  

        
            bug_status["state"] = row["state"]
            bug_status["arousal"] = row["arousal"]

            #will get number
            personality = PERSONALITY_NAMES[row["personality"]]
            bug_status["personality"]= personality


            #SENSORS
            #battery
            battery_low = row["batteryMv"] <= BATTERY_LOW_MV
            bug_status["batteryMv"] = row["batteryMv"]
            bug_status["battery_low"] = battery_low
            

            #get tilt log for specific bug
            bug_status["tiltFlips"] = sum(flips for _, bug_id, flips in self.tilt_log if bug_id == brood_id)

            #lastSeen
            seen_ago = now - row["last_seen"]
            bug_status["seen_ago"] = seen_ago

            #light
            drop =  self.light_drops(now)
            bug_status["light"] = row["light"] / 255
            bug_status["light_baseline"] = row["light_baseline"]
            bug_status["light_drops"] = self._light_drop(row)


            swarm_status[brood_id] = bug_status

        return swarm_status
    #return values of broodlings

    def seen_recently(self, brood_id , now):

        row = self.broodlings[brood_id]

        #guard against None error
        if row["last_seen"] is None:
            return False

        age = now - row["last_seen"]
        
        return age < BROOD_TIMEOUT


    
    #what else would director ask for

    #CHECK BUGS FOR STATE CALLING
    def calling_count(self, now):
        count = 0
        for row in self._active_bugs(now):
            t = row.get("last_calling")
            if t is not None and (now - t) < CALLING_HOLD:
                count += 1
        return count

    #CHECK BUGS FOR STATE REFACTORY
    def bugs_at_rest(self,now):
        rest_count = 0
        for row in self._active_bugs(now):
            if row["state"] == CICADASTATES["STATE_REFRACTORY"]:
                rest_count += 1
        return rest_count




    def mean_arousal(self , now):



        values = self.arousals(now)

        if not values:
            return 0.0

        return sum(values) / len(values)

    def arousals(self,now):
        values = []

        for row in self._active_bugs(now):
            values.append(row["arousal"])

        return values

    def active_count(self, now):
        total = len(self._active_bugs(now)) #returns int
        return total

    def _active_bugs(self, now ):

    
        active_rows_of_bugs = []
        #loop through total swarm + check seen recently
        for brood in self.broodlings:
            if (self.seen_recently(brood, now)):
                #seen recently
                active_rows_of_bugs.append(self.broodlings[brood])

        return active_rows_of_bugs


    def get_and_drain_call_onsets(self):
        onset = self.call_onsets
        self.call_onsets = []
        return onset

 
    
    def tilt_flips(self,now):
        #drop entries older than the window
        self._trim_tilts(now)
        return sum(flips for _ , _, flips in self.tilt_log)

    def _trim_tilts(self,now):
        while self.tilt_log and now - self.tilt_log[0][0] > TILT_WINDOW:
            self.tilt_log.popleft()

    #light
    
    def _light_drop(self,row):

        baseline = row["light_baseline"]

        light = row["light"] / 255
        if baseline is None or baseline == 0:
            return None
        else:
            return (baseline - light) / baseline
    
    def light_drops(self,now):
        drops = []
        for row in self._active_bugs(now):
                drop = self._light_drops(row)

                if drop is not None:
                    drops.append(drop)

        return drops