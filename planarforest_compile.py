# -*- coding: utf-8 -*-
""" Replace all calls to `forest` in the given tex file by the
corresponding tikz code from the pythontex output. This is done by
first collecting the tikz codes from the pythontex output, then
generating commands for each tikz code, and finally replacing the
calls to `forest` by the corresponding commands.

The script should be run from the command line with the name of
the project as an argument, e.g. `python planarforest_compile.py my_project`.
The script assumes that the tex file is named `my_project.tex`
and that the pythontex output is in a folder named `pythontex-files-my_project`.

The resulting TeX file is saved as `<project_name>_compiled.tex` and the commands
for the tikz codes are saved in a file named `planarforest_tikz.tex` in the same
folder. To produce a PDF file, make sure that `planarforest_tikz.tex` and
`planarforest.sty` are in the same folder as the TeX file.

IMPORTANT: Make sure that the comments in the TeX file DO NOT contain
the `forest` command. Such calls are ignored by PythonTeX, but are not
ignored by this script, and will be replaced by the corresponding tikz code.
After the compilation, check that all forests in the resulting TeX file
are displayed properly. Start with the last forest in the TeX file.

planarforest_compile is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your
option) any later version.

planarforest_compile is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
Public License for more details.

You should have received a copy of the GNU General Public License along
with planarforest_compile. If not, see <http://www.gnu.org/licenses/>.

:Author: Eugen Bronasco (2026)
:Date: 2026-01-16
:Version: 1
:Contact: ebronasco@gmail.com
"""

import re
import sys
import os

project_name = sys.argv[1]

tex_file_path = f"{project_name}.tex"

tex_compiled_file_path = f"{project_name}_compiled.tex"

tikz_source_file_path = os.path.join(f"pythontex-files-{project_name}", f"{project_name}.pytxmcr")

tikz_codes_file_path = "planarforest_tikz.tex"


def get_alphabetical_index(index: int):
    alphabet_range_start = ord('A')
    alphabet_range_end = ord('Z')

    if index == 0:
        return chr(alphabet_range_start)

    alphabet_size = alphabet_range_end - alphabet_range_start

    alphabetical_index = ""
    temp_index = index
    while (temp_index > 0):
        alphabetical_index += chr(temp_index % alphabet_size + alphabet_range_start)

        temp_index = int(temp_index / alphabet_size)

    return alphabetical_index



# collect codes from `tikz_source_file_path`
tikz_codes_list = []
with open(tikz_source_file_path, "r") as file:
    content = file.read().split("\n", 1)[1] # remove first two lines
    content = content.strip()

    for block in content.split("\\endpytx@SVMCR"):
        code = block.strip()
        if len(code) > 0:
            tikz_codes_list.append(code.split("\n", 1)[1].strip())

# generate commands for the tikz code in `tikz_codes_file_path`
tikz_codes_dict = {}
with open(tikz_codes_file_path, "w") as file:
    for (i, code) in enumerate(tikz_codes_list):
        index = get_alphabetical_index(i)

        tikz_codes_dict[index] = code

        file.write("\\newcommand{\\forest" + index + "}{\n")
        file.write(code)
        file.write("}\n\n")

# replace the calls to `forest` by the tikz commands
content = ""
with open(tex_file_path, "r") as file:
    content = file.read()

    # input the `tikz_codes_file_path` after `\usepackage{planarforest}`
    if not re.match(r"(.|\n)*\\input\{" + tikz_codes_file_path + r"\}(.|\n)*", content):
        lines = content.split("\n")

        line_nr = -1
        for (i, line) in enumerate(lines):
            if re.match(r".*usepackage.*planarforest.*", line):
                line_nr = i
                break

        if line_nr == -1:
            raise Exception(f"Could not find the line with `\\usepackage{{planarforest}}` in the tex file `{tex_file_path}.")

        lines.insert(line_nr + 1, f"\\input{{{tikz_codes_file_path}}}")
        content = "\n".join(lines)

    # replace the `forest` function calls by tikz commands
    indeces = tikz_codes_dict.keys()
    for index in indeces:
        content = re.sub(r"\\forest\{[^\}]*\}", "\\\\forest" + index, content, count=1)
    

# write the result to `tex_compiled_file_path`
if len(content) > 0:
    with open(tex_compiled_file_path, "w") as file:
        file.write(content)
