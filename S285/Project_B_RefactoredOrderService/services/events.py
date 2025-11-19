EVENTS=[]

class OrderEventPublisher:
    def publish(self, event):
        # Append to local events list to simulate publishing
        EVENTS.append(event)
        return True
