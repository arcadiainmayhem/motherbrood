

from swamp.cicada.cicadaConstants import SWARM_DENSITY_PEAK_HIGH_THRESHOLD , SWARM_DENSITY_PEAK_LOW_THRESHOLD , HANDLING_FULL_FLIPS , SHADOW_FULL , NOTICED_HIGH_THRESHOLD  , NOTICED_LOW_THRESHOLD  , DISTURBED_HIGH_THRESHOLD, DISTURBED_LOW_THRESHOLD
from swamp.bed.swampbedConstants import BED_CONTINUOUS, BED_EVENTS
import statistics
from core.utilities import clamp
from swamp.cicada.trigger import Trigger

#continous
#density  tension rest unrest

class SwarmReader():

    def __init__(self,broodswarm):

        self.broodswarm = broodswarm
        #checks for events 
        self.peak_trigger = Trigger(SWARM_DENSITY_PEAK_HIGH_THRESHOLD , SWARM_DENSITY_PEAK_LOW_THRESHOLD)
        self.disturbed_trigger = Trigger(DISTURBED_HIGH_THRESHOLD,DISTURBED_LOW_THRESHOLD)
        self.noticed_trigger =Trigger(NOTICED_HIGH_THRESHOLD ,NOTICED_LOW_THRESHOLD )

        self.readers = {
            #describing life of cicada
            "density" : self.density,
            "tension" : self.tension,
            "rest" : self.rest,
            "unrest" : self.unrest,


        }       

    def status(self , now ):
        swarm_status = {}

        swarm_status = self.read(now)

        swarm_status["handling"] = self.handling(now)
        swarm_status["shadow"] = self.shadow(now)

        return swarm_status


    def read(self,now):
        values = {}
        for name in BED_CONTINUOUS:
            values[name] = self.readers[name](now)
        return values

    def events(self,now):
        events = []

        for bug_id in self.broodswarm.get_and_drain_call_onsets():
            events.append(("call_onset",bug_id))
        if self.peak_trigger.check(self.density(now)):
            events.append(("swarm_peak",1))
        #disturb - can send per bug? 
        if self.disturbed_trigger.check(self.handling(now)):
            events.append(("disturbed", 1))
        #noticed
        if self.noticed_trigger.check(self.shadow(now)):
            events.append(("noticed",1))

            

        return events

    #-- CONTINUOUS 

    #uses time to check exact
    def density(self , now):
        active_bugs = self.broodswarm.active_count(now)

        if active_bugs == 0:
            return 0.0
        
        bugs_in_calling = self.broodswarm.calling_count(now)

        current_density = bugs_in_calling / active_bugs

        return current_density


    def handling(self,now):
        return clamp(self.broodswarm.tilt_flips(now)/ HANDLING_FULL_FLIPS ,0 , 1)


    def shadow(self , now):
        drops = self.broodswarm.light_drops(now)

        if not drops:
            return 0.0
        return clamp(max(drops) / SHADOW_FULL , 0 , 1)

    def tension(self , now):
        return self.broodswarm.mean_arousal(now)



    def rest(self,now):
        active_bugs = self.broodswarm.active_count(now)
        

        if active_bugs == 0:
            return 0.0
        
        resting_bugs = self.broodswarm.bugs_at_rest(now)
        #float value
        bugs_at_rest = resting_bugs / active_bugs

        return bugs_at_rest


    #spread of arousal 
    def unrest(self,now):
        values = self.broodswarm.arousals(now)

        if not values:
            return 0.0
        return clamp(statistics.pstdev(values) * 2 , 0 , 1)

 

