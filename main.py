"""64-Maze Blitz solver: checkerboard-packed bidirectional-step BFS.

Each maze body (rows joined by '\\n', stride s = C + 1) is translated to a
'0'/'1' string at C speed and split into its two checkerboard colours:
even indices and odd indices.  When s is odd, index parity is exactly the
checkerboard colour, so each colour packs into one Python int of half the
cells (int(slice, 2)).  A two-step BFS layer then becomes two dilations
between the colour ints: frontier (start colour) -> neighbours (other
colour) -> next frontier, where each dilation is four shifts and three ORs
on a half-size bigint.  The newline column is a wall in both colours, so
shifts never wrap around a row edge.  Mazes with odd C get one extra wall
column so the stride is odd.

Only the distance is needed, so no path is reconstructed: the target bit
is tested in the intermediate dilation (odd distance) or in the next
frontier (even distance).
"""

import os
import sys

# '.' (46), 'S' (83) and 'E' (69) are open -> '1'; everything else -> '0'.
OPEN_TABLE = bytes(49 if byte in (46, 83, 69) else 48 for byte in range(256))


def solve_batch(data):
    """Return the list of shortest-path lengths for one input batch."""
    first_newline = data.find(b"\n")
    maze_count = int(data[:first_newline])
    pos = first_newline + 1
    # Translate the whole file once; per-maze colour slices come from it.
    translated = data.translate(OPEN_TABLE)
    answers = []
    append = answers.append

    for _ in range(maze_count):
        header_end = data.find(b"\n", pos)
        space = data.find(b" ", pos)
        rows = int(data[pos:space])
        cols = int(data[space + 1:header_end])
        pos = header_end + 1
        stride = cols + 1
        size = rows * stride
        start = pos
        pos += size

        start_cell = data.find(83, start, pos) - start
        target_cell = data.find(69, start, pos) - start

        start_row, start_col = divmod(start_cell, stride)
        target_row, target_col = divmod(target_cell, stride)
        if abs(start_row - target_row) + abs(start_col - target_col) == 1:
            append(1)
            continue
        # Search from the side with fewer open neighbours: when one end is
        # shut in a pocket, that side's frontier dies immediately instead
        # of flooding the open part of the maze.
        start_degree = (
            (data[start + start_cell - 1] not in (35, 10))
            + (data[start + start_cell + 1] not in (35, 10))
            + (start_cell >= stride
               and data[start + start_cell - stride] not in (35, 10))
            + (start_cell + stride < size
               and data[start + start_cell + stride] not in (35, 10)))
        target_degree = (
            (data[start + target_cell - 1] not in (35, 10))
            + (data[start + target_cell + 1] not in (35, 10))
            + (target_cell >= stride
               and data[start + target_cell - stride] not in (35, 10))
            + (target_cell + stride < size
               and data[start + target_cell + stride] not in (35, 10)))
        if start_degree == 0 or target_degree == 0:
            append(-1)
            continue
        if target_degree < start_degree:
            start_cell, target_cell = target_cell, start_cell

        if cols & 1:
            # Pad one wall column so the stride becomes odd.
            body = data[start:pos].replace(b"\n", b"#\n")
            stride += 1
            size = len(body)
            start_cell = (start_cell // (cols + 1)) * stride + start_cell % (cols + 1)
            target_cell = (target_cell // (cols + 1)) * stride + target_cell % (cols + 1)
            text = body.translate(OPEN_TABLE)
            black = int(text[::2], 2)
            white = int(text[1::2], 2)
        else:
            black = int(translated[start:pos:2], 2)
            white = int(translated[start + 1:pos:2], 2)
        if size & 1:
            # The white slice is one digit shorter; shift it so that a
            # white cell and its even-index neighbours share bit positions.
            white <<= 1
        packed_length = (size + 1) // 2

        if start_cell & 1:
            start_open, middle_open = white, black
        else:
            start_open, middle_open = black, white
        frontier = 1 << (packed_length - 1 - start_cell // 2)
        unvisited = start_open ^ frontier
        # Packed offsets of the four neighbours across the colour split.
        near = (stride - 1) // 2
        far = (stride + 1) // 2
        target_bit = 1 << (packed_length - 1 - target_cell // 2)
        same_colour = (start_cell & 1) == (target_cell & 1)

        layer = 0
        answer = -1
        if start_cell & 1:
            while frontier:
                middle = (frontier | (frontier >> 1) | (frontier << near)
                          | (frontier >> far)) & middle_open
                if not same_colour and middle & target_bit:
                    answer = 2 * layer + 1
                    break
                frontier = (middle | (middle << 1) | (middle >> near)
                            | (middle << far)) & unvisited
                layer += 1
                if same_colour and frontier & target_bit:
                    answer = 2 * layer
                    break
                unvisited ^= frontier
        else:
            while frontier:
                middle = (frontier | (frontier << 1) | (frontier >> near)
                          | (frontier << far)) & middle_open
                if not same_colour and middle & target_bit:
                    answer = 2 * layer + 1
                    break
                frontier = (middle | (middle >> 1) | (middle << near)
                            | (middle >> far)) & unvisited
                layer += 1
                if same_colour and frontier & target_bit:
                    answer = 2 * layer
                    break
                unvisited ^= frontier
        append(answer)

    return answers


def main():
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        answers = solve_batch(data)
        output = "".join("%d\n" % answer for answer in answers)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as handle:
            handle.write(output)
    else:
        data = sys.stdin.buffer.read()
        answers = solve_batch(data)
        sys.stdout.write("".join("%d\n" % answer for answer in answers))


if __name__ == "__main__":
    main()
