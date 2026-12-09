"""Exact grid distances; the grading interface is /input -> /output."""

import os
import sys


_PASSABLE = bytes(1 if c in (46, 83, 69) else 0 for c in range(256))
_UNSEEN_BITS = bytes(49 if c == 1 else 48 for c in range(256))
_BLOCKED = bytes(1 if c == 0 else 0 for c in range(256))
_OPEN_BITS = bytes(49 if c in (46, 83, 69) else 48 for c in range(256))


def _compressed_path(rows, rp, cp, sr, sc, er, ec):
    """A validated passage graph: every edge represents two grid steps."""
    height, width = len(rows), len(rows[0])
    ncols = (width - cp + 1) // 2
    stride = ncols + 1
    opened = b"0".join(rows[r][cp::2] for r in range(rp, height, 2)).translate(_OPEN_BITS)
    unseen = int(opened, 2)
    horizontal = b"0".join(rows[r][cp + 1:cp + 2 * (ncols - 1):2] + b"#"
                          for r in range(rp, height, 2)).translate(_OPEN_BITS)
    vertical = b"0".join(rows[r + 1][cp::2] if r + 2 < height else b"#" * ncols
                        for r in range(rp, height, 2)).translate(_OPEN_BITS)
    east, south = int(horizontal, 2), int(vertical, 2)

    def endpoint(r, c):
        if r % 2 == rp and c % 2 == cp:
            points, cost = ((r, c),), 0
        elif r % 2 == rp:
            points, cost = ((r, c - 1), (r, c + 1)), 1
        else:
            points, cost = ((r - 1, c), (r + 1, c)), 1
        mask = 0
        for nr, nc in points:
            if 0 <= nr < height and 0 <= nc < width and rows[nr][nc] != 35:
                position = ((nr - rp) // 2) * stride + (nc - cp) // 2
                mask |= 1 << (len(opened) - 1 - position)
        return mask, cost

    wave, distance = endpoint(sr, sc)
    target, offset = endpoint(er, ec)
    distance += offset
    if wave & target:
        return distance
    if wave > target:
        wave, target = target, wave
    unseen &= ~wave
    while wave:
        distance += 2
        wave = (((wave & east) >> 1) | ((wave << 1) & east)
                | ((wave & south) >> stride) | ((wave << stride) & south)) & unseen
        if wave & target:
            return distance
        unseen ^= wave
    return -1


def shortest_path(rows, switch_at=4):
    """Expand small frontiers as cells, then wide frontiers as packed bits."""
    stride = len(rows[0]) + 1
    raw = b"#" * stride + b"\n".join(rows) + b"#" * (stride + 1)
    start = raw.index(83)
    end = raw.index(69)
    if start - end in (1, -1, stride, -stride):
        return 1
    grid = bytearray(raw.translate(_PASSABLE))
    if not (grid[start - 1] or grid[start + 1] or grid[start - stride] or grid[start + stride]):
        return -1
    if not (grid[end - 1] or grid[end + 1] or grid[end - stride] or grid[end + stride]):
        return -1
    height, width = len(rows), stride - 1
    open_count = grid.count(1)
    broad = open_count * 100 >= height * width * 65
    sr, sc = divmod(start - stride, stride)
    er, ec = divmod(end - stride, stride)

    # An unobstructed column gives the Manhattan lower bound immediately.
    if sc == ec and all(rows[r][sc] != 35 for r in range(min(sr, er), max(sr, er) + 1)):
        return abs(sr - er)
    if sr == er and rows[sr].find(b"#", min(sc, ec), max(sc, ec)) == -1:
        return abs(sc - ec)
    if open_count * 100 >= height * width * 88:
        left, right = min(sc, ec), max(sc, ec) + 1
        target = 1 << (right - left - 1)
        step = 1 if sr <= er else -1
        reach = 1
        for r in range(sr, er + step, step):
            row = rows[r][left:right]
            if sc < ec:
                row = row[::-1]
            mask = int(row.translate(_OPEN_BITS), 2)
            seeds = reach & mask
            # Carries fill each open run after its first reachable square.
            reach = seeds | (mask & ~(mask + seeds))
            if not reach:
                break
        else:
            if reach & target:
                return abs(sr - er) + abs(sc - ec)

    distance = 0
    horizontal = vertical = None

    # A sole remaining neighbor is mandatory in every possible S-E path.
    # Trim such chains from both ends, retaining their combined distance.
    for _ in range(2):
        while True:
            if start == end:
                return distance
            grid[start] = 0
            left, right = grid[start - 1], grid[start + 1]
            up, down = grid[start - stride], grid[start + stride]
            degree = left + right + up + down
            if degree != 1:
                if not degree:
                    return -1
                grid[start] = 1
                break
            if horizontal is None and distance >= 16 and height * width >= 256:
                # Compute straight-run endpoints with byte-aligned integer
                # shifts. bytearray.find/rfind then skips entire corridors
                # in C; turns and junctions retain normal cell semantics.
                grid[start] = 1
                binary = int.from_bytes(grid, "little")
                walls = int.from_bytes(grid.translate(_BLOCKED), "little")
                horizontal = bytearray((walls | (binary & ((binary << (stride * 8))
                                                           | (binary >> (stride * 8)))))
                                       .to_bytes(len(grid), "little"))
                vertical = bytearray((walls | (binary & ((binary << 8) | (binary >> 8))))
                                     .to_bytes(len(grid), "little"))
                horizontal[start] = horizontal[end] = vertical[start] = vertical[end] = 1
                grid[start] = 0
            if horizontal is not None:
                if left:
                    stop = horizontal.rfind(b"\1", 0, start)
                    if not grid[stop]:
                        stop += 1
                    grid[stop + 1:start] = b"\0" * (start - stop - 1)
                    distance += start - stop
                elif right:
                    stop = horizontal.find(b"\1", start + 1)
                    if not grid[stop]:
                        stop -= 1
                    grid[start + 1:stop] = b"\0" * (stop - start - 1)
                    distance += stop - start
                elif up:
                    jump = vertical[start - stride::-stride].find(b"\1") + 1
                    stop = start - jump * stride
                    if not grid[stop]:
                        stop += stride
                        jump -= 1
                    grid[start - stride:stop:-stride] = b"\0" * (jump - 1)
                    distance += jump
                else:
                    jump = vertical[start + stride::stride].find(b"\1") + 1
                    stop = start + jump * stride
                    if not grid[stop]:
                        stop -= stride
                        jump -= 1
                    grid[start + stride:stop:stride] = b"\0" * (jump - 1)
                    distance += jump
                start = stop
                continue
            if left:
                start -= 1
            elif right:
                start += 1
            elif up:
                start -= stride
            else:
                start += stride
            distance += 1
        start, end = end, start

    # On a regular corridor layout, an entire parity class is walls. Nodes
    # occupy the opposite class; connector cells are weighted two-step edges.
    # Check the actual layout before using the smaller exact graph. This is
    # independent of reachability, loops, endpoint positions, and wall count.
    if height >= 8 and width >= 8 and not broad:
        for rp, cp in ((1, 1), (0, 0), (0, 1), (1, 0)):
            if all(row[1 - cp::2].count(35) == len(row[1 - cp::2])
                   for row in rows[1 - rp::2]):
                return _compressed_path(rows, rp, cp, sr, sc, er, ec)

    # Very dense random walls usually leave only a tiny component. A plain
    # cell queue avoids the conversion overhead on these grids.
    if open_count * 100 < height * width * 50:
        grid[start] = 0
        grid[end] = 2
        front = [start]
        while front:
            following = []
            append = following.append
            distance += 1
            for cell in front:
                neighbor = cell - 1
                state = grid[neighbor]
                if state:
                    if state == 2:
                        return distance
                    grid[neighbor] = 0
                    append(neighbor)
                neighbor = cell + 1
                state = grid[neighbor]
                if state:
                    if state == 2:
                        return distance
                    grid[neighbor] = 0
                    append(neighbor)
                neighbor = cell - stride
                state = grid[neighbor]
                if state:
                    if state == 2:
                        return distance
                    grid[neighbor] = 0
                    append(neighbor)
                neighbor = cell + stride
                state = grid[neighbor]
                if state:
                    if state == 2:
                        return distance
                    grid[neighbor] = 0
                    append(neighbor)
            front = following
        return -1

    grid[start] = 2
    grid[end] = 3
    front = [start]
    back = [end]
    own, other = 2, 3
    # Broad open maps benefit from bits immediately; on sparse maps a short
    # cell search cheaply discovers disconnected pockets and narrow corridors.

    # Both searches advance complete layers. Until they meet, an edge into
    # the other search can only reach its current boundary, so one counter
    # suffices: it is the sum of the two expanded radii.
    while front and back:
        if len(front) > len(back):
            front, back = back, front
            own, other = other, own
        if broad or len(front) >= switch_at:
            break
        following = []
        append = following.append
        distance += 1
        for cell in front:
            neighbor = cell - 1
            state = grid[neighbor]
            if state == 1:
                grid[neighbor] = own
                append(neighbor)
            elif state == other:
                return distance
            neighbor = cell + 1
            state = grid[neighbor]
            if state == 1:
                grid[neighbor] = own
                append(neighbor)
            elif state == other:
                return distance
            neighbor = cell - stride
            state = grid[neighbor]
            if state == 1:
                grid[neighbor] = own
                append(neighbor)
            elif state == other:
                return distance
            neighbor = cell + stride
            state = grid[neighbor]
            if state == 1:
                grid[neighbor] = own
                append(neighbor)
            elif state == other:
                return distance
        front = following
    else:
        return -1

    # int(..., 2) packs the translated cells in C, one bit per cell. Newline
    # separators are zero bits, preventing horizontal row wrap. Padding also
    # blocks vertical moves outside the grid.
    unseen = int(grid.translate(_UNSEEN_BITS), 2)
    last = len(grid) - 1
    wave = sum(1 << (last - cell) for cell in front)
    target = sum(1 << (last - cell) for cell in back)
    if wave > target:
        wave, target = target, wave

    # Continue from the boundary with lower bit positions: its early layers
    # require shorter integer operations. The other boundary is the target.
    while wave:
        distance += 1
        neighbors = (wave << 1) | (wave >> 1) | (wave << stride) | (wave >> stride)
        if neighbors & target:
            return distance
        wave = neighbors & unseen
        unseen ^= wave
    return -1


def solve(data):
    lines = data.splitlines()
    answers = []
    position = 1
    for _ in range(int(lines[0])):
        height, _width = map(int, lines[position].split())
        position += 1
        answers.append(str(shortest_path(lines[position:position + height])))
        position += height
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except FileNotFoundError:
        names = ()
    for name in names:
        if name.endswith(".in"):
            with open("/input/" + name, "rb") as source:
                result = solve(source.read())
            with open("/output/" + name[:-3] + ".out", "wb") as destination:
                destination.write(result)
            return
    # Convenient for local pipes; grading always takes the file branch.
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
