def read_input(path: str) -> list[tuple[int, int]]:
    points = []
    with open(path) as f:
        for line in f:
            if line.strip():
                x, y = map(int, line.split(','))
                points.append((x, y))
    return points


def part1(points: list[tuple[int, int]]) -> int:
    n = len(points)
    max_area = 0
    for i in range(n):
        x1, y1 = points[i]
        for j in range(i + 1, n):
            x2, y2 = points[j]
            area = (abs(x1 - x2) + 1) * (abs(y1 - y2) + 1)
            if area > max_area:
                max_area = area
    return max_area


def _build_vertical_edges(points):
    edges = []
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[(i + 1) % len(points)]
        if p1[0] == p2[0]:
            x, y1, y2 = p1[0], *sorted([p1[1], p2[1]])
            edges.append((x, y1, y2))
    return edges


def _build_horizontal_paths(points):
    paths = {}
    for i in range(len(points)):
        p1 = points[i]
        p2 = points[(i + 1) % len(points)]
        if p1[1] == p2[1]:
            y = p1[1]
            x1, x2 = sorted([p1[0], p2[0]])
            paths.setdefault(y, []).append((x1, x2))
    return paths


def _inside_intervals(vertical_edges, y):
    crossings = [x for x, y1, y2 in vertical_edges if y1 <= y < y2]
    crossings.sort()
    intervals = []
    for k in range(0, len(crossings), 2):
        intervals.append((crossings[k], crossings[k + 1]))
    return intervals


def _interval_contains(intervals, lo, hi):
    for a, b in intervals:
        if a <= lo and hi <= b:
            return True
    return False


def part2(points: list[tuple[int, int]]) -> int:
    red = set(points)
    green = set()

    for i in range(len(points)):
        p1 = points[i]
        p2 = points[(i + 1) % len(points)]
        if p1[0] == p2[0]:
            y1, y2 = sorted([p1[1], p2[1]])
            for y in range(y1 + 1, y2):
                green.add((p1[0], y))
        else:
            x1, x2 = sorted([p1[0], p2[0]])
            for x in range(x1 + 1, x2):
                green.add((x, p1[1]))

    vertical_edges = _build_vertical_edges(points)
    horizontal_paths = _build_horizontal_paths(points)

    ys = sorted({y for _, y in points})

    # Precompute interior intervals for each y-range segment
    # seg_intervals[j] = intervals for y in (ys[j], ys[j+1]-1) (strictly between two unique y values)
    # y_intervals[j] = intervals for y = ys[j] (including horizontal paths)
    seg_intervals = []
    y_intervals = []

    for y_val in ys:
        intervals = _inside_intervals(vertical_edges, y_val)
        # Extend with horizontal paths at this y
        for x1, x2 in horizontal_paths.get(y_val, []):
            intervals.append((x1, x2))
        # Merge overlapping intervals
        intervals.sort()
        merged = []
        for a, b in intervals:
            if merged and a <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        y_intervals.append(merged)

    for j in range(len(ys) - 1):
        y_start = ys[j]
        intervals = _inside_intervals(vertical_edges, y_start)
        intervals.sort()
        merged = []
        for a, b in intervals:
            if merged and a <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        seg_intervals.append(merged)

    max_area = 0
    n = len(points)

    for i in range(n):
        x1, y1 = points[i]
        for j in range(i + 1, n):
            x2, y2 = points[j]
            minx, maxx = sorted([x1, x2])
            miny, maxy = sorted([y1, y2])
            w = maxx - minx + 1
            h = maxy - miny + 1
            area = w * h
            if area <= max_area:
                continue

            valid = True

            # Check each y value in [miny, maxy]
            # Find the index in ys
            lo_idx = 0
            while lo_idx < len(ys) and ys[lo_idx] < miny:
                lo_idx += 1
            hi_idx = lo_idx
            while hi_idx < len(ys) and ys[hi_idx] <= maxy:
                hi_idx += 1
            hi_idx -= 1

            # Check specific y values (where horizontal paths might exist)
            for k in range(lo_idx, hi_idx + 1):
                y_val = ys[k]
                if y_val > maxy:
                    break
                if miny <= y_val <= maxy:
                    intervals = y_intervals[k]
                    if not _interval_contains(intervals, minx, maxx):
                        valid = False
                        break

            if not valid:
                continue

            # Check segments between y values
            for k in range(lo_idx, hi_idx):
                seg_start = max(ys[k] + 1, miny)
                seg_end = min(ys[k + 1] - 1, maxy)
                if seg_start <= seg_end:
                    intervals = seg_intervals[k]
                    if not _interval_contains(intervals, minx, maxx):
                        valid = False
                        break

            # Check tail segment after last ys value
            if valid and maxy > ys[-1]:
                seg_start = max(ys[-1] + 1, miny)
                seg_end = maxy
                if seg_start <= seg_end:
                    intervals = _inside_intervals(vertical_edges, seg_start)
                    intervals.sort()
                    merged = []
                    for a, b in intervals:
                        if merged and a <= merged[-1][1] + 1:
                            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
                        else:
                            merged.append((a, b))
                    if not _interval_contains(merged, minx, maxx):
                        valid = False

            # Check head segment before first ys value
            if valid and miny < ys[0]:
                seg_start = miny
                seg_end = min(ys[0] - 1, maxy)
                if seg_start <= seg_end:
                    intervals = _inside_intervals(vertical_edges, seg_start)
                    intervals.sort()
                    merged = []
                    for a, b in intervals:
                        if merged and a <= merged[-1][1] + 1:
                            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
                        else:
                            merged.append((a, b))
                    if not _interval_contains(merged, minx, maxx):
                        valid = False

            if valid:
                max_area = area

    return max_area


def main() -> None:
    points = read_input("2025/Day09/input.txt")
    print("Part 1:", part1(points))
    print("Part 2:", part2(points))


if __name__ == "__main__":
    main()
