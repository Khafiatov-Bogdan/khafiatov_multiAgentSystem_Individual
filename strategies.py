import logging
import math


def evaluate_bids(bids, ingredients):
    stock = {ing.name: ing.quantity for ing in ingredients}

    used = {}
    for name, bid in bids.items():
        for ing_name, need in bid['recipe'].items():
            used[ing_name] = used.get(ing_name, 0) + need * bid['portions']

    can_satisfy_all = all(
        used.get(ing_name, 0) <= stock.get(ing_name, 0)
        for ing_name in used
    )

    if can_satisfy_all:
        return True, {name: bid['portions'] for name, bid in bids.items()}

    return False, None


def auction_with_guarantee(bids, ingredients, min_portions=1):
    stock = {ing.name: ing.quantity for ing in ingredients}
    remaining = dict(stock)

    allocation = {}

    for name, bid in bids.items():
        if bid['portions'] <= 0:
            allocation[name] = 0
            continue

        max_by_stock = min(
            int(remaining.get(ing_name, 0) // need)
            for ing_name, need in bid['recipe'].items()
        )
        portions = min(min_portions, bid['portions'], max_by_stock)

        for ing_name, need in bid['recipe'].items():
            remaining[ing_name] = remaining.get(ing_name, 0) - need * portions

        allocation[name] = portions
        logging.info('  гарантия: %s получает %d порций, осталось: %s',
                     name, portions, remaining)

    ordered = sorted(bids.items(), key=lambda kv: kv[1]['price'], reverse=True)
    logging.info('auction_with_guarantee: порядок по цене: %s',
                 [(name, bid['price']) for name, bid in ordered])

    for name, bid in ordered:
        already = allocation.get(name, 0)
        extra_request = bid['portions'] - already
        if extra_request <= 0:
            continue

        max_by_stock = min(
            int(remaining.get(ing_name, 0) // need)
            for ing_name, need in bid['recipe'].items()
        )
        extra = min(extra_request, max_by_stock)

        for ing_name, need in bid['recipe'].items():
            remaining[ing_name] = remaining.get(ing_name, 0) - need * extra

        allocation[name] = already + extra
        logging.info('  аукцион: %s (цена %.2f) получает ещё %d порций, итого %d, осталось: %s',
                     name, bid['price'], extra, allocation[name], remaining)

    return allocation