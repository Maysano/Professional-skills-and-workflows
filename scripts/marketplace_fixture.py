"""Illustrative offline consumer; fixture terms are not real marketplace prices."""
from decimal import Decimal

def estimate(index, selections):
    if index.get('schema_version') != '1.0': return {'status':'price to be confirmed'}
    items={item['id']:item for item in index.get('plugins',[])}
    merged={}
    for selection in selections:
        ident=selection['id']; qty=selection.get('quantity')
        if not isinstance(qty,int) or isinstance(qty,bool) or qty < 1: return {'status':'price to be confirmed'}
        if ident in merged and merged[ident] != qty: return {'status':'price to be confirmed'}
        merged[ident]=qty
    lines=[]; subtotal=Decimal('0')
    for ident,qty in sorted(merged.items()):
        item=items.get(ident)
        if not item or item.get('annual_price') is None or item.get('currency') != index.get('currency'): return {'status':'price to be confirmed'}
        total=Decimal(str(item['annual_price']))*qty; subtotal+=total
        lines.append({'id':ident,'quantity':qty,'annual':str(total)})
    discount=Decimal('0')
    for bundle in index.get('bundles',[]):
        if set(bundle['ids']).issubset(merged):
            # Discount applies only to named components and equal bundled units.
            units=min(merged[x] for x in bundle['ids'])
            eligible=sum(Decimal(str(items[x]['annual_price']))*units for x in bundle['ids'])
            discount=max(discount,eligible*Decimal(str(bundle['discount_percent']))/100)
    return {'status':'estimate','currency':index.get('currency'),'lines':lines,'subtotal':str(subtotal),'discount':str(discount),'total':str(subtotal-discount)}
