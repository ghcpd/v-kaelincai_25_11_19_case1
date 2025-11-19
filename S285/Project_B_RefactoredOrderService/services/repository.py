ORDERS={}

class OrderRepository:
    def save(self, order):
        import uuid
        order_id = 'ord_'+str(uuid.uuid4())
        ORDERS[order_id] = order
        return order_id

    def get(self, order_id):
        return ORDERS.get(order_id)
