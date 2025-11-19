def validate_payload(payload):
    if payload.get('action')!='create_order':
        return False,'INVALID_ACTION'
    user_id = payload.get('user_id')
    items = payload.get('items')
    if not user_id or not isinstance(user_id,str):
        return False,'INVALID_USER'
    if not items or not isinstance(items,list):
        return False,'INVALID_ITEMS'
    for it in items:
        if not isinstance(it.get('sku'),str):
            return False,'INVALID_ITEM_SKU'
        qty = it.get('quantity')
        try:
            qty = int(qty)
        except Exception:
            return False,'INVALID_QUANTITY'
        if qty<=0:
            return False,'INVALID_QUANTITY'
    return True,None
