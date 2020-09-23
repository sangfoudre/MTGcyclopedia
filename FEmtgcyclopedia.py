#!/usr/bin/env python
# -*- coding: utf-8 -*-

# This is the frontend, generating Pdf file with selected parameters


# TODO: handle properly doublefaced cards
# TODO: xpacs
# TODO: blocks
# TODO: locale
# TODO: latest Oracle text or not
# TODO: parchment like background or not
# TODO: A4/A5/B5/B4/letter
# TODO: card density ?
# TODO: set symbols, date, type,
# TODO: card box with type, oracle, cmc, mana, rarity (with colored symbol)
# TODO: compress file
# TODO: scryfall link on images
# TODO: set logo and information on dedicated page
# TODO: footer: page nb, set, x/Y for each set, set symbol and code: "set_symbol setpage/settotalpage ???   set_logo  page/totalpage"

########################################################################################################################
#
# IMPORTS
#
########################################################################################################################

import os
import json
import time
import pprint
import socket

########################################################################################################################
#
# CONSTANTS
#
########################################################################################################################

# local data directory
DATA_DIR = ''
if socket.gethostname() == 'Bougainville':
    DATA_DIR = '/EXT/MTG'
elif socket.gethostname() == 'dazaralor':
    DATA_DIR = '/BIG/MTG'

########################################################################################################################
#
# FUNCTIONS
#
########################################################################################################################

# A doc is:
# tex_begin
# for cset in allsets:
#    tex_set_begin
#        every 9 card, tx
#    tex_set_end
# tex_end

tex_begin = \
'''\\documentclass[a4paper,12pt,twoside]{article}
\\usepackage{graphicx}
\\usepackage{tabularx}
\\usepackage[a4paper, left=1cm, right=1cm, top=17mm, bottom=20mm, total={19cm, 26cm}]{geometry}
\\usepackage{fontspec}
\\usepackage{fancyhdr}
\\usepackage[colorlinks=true,linkcolor=blue]{hyperref}
\\usepackage{svg}

\\renewcommand*\\contentsname{Set list}

\\begin{document}

\\fontspec [ Path = /EXT/MTG/fonts/ ]{Beleren2016-Bold.ttf}
\\setmainfont{Beleren2016-Bold.ttf}

\\pagestyle{fancy}
\\fancyhf{}
\\fancyhead[LE,RO]{MTG Card Catalog}
% fancy head has an icon per section
\\fancyfoot[LE,RO]{\\leftmark}
\\fancyfoot[RE,LO]{Page \\thepage}


\\title{MTG Card Catalog}
\\author{Proudly presented by \\href{mailto:sangfoudre@gmail.com}{sangfoudre@gmail.com} with the help of \\LaTeX, Python and \\href{https://scryfall.com}{Scryfall}}
\\maketitle
\\newpage
\\tableofcontents{}
\\newpage
'''

tex_end = '''
\\end{document}
'''

# 3 first things to replace, a string with set code and name, logo full path and ext img path
# Set_string
# Set_logo
# Set_imgpath

tex_set_begin = '''
\\section{%%%Set_string}
\\fancyhead[RE,LO]{\includesvg[width=7mm]{%%%Set_logo}}
\\graphicspath{{%%%Set_imgpath}}
\\begin{center}
\\includesvg[width=10cm]{%%%Set_logo}
'''

tex_set_page_9c = '''
\\begin{tabularx}{\textwidth}{ XXX }
\\includegraphics[width=58mm]{1.jpg} & \includegraphics[width=58mm]{2.jpg} & \includegraphics[width=58mm]{3.jpg} \\
\\includegraphics[width=58mm]{4.jpg} & \includegraphics[width=58mm]{5.jpg} & \includegraphics[width=58mm]{6.jpg} \\
\\includegraphics[width=58mm]{7.jpg} & \includegraphics[width=58mm]{8.jpg} & \includegraphics[width=58mm]{9.jpg} \\
\\end{tabularx}
\\newpage
'''

tex_set_end = '''
\\end{center}
\\pagebreak
'''


def load_data(set_list):
    if not isinstance(set_list, list):
        print("load_data did not receive a correct set list")
    card_file = os.path.join(DATA_DIR, 'metadata', 'all_cards_by_sets.json')
    all_cards_data = json.loads(open(card_file, "r").read())

    subset_data = {}
    for cset in sorted(set_list):
        subset_data[cset] = sorted(all_cards_data[cset], key=lambda k: k['collector_number'])

    # pprint.pprint(subset_data)
    # tstamp = time.strftime('%Y%m%d%H%M%S')

    # tmp_file_path = os.path.join(DATA_DIR, tstamp + '-test.json')
    # with open(tmp_file_path, "w") as tmp_file:
    #     json.dump(subset_data, tmp_file)

    return subset_data


def load_sets(set_list):
    if not isinstance(set_list, list):
        print("load_data did not receive a correct set list")
    sets_file = os.path.join(DATA_DIR, 'metadata', 'allsets.json')
    all_sets_data = json.loads(open(sets_file, "r").read())
    subset_data = {}
    for cset in sorted(set_list):
        #subset_data[cset] = sorted(all_sets_data[cset], key=lambda k: k['code'])
        subset_data[cset] = all_sets_data[cset]
    return subset_data


# let's try mono file first
def make_latex_file():
    tstamp = time.strftime('%Y%m%d%H%M%S')
    out_file_path = os.path.join(DATA_DIR, tstamp + '-catalog.tex')
    out_file = open(out_file_path, "a")
    out_file.write(tex_begin)

    set_list = ['v10', 'v11', 'v12', 'drb', 'olgc']
    set_data = load_sets(set_list)
    card_data = load_data(set_list)
    for cset in set_list:
        set_str = set_data[cset]['code'].upper() + ": " + set_data[cset]['name']
        set_logo = set_data[cset]['icon_fullpath'].replace('.svg', '')
        set_imgpath = os.path.join(DATA_DIR, 'sets', cset)

        mod_tex_set_begin = tex_set_begin.replace('%%%Set_string', set_str)
        mod_tex_set_begin = mod_tex_set_begin.replace('%%%Set_logo', set_logo)
        mod_tex_set_begin = mod_tex_set_begin.replace('%%%Set_imgpath', set_imgpath)

        out_file.write(mod_tex_set_begin)
        out_file.write(tex_set_end)

    out_file.write(tex_end)
    out_file.close()
    return out_file_path


fp = make_latex_file()
print("Latex file written to {}".format(fp))

