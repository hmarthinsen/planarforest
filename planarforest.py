# -*- coding: utf-8 -*-
""" Make a beautiful TikZ drawing of a planar forest.

- A planar forest is beautiful if:
  - Each subtree is beautiful.
  - The subtrees are placed as compactly as possible, but with no two
    subtrees having a horizontal distance between them of less than one
    unit.
  - The root of each subtree are as evenly spaced out as possible.

- Trees are beautiful if:
  - The forest you get by removing the root of the tree is beautiful.
  - The vertical distance between the root and the next level of nodes
    is one unit.
  - The horizontal position of the root is the median of the horizontal
    positions of the roots of the subtrees.

- The one-node tree is beautiful.

- All nodes at the same level have the same vertical position.

planarforest is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your
option) any later version.

planarforest is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
Public License for more details.

You should have received a copy of the GNU General Public License along
with planarforest. If not, see <http://www.gnu.org/licenses/>.

:Author: Håkon Marthinsen (2014)
:Extensions: Eugen Bronasco (2026)
:Date: 2026-01-16
:Version: 5
:Contact: hakon.marthinsen@gmail.com

Modification and extensions:
  Eugen Bronasco (2026-1-16)
    - Reimplemented parsing logic
    - Added support for edge styles and labels
    - Added support for inner and outer node labels
    - Added Cycle and Stolon subforest types
    - Added support for macros and default settings
"""

import math

defaults = {
    "color": "b",
    "inner_label": "",
    "edge_type": "solid",
    "edge_color": "black",
    "edge_arrow_to": "",
    "edge_arrow_from": "",
    "edge_label": "",
    "edge_label_side": "right",
    "outer_label": "",
    "outer_label_direction": 0,
    }

edge_arrow_to_style = "stealth"
edge_arrow_from_style = "stealth"

macros = {}

def set_default(key, value):
    global defaults
    defaults[key] = value

def add_macro(key, config):
    global macros
    macros[key] = parse_node_config(config, partial=True)

class Node(object):
    """A node in a planar forest."""
    def __init__(
            self,
            children=None,
            color='b',
            x_pos=0.0,
            parent=None,
            inner_label="",
            edge_type="solid",
            edge_color="black",
            edge_arrow_to=False,
            edge_arrow_from=False,
            edge_label="",
            edge_label_side="right",
            outer_label="",
            outer_label_direction=0,
            ):
        self.x_pos = x_pos
        self.parent = parent
        self.border_left = [0.0]
        self.border_right = [0.0]

        self.children = []
        self.add_children(children)

        self.color = color
        self.inner_label = inner_label

        self.edge_type = edge_type
        self.edge_color = edge_color
        self.edge_arrow_to = edge_arrow_to
        self.edge_arrow_from = edge_arrow_from
        self.edge_label = edge_label
        self.edge_label_side = edge_label_side

        self.outer_label = outer_label
        self.outer_label_direction = outer_label_direction

    def __repr__(self):
        string = self.color

        if self.inner_label != "":
            string = string[:-1]
            string += self.inner_label

        if len(self.children) > 0:
            string += "["
            for child in self.children:
                string += repr(child) + ","
            string = string[:-1]
            string += "]"

        return string

    def __str__(self):
        """Generate TikZ commands to draw the tree."""

        template = (
            "\\node ["
            "  {0},"
            "  label={{[label distance=-1mm]{1}:{{\\scriptsize{{{2}}}}}}}"
            "] at ({3}, 0.0) {{{4}}}\n"
            "  {5} ;\n"
        )

        tikz_children = ''.join([child.tikz() for child in self.children])

        return template.format(
            self.color,                 # 0
            self.outer_label_direction, # 1
            self.outer_label,           # 2
            self.x_pos,                 # 3
            self.inner_label,           # 4
            tikz_children               # 5
            )

    def tikz(self, edge_color=None):
        """Returns TikZ commands for drawing this subtree. Internal usage."""

        if self.parent is None:
                        raise TypeError("Method \"tikz()\" is called, but the node does not have a parent. Use \"__str__()\".")

        template = (
            "child {{ "
            "  node ["
            "    {0},"
            "    label={{[label distance=-1mm]{1}:{{\\scriptsize{{{2}}}}}}}"
            "  ] at ({3}, 1.0) {{{4}}}\n"
            "  {5} "
            "  edge from parent["
            "    {6}-{7},"
            "    solid, {8},"
            "    draw={9}"
            "  ] "
            "  node [!l,{10}] {{\\scriptsize{{{11}}}}} "
            "}}\n"
        )

        delta_x = self.x_pos - self.parent.x_pos

        tikz_children = ''.join([child.tikz() for child in self.children])

        edge_color = edge_color if edge_color is not None else self.edge_color

        if self.edge_label_side == 'anchored right':
            edge_label_anchor = - (180 + math.atan(delta_x) * 180 / math.pi)
            edge_label_side = "anchor=" + str(edge_label_anchor)
        elif self.edge_label_side == 'anchored left':
            edge_label_anchor = - math.atan(delta_x) * 180 / math.pi
            edge_label_side = "anchor=" + str(edge_label_anchor)
        else:
            edge_label_side = self.edge_label_side

        return template.format(
            self.color,                 # 0 
            self.outer_label_direction, # 1
            self.outer_label,           # 2
            delta_x,                    # 3
            self.inner_label,           # 4
            tikz_children,              # 5 
            self.edge_arrow_from,       # 6
            self.edge_arrow_to,         # 7
            self.edge_type,             # 8
            edge_color,                 # 9
            edge_label_side,            # 10
            self.edge_label             # 11
            )

    @staticmethod
    def parse(string):
        raise NotImplementedError("The \"parse\" method is not implemented. Implement it in a child of the \"Node\" class. See the classes \"Cycle\" and \"Stolon\" for an example.")


    def add_child(self, node):
        self.children.append(node)
        self.children[-1].parent = self

    def add_children(self, children):
        if children is not None:
            for child in children:
                self.add_child(child)

    # To be overwritten if needed, see Cycle and Stolon classes.
    def add_root_borders(self):
        self.border_left.insert(0, 0.0)
        self.border_right.insert(0, 0.0)

    def shift_x(self, offset):
        """
        Shift the whole subtree with self as root to the right by
        an amount equal to offset.
        """
        self.x_pos += offset
        self.border_left = [el + offset for el in self.border_left]
        self.border_right = [el + offset for el in self.border_right]
        for child in self.children:
            child.shift_x(offset)

    def optimize(self):
        """Arrange nodes of the tree optimally."""
        for child in self.children:
            child.optimize()

        if len(self.children) > 0:
            # Do nothing for leaves.

            # Arrange subtrees compactly.
            forest = Forest(self.children)
            forest.arrange_subtrees()
            self.border_left = forest.border_left[:]
            self.border_right = forest.border_right[:]

            # Place node at median of subtree root positions and convert to
            # relative coordinates.
            self.x_pos = median([child.x_pos for child in self.children])
            self.shift_x(-self.x_pos)

            self.add_root_borders()


class Forest(object):
    def __init__(self, nodes=None, tikz_options=""):
        if nodes is None:
            nodes = []
        self.nodes = nodes
        self.border_left = []
        self.border_right = []
        self.tikz_options = tikz_options

    def __str__(self):
        """Generate TikZ commands to draw the forest."""
        template = (
            "\\tikz[planar forest default, planar forest, {0}] {{\n"
            "  {1} "
            "}}"
        )

        tikz_trees = ''.join([str(subtree) for subtree in self.nodes])

        return template.format(self.tikz_options, tikz_trees)

    def append(self, node):
        self.nodes.append(node)


    def optimize(self):
        for subtree in self.nodes:
            subtree.optimize()
        self.arrange_subtrees()

    def arrange_subtrees(self):
        """Place optimal subtrees compactly."""
        # First scan from left to right.
        self.border_left = self.nodes[0].border_left[:]
        self.border_right = self.nodes[0].border_right[:]
        for subtree in self.nodes[1:]:
            for level in range(min(len(self.border_right),
                                   len(subtree.border_left))):
                delta = subtree.border_left[level] - self.border_right[level]
                if delta < 1:
                    subtree.shift_x(1.0 - delta)
            # Update borders
            self.border_left += subtree.border_left[len(self.border_left):]
            self.border_right = subtree.border_right + \
                self.border_right[len(subtree.border_right):]

        # Save the subtree positions for scan left to right and reset.
        pos_l_to_r = [subtree.x_pos for subtree in self.nodes]
        for subtree in self.nodes:
            subtree.shift_x(self.nodes[-1].x_pos - subtree.x_pos)

        # Next, scan from right to left while keeping the outer trees fixed.
        self.border_left = self.nodes[-1].border_left[:]
        self.border_right = self.nodes[-1].border_right[:]
        for subtree in reversed(self.nodes[:-1]):
            for level in range(min(len(self.border_left),
                                   len(subtree.border_right))):
                delta = self.border_left[level] - subtree.border_right[level]
                if delta < 1:
                    subtree.shift_x(delta - 1.0)
            # Update borders
            self.border_right += subtree.border_right[len(self.border_right):]
            self.border_left = subtree.border_left + \
                self.border_left[len(subtree.border_left):]

        # Save the subtree positions for scan right to left and reset middle
        # subtree positions.
        pos_r_to_l = [subtree.x_pos for subtree in self.nodes]
        for subtree in self.nodes[1:-1]:
            subtree.shift_x(self.nodes[0].x_pos - subtree.x_pos)

        # Place subtrees as close to evenly spaced out as possible.
        if len(self.nodes) > 1:
            optimal_dist = (pos_r_to_l[-1] -
                            pos_r_to_l[0]) / (len(self.nodes) - 1)
        for i in range(1, len(self.nodes) - 1):
            optimal_pos = i * optimal_dist + self.nodes[0].x_pos
            if optimal_pos < pos_l_to_r[i]:
                self.nodes[i].shift_x(pos_l_to_r[i] - self.nodes[i].x_pos)
            elif optimal_pos > pos_r_to_l[i]:
                self.nodes[i].shift_x(pos_r_to_l[i] - self.nodes[i].x_pos)
            else:
                self.nodes[i].shift_x(optimal_pos - self.nodes[i].x_pos)


def median(vector):
    """Calculate median of sorted vector."""
    length = len(vector)
    middle = length // 2
    if length % 2 == 1:
        return vector[middle]
    else:
        return 0.5 * (vector[middle] + vector[middle - 1])


# --- < Subforest Types > ---

class Cycle(Node):

    @staticmethod
    def parse(string):
        forest_str = string[1:-1] 

        branches = split_siblings(forest_str)
        branches = [parse_tree(branch) for branch in branches]

        return Cycle(children=branches)

    def __repr__(self):
        repr_children = [repr(child) for child in self.children]
        return "(" + ','.join(repr_children) + ")"

    def __str__(self):

        cycle_arrow = "" # "latex"

        string = ""

        for child1, child2 in zip(self.children[:-1], self.children[1:]):
            string += "\\draw ({0},1.0) edge[{2}-] ({1},1.0);\n".format(
                child1.x_pos,
                child2.x_pos,
                cycle_arrow,
            )

        string += "\\draw ({0},1.0) arc (90:270:0.5);\n".format(self.children[0].x_pos)
        string += "\\draw ({0},1.0) arc (90:-90:0.5);\n".format(self.children[-1].x_pos)

        if len(self.children) > 1:
            string += "\\draw ({0},0.0) edge[-{2}] ({1},0.0);\n".format(
                self.children[0].x_pos,
                self.children[-1].x_pos + (0.3 if len(self.children) == 1 else 0.0),
                cycle_arrow,
            )

        string += f"\\node [draw=none] at ({self.x_pos}, 0.0) {{ }} \n"

        for child in self.children:
            string += child.tikz(edge_color="none")

        string += ";\n"

        return string

    def add_root_borders(self):
        self.border_left.insert(0, self.children[0].border_left[0] - 0.1)
        self.border_right.insert(0, self.children[-1].border_right[0] + 0.1)


class Stolon(Node):

    @staticmethod
    def parse(string):
        branches = split_siblings(string, sep='=')
        branches = [parse_tree(branch) for branch in branches]

        return Stolon(children=branches)

    def __repr__(self):
        repr_children = [repr(child) for child in self.children]
        return '='.join(repr_children)

    def __str__(self):
        string = ""

        for node1, node2 in zip(self.children[:-1], self.children[1:]):
            string += "\\draw ({0},-0.1) edge ({1},-0.1);\n".format(node1.x_pos, node2.x_pos)
            string += "\\draw ({0},0.1) edge ({1},0.1);\n".format(node1.x_pos, node2.x_pos)

        string += "\n"

        for child in self.children:
            string += str(child)

        string += "\n"

        return string

    def add_root_borders(self):
        pass


subforest_types = [
    {
        "separated_by": ',',
        "enclosed_in": ('(', ')'),
        "class": Cycle
    },
    {
        "separated_by": '=',
        "enclosed_in": None,
        "class": Stolon
    }
]

# --- </ Subforest Types > ---


# --- < Parse > ---

def is_separated_by(string, sep):
    return len( split_siblings(string, sep=sep) ) > 1

def parse_color_config(string):
    color_config = {}

    color_config["color"] = string[0]

    if len(string) > 1:
        color_config["color"] += "l"
        color_config["inner_label"] = string[1:]

    return color_config

def is_alpha_or_space(c):
    return c.isalpha() or c.isspace()

def parse_edge_config(string):
    global edge_arrow_to_style, edge_arrow_from_style

    if len(string) == 0:
        return {}

    edge_config = {}

    options_end_at = string.find(
        next( filter( is_alpha_or_space, string), ' ')
        )

    if options_end_at == -1:
        options_end_at = len(string)

    options_str = string[0:options_end_at]
    label_str = string[options_end_at:]

    # options
    if '<' in options_str:
        edge_config["edge_arrow_from"] = edge_arrow_from_style

    if '>' in options_str:
        edge_config["edge_arrow_to"] = edge_arrow_to_style

    if '.' in options_str:
        edge_config["edge_color"] = "none"

    if ':' in options_str:
        edge_config["edge_type"] = "dotted"

    if "-" in options_str:
        edge_config["edge_type"] = "dashed"

    if '=' in options_str:
        edge_config["edge_type"] = "double"
    
    if '~' in options_str:
        edge_config["edge_type"] = "loosely dashed"

    if '^' in options_str:
        edge_config["edge_type"] = "thick"

    if '!' in options_str:
        edge_config["edge_type"] = "ultra thick"

    # edge label
    label_split = label_str.split('@', 1)

    if len(label_split) == 2:
        edge_config["edge_label"] = label_split[0]
        edge_label_position_config = label_split[1]

        if edge_label_position_config == 'l':
            edge_config["edge_label_side"] = 'left'

        if edge_label_position_config == 'L':
            edge_config["edge_label_side"] = 'anchored left'
            
        if edge_label_position_config == 'r':
            edge_config["edge_label_side"] = 'right'

        if edge_label_position_config == 'R':
            edge_config["edge_label_side"] = 'anchored right'

    else:
        edge_config["edge_label"] = label_split[0]

    return edge_config

def parse_outer_label_config(string):
    outer_label_config = {}

    split = string.split('@', 1)

    if len(split) == 2:
        outer_label_config["outer_label"] = split[0]
        outer_label_config["outer_label_direction"] = split[1]
    else:
        outer_label_config["outer_label"] = split[0]

    return outer_label_config

def parse_node_config(string, partial=False):
    global defaults, macros

    if partial:
        node_config = {}
    else:
        node_config = defaults.copy()

    # split into color, outer label, edge configs
    strings = {
        "color" : "",
        "outer_label" : "",
        "edge" : "",
        }

    mode = "color"
    math_mode = False
    for i in range(len(string)):
        if string[i] == '$':
            math_mode = not math_mode

        if math_mode:
            strings[mode] += string[i]
            continue

        if string[i] == '-' and mode != "edge":
            mode = "edge"
            continue
        
        if string[i] == '_' and mode != "outer_label":
            mode = "outer_label"
            continue

        strings[mode] += string[i]

    # color, inner label, and macros
    color_config = parse_color_config(strings["color"])

    macro_key = color_config["color"][0]
    if macro_key in macros:
        node_config.update(macros[macro_key])
        node_config.update(color_config)

        node_config["color"] = macros[macro_key]["color"]
    else:
        node_config.update(color_config)

    # edge
    edge_config = parse_edge_config(strings["edge"])
    node_config.update(edge_config)
    
    # outer label
    outer_label_config = parse_outer_label_config(
            strings["outer_label"]
            )
    node_config.update(outer_label_config)

    return node_config

def split_siblings(
        string,
        sep=',',
        level_up=['['],
        level_down=[']']
        ):
    siblings = []

    level = 0
    cache = ""

    for i in range(len(string)):
        if string[i] == sep and level == 0:
            siblings.append(cache)
            cache = ""
            continue
        
        elif string[i] in level_up:
            level += 1

        elif string[i] in level_down:
            level -= 1

        cache += string[i]

    if cache != "":
        siblings.append(cache)
        
    return siblings

def parse_tree(string):

    string_split = string.split("[", 1)
    node_config_str = string_split[0]
    node_config = parse_node_config(node_config_str)

    tree = Node(**node_config)

    if len(string_split) > 1:
        branches_str = string_split[1]

        if branches_str[-1] == "]":
            branches_str = branches_str[0:-1]
        
        branches = split_siblings(branches_str)
        branches = [parse_tree(branch) for branch in branches]
        tree.add_children(branches)

    return tree

def parse_forest(string, tikz_options=""):
    forest = Forest([], tikz_options=tikz_options)

    level_ups = ['[']
    level_downs = [']']

    for sftype in subforest_types:
        if sftype["enclosed_in"] is not None:
            level_ups.append(sftype["enclosed_in"][0])
            level_downs.append(sftype["enclosed_in"][1])

    subforests = split_siblings(
        string,
        level_up=level_ups,
        level_down=level_downs
        )

    for sf in subforests:
        sftype_found = False
        for sftype in subforest_types:
            if (sf[0], sf[-1]) == sftype["enclosed_in"] \
                    or is_separated_by(sf, sftype["separated_by"]):
                forest.append(
                    sftype["class"].parse(sf)
                    )
                sftype_found = True
                break

        if sftype_found:
            continue

        forest.append(
            parse_tree(sf)
            )
                
    return forest

# --- </ Parse > ---


def generate_forest(string, tikz_options=""):
    if len(string) == 0:
        return ""

    forest = parse_forest(string, tikz_options=tikz_options)

    forest.optimize()

    return str(forest)
