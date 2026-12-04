



class Trigger:
    def __init__(self , high , low):
        self.high = high
        self.low = low
        self.armed = True




    def check(self , value):    
        if value >= self.high and self.armed == True:
            self.armed = False
            return True
 
        elif value <= self.low and self.armed == False:
            
            self.armed = True
            return False
        else:
            return False