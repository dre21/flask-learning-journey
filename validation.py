import re


# ── TODO: add validate_product_data() helper here ─────────────────────────────
def validate_product_data(data, require_all=True):
    """
    Validates product fields from a request body dict.
        
    Args:
        data: product data that need to be validated
        require_all: boolean if true, all field must be present (use for POST).

    Returns:
        (error_message, status_code) on failure, or (None, None) on success.
    """
    required = ['name', 'sku', 'price']
    missing = [f for f in required if data.get(f) in (None, '')]
    if require_all and missing:
        return f"Missing required fields {missing}", 400
    
    name  = data.get('name')
    if name is not None:
        if not isinstance(name, str) or not name.strip():
            return "name cannot be empty", 400
        if len(name.strip()) > 100:
            return "name cannot exceed 100 characters", 422

    sku = data.get('sku')
    if sku is not None and (not isinstance(sku, str) or not re.fullmatch(r'[A-Z][0-9]{3}', sku)):
        return "sku must be 1 capital letter (A-Z) followed by 3 digits (e.g. A123)", 422

    price = data.get('price')
    if price is not None:
        if not isinstance(price, (int, float)) or isinstance(price, bool):
            return "price must be a number", 400
        if price < 0:
            return "price must be 0 or greater", 422

    stock = data.get('stock')
    if stock is not None:
        if not isinstance(stock, int) or isinstance(stock, bool):
            return "stock must be an integer", 400
        if stock < 0:
            return "stock must be 0 or greater", 422
        
    return None, None

