import os
import sys
from bisect import bisect_right
from collections import Counter


def compress(items):
    """Group identical (w, v) items into binary-split bounded chunks."""
    counts = Counter(items)
    if len(counts) == len(items):
        return items
    out = []
    for (w, v), c in counts.items():
        k = 1
        while c:
            take = k if k < c else c
            out.append((w * take, v * take))
            c -= take
            k <<= 1
    return out


def cap_dp(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        if w > cap:
            continue
        # list-comp scan: candidate from dp shifted by w
        cand = [x + v for x in dp[: cap + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], cand)]
    return dp[cap]


def value_dp(items, total_v, cap):
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        cand = [x + w for x in dp[: total_v + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], cand)]
    best = total_v
    while dp[best] > cap:
        best -= 1
    return best


def subsets(items):
    pairs = [(0, 0)]
    for w, v in items:
        pairs += [(pw + w, pv + v) for pw, pv in pairs]
    return pairs


def mitm(items, cap):
    half = len(items) // 2
    left = subsets(items[:half])
    right = subsets(items[half:])
    right.sort()
    # Pareto frontier: weight ascending, value strictly increasing
    fw = []
    fv = []
    best_v = -1
    for w, v in right:
        if v > best_v:
            fw.append(w)
            fv.append(v)
            best_v = v
    best = 0
    for w, v in left:
        if w > cap:
            continue
        i = bisect_right(fw, cap - w) - 1
        total = v + (fv[i] if i >= 0 else 0)
        if total > best:
            best = total
    return best


def solve_case(items, cap):
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    total_v = sum(v for _, v in usable)
    if total_w <= cap:
        return total_v
    usable = compress(usable)
    n = len(usable)
    # cost model: pick the cheapest exact method for this case shape
    cost_cap = n * (cap + 1)
    cost_val = n * (total_v + 1)
    cost_mitm = (1 << ((n + 1) // 2)) * 24 if n <= 40 else None
    if cost_mitm is not None and cost_mitm <= cost_cap and cost_mitm <= cost_val:
        return mitm(usable, cap)
    if cost_cap <= cost_val:
        return cap_dp(usable, cap)
    return value_dp(usable, total_v, cap)


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = os.listdir("/input")
        name = names[0]
        in_path = os.path.join("/input", name)
        out_path = os.path.join("/output", name.rsplit(".", 1)[0] + ".out")
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))
    answers = []
    if nums:
        t = nums[0]
        i = 1
        for _ in range(t):
            n, cap = nums[i], nums[i + 1]
            i += 2
            items = list(zip(nums[i : i + 2 * n : 2], nums[i + 1 : i + 2 * n : 2]))
            i += 2 * n
            answers.append(str(solve_case(items, cap)))
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")


if __name__ == "__main__":
    main()
