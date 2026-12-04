from itertools import combinations


def _support(transactions, itemset):
    s = set(itemset)
    return sum(s.issubset(t) for t in transactions) / len(transactions)


def apriori(transactions, min_support=0.02, max_len=3):
    """Apriori tối giản: trả về dict itemset -> support."""
    transactions = [set(t) for t in transactions]
    # Tidset giúp tính support bằng giao các tập chỉ số thay vì quét lại mọi giao dịch.
    tidsets = {}
    for i, t in enumerate(transactions):
        for item in t:
            tidsets.setdefault(item, set()).add(i)
    items = sorted({x for t in transactions for x in t})
    result = {}
    level = set()
    for x in items:
        sup = len(tidsets[x]) / len(transactions)
        if sup >= min_support:
            level.add((x,)); result[(x,)] = sup
    while level and len(next(iter(level))) <= max_len:
        next_level = set()
        for itemset in level:
            tids = tidsets[itemset[0]].copy()
            for item in itemset[1:]: tids &= tidsets[item]
            result[itemset] = len(tids) / len(transactions)
        if len(next(iter(level))) >= max_len:
            break
        ordered = sorted(level)
        k = len(ordered[0]) + 1
        for a, b in combinations(ordered, 2):
            candidate = tuple(sorted(set(a) | set(b)))
            if len(candidate) != k or any(tuple(x) not in level for x in combinations(candidate, k - 1)):
                continue
            next_level.add(candidate)
        kept = set()
        for c in next_level:
            tids = tidsets[c[0]].copy()
            for item in c[1:]: tids &= tidsets[item]
            sup = len(tids) / len(transactions)
            if sup >= min_support:
                tidsets[c] = tids; kept.add(c); result[c] = sup
        level = kept
    return result


def association_rules(itemsets, min_confidence=0.2):
    rows = []
    for itemset, sup in itemsets.items():
        if len(itemset) < 2:
            continue
        whole = set(itemset)
        for r in range(1, len(itemset)):
            for left_tuple in combinations(itemset, r):
                left = tuple(sorted(left_tuple))
                right = tuple(sorted(whole - set(left)))
                conf = sup / itemsets.get(left, 0) if itemsets.get(left, 0) else 0
                if conf >= min_confidence:
                    consequent_sup = itemsets.get(right, 0)
                    lift = conf / consequent_sup if consequent_sup else 0
                    kulc = 0.5 * (conf + sup / itemsets.get(right, 1))
                    ir = abs(itemsets.get(left, 0) - consequent_sup) / (itemsets.get(left, 0) + consequent_sup or 1)
                    rows.append({'antecedents': left, 'consequents': right, 'support': sup,
                                 'confidence': conf, 'lift': lift, 'kulczynski': kulc, 'ir': ir})
    return rows
